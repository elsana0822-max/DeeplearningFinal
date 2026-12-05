#!/usr/bin/env python3
"""Evidence-preserving exploratory multi-model BRAF V600E candidate prioritization.

Only reads verified experimental/computational input. No learning, no docking,
no uncalibrated sum of different models' raw numeric scores. This prioritizes
follow-up candidates, NOT confirmed inhibitors or medicines.
"""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rdkit import Chem, rdBase
from rdkit.Chem import Draw

RULES = {
    "vina_kcal_mol_le": -6.5,
    "cnn_pose_ge": 0.70,
    "mlp_predicted_logS_ge": -5.0,
    "admet_classifier_probability_lt": 0.50,
    "qed_ge": 0.35,
    "brenk_count_le": 1,
    "pains_count_eq": 0,
    "ro5_violations_le": 1,
}
RISKS = ("AMES", "hERG", "DILI", "ClinTox")
CORE = [
    "molecule_chembl_id", "canonical_smiles", "murcko_scaffold",
    "gnina_dock_status", "gnina_rank1_affinity_kcal_mol",
    "gnina_rank1_cnn_pose_score", "GNN_predicted_pIC50",
    "ESOL_MLP_predicted_logS", "ADMET_AI__QED", "ADMET_AI__PAINS_alert",
    "ADMET_AI__BRENK_alert", "ro5_violations", "gnina_stereo_unknown_count",
    "max_Morgan_similarity_to_strict469",
] + ["ADMET_AI__" + r for r in RISKS]

def evidence_flags(row, cfg):
    val = lambda key: float(row[key])
    return {
        "affinity": val("gnina_rank1_affinity_kcal_mol") <= cfg["vina_kcal_mol_le"],
        "pose": val("gnina_rank1_cnn_pose_score") >= cfg["cnn_pose_ge"],
        "solubility": val("ESOL_MLP_predicted_logS") >= cfg["mlp_predicted_logS_ge"],
        "admet_risk": all(val("ADMET_AI__"+r) < cfg["admet_classifier_probability_lt"] for r in RISKS),
        "structural_alerts": val("ADMET_AI__BRENK_alert") <= cfg["brenk_count_le"]
            and val("ADMET_AI__PAINS_alert") == cfg["pains_count_eq"],
        "qed": val("ADMET_AI__QED") >= cfg["qed_ge"],
        "ro5": val("ro5_violations") <= cfg["ro5_violations_le"],
    }

def evaluate(df):
    flagrows=[evidence_flags(row,RULES) for _,row in df.iterrows()]
    flagcols=list(flagrows[0])
    for col in flagcols:
        df["flag_"+col] = [bool(flags[col]) for flags in flagrows]
    df["flags_met"]=df[["flag_"+c for c in flagcols]].sum(axis=1)
    df["tier"]="OTHER_REVIEW"
    df.loc[df.flags_met==len(flagcols),"tier"]="BALANCED_FOLLOWUP_PRIORITY"
    risks_max=df[["ADMET_AI__"+k for k in RISKS]].max(axis=1)
    df.loc[(df.flags_met==len(flagcols)-1)&(risks_max<0.70),"tier"]="CONDITIONAL_FOLLOWUP"
    df["flags_not_met"]=[
        ";".join(k for k,v in row.items() if not v) or "none"
        for row in flagrows
    ]
    scenarios={
        "strict": dict(RULES, vina_kcal_mol_le=-7.0, cnn_pose_ge=0.75,
                       mlp_predicted_logS_ge=-4.5, admet_classifier_probability_lt=0.45),
        "baseline": RULES,
        "relaxed": dict(RULES, vina_kcal_mol_le=-6.0, cnn_pose_ge=0.65,
                        mlp_predicted_logS_ge=-5.5, admet_classifier_probability_lt=0.55)
    }
    for name,config in scenarios.items():
        df["passes_"+name] = [all(evidence_flags(row,config).values()) for _,row in df.iterrows()]
    df["sensitivity_pass_count"]=df[["passes_"+name for name in scenarios]].sum(axis=1)
    df["unresolved_stereocenter_caution"]=df["gnina_stereo_unknown_count"]>0
    df["out_of_domain_similarity_below_0_4"]=df["max_Morgan_similarity_to_strict469"]<0.4
    return df,scenarios,flagcols

def run(root):
    root=Path(root).resolve()
    base=root/"experiment/screening/independent_chembl/gnina_pilot"
    source=base/"pilot_20_complete_multimodel_after_retry.csv"
    dock=root/"experiment/results/gnina_candidates_20/candidate_docking_results_final_after_retry.csv"
    pose=root/"experiment/results/gnina_candidates_20/all_docking_pose_scores_final_after_retry.csv"
    for file in (source,dock,pose):
        if not file.is_file():
            raise FileNotFoundError("Missing actual experiment input: "+str(file))
    data=pd.read_csv(source)
    docking=pd.read_csv(dock)
    poses=pd.read_csv(pose)
    if len(data)!=20 or len(docking)!=20 or len(poses)!=100:
        raise ValueError("Expected 20 candidate results / 20 docking rows / 100 pose rows")
    if (set(CORE)-set(data.columns)):
        raise ValueError("Missing input columns: "+str(set(CORE)-set(data.columns)))
    if data.molecule_chembl_id.duplicated().any() or data.canonical_smiles.duplicated().any() or data.murcko_scaffold.nunique()!=20:
        raise ValueError("Expected 20 unique IDs, SMILES, and Murcko scaffolds")
    if not (data.gnina_dock_status=="DOCK_SUCCESS").all() or not (docking.status=="DOCK_SUCCESS").all():
        raise ValueError("Not all docking results are successful; never fabricate missing scores")
    if data[CORE].isna().any().any():
        raise ValueError("Missing model values")
    if not all(Chem.MolFromSmiles(s) is not None for s in data.canonical_smiles):
        raise ValueError("Invalid candidate molecule SMILES")
    assert data.gnina_rank1_cnn_pose_score.between(0,1).all()
    pairs=data.merge(
        docking[["molecule_chembl_id","canonical_smiles","affinity_kcal_mol","cnn_pose_score"]],
        on=["molecule_chembl_id","canonical_smiles"],how="inner",validate="one_to_one"
    )
    if len(pairs)!=20 or not np.allclose(pairs.gnina_rank1_affinity_kcal_mol,pairs.affinity_kcal_mol,atol=1e-6) or not np.allclose(pairs.gnina_rank1_cnn_pose_score,pairs.cnn_pose_score,atol=1e-6):
        raise ValueError("20-ID input/actual docking mismatch")
    pose_counts=poses.groupby("molecule_chembl_id").size().to_dict()
    if pose_counts!={cid:5 for cid in data.molecule_chembl_id}:
        raise ValueError("GNINA poses must contain exactly five per candidate")
    top=poses[poses.pose_rank==1]
    compare=data.merge(top[["molecule_chembl_id","minimizedAffinity","CNNscore"]],on="molecule_chembl_id",validate="one_to_one")
    if len(compare)!=20 or not np.allclose(compare.gnina_rank1_affinity_kcal_mol,compare.minimizedAffinity,atol=1e-6) or not np.allclose(compare.gnina_rank1_cnn_pose_score,compare.CNNscore,atol=1e-6):
        raise ValueError("Pose-1 scores do not match results")
    data,scenarios,flags=evaluate(data)
    out=base/"final_selection"
    out.mkdir(exist_ok=True)
    # No total ranking from uncalibrated heterogeneous model outputs.
    data.to_csv(out/"20_compounds_evidence_flags.csv",index=False)
    priority=data[data.tier=="BALANCED_FOLLOWUP_PRIORITY"].sort_values("ADMET_AI__QED",ascending=False)
    priority.to_csv(out/"balanced_followup_shortlist.csv",index=False)
    data[["molecule_chembl_id","tier","flags_not_met","passes_strict","passes_baseline","passes_relaxed","sensitivity_pass_count"]].to_csv(out/"cutoff_sensitivity.csv",index=False)
    hashes={str(f.relative_to(root)):hashlib.sha256(f.read_bytes()).hexdigest() for f in (source,dock,pose)}
    summary={
        "status":"EXPLORATORY_COMPUTATIONAL_FOLLOWUP_PRIORITIZATION_NOT_PROVEN_DRUG",
        "input_sha256":hashes,"source_n":20,"pose_count_verified":100,
        "rules_are_exploratory_not_clinically_calibrated":RULES,
        "risk_classifier_keys":list(RISKS),"n_evidence_flags":len(flags),
        "balanced_followup_ids":priority.molecule_chembl_id.tolist(),
        "conditional_followup_ids":data.loc[data.tier=="CONDITIONAL_FOLLOWUP","molecule_chembl_id"].tolist(),
        "sensitivity_scenario_settings":scenarios,
        "sensitivity_pass_counts":{k:int(data["passes_"+k].sum()) for k in scenarios},
        "rdkit_version":rdBase.rdkitVersion,
        "limitations":[
          "All endpoint values are in-silico predictions, not measured inhibition or toxicology.",
          "Never sum raw affinity, GNN pIC50, MLP logS, CNN score and heterogeneous ADMET outputs.",
          "GNN held-out test MAE ~0.84 pIC50; sampled structures are outside the training chemical space.",
          "MLP ESOL test MAE does not establish BRAF solubility prediction accuracy.",
          "Potential stereocenters, tautomers/protomers and ligand preparation choices need follow-up.",
          "The ChEMBL candidate library was generated from initial fixed API offsets and is chemically biased.",
          "The choice of threshold values is a preliminary visual triage rule, not validated biological cutoffs."
        ]
    }
    (out/"shortlist_manifest.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
    fig,ax=plt.subplots(figsize=(8.2,5.5))
    symbols={"BALANCED_FOLLOWUP_PRIORITY":"o","CONDITIONAL_FOLLOWUP":"s","OTHER_REVIEW":"^"}
    for tier,chunk in data.groupby("tier"):
        ax.scatter(chunk.gnina_rank1_affinity_kcal_mol,chunk.gnina_rank1_cnn_pose_score,
                   marker=symbols[tier],s=85 if tier=="BALANCED_FOLLOWUP_PRIORITY" else 55,label=tier.replace("_"," "),alpha=.85)
        for row in chunk.itertuples():
            ax.annotate(row.molecule_chembl_id.replace("CHEMBL",""),(row.gnina_rank1_affinity_kcal_mol,row.gnina_rank1_cnn_pose_score),
                        fontsize=7,xytext=(3,3),textcoords="offset points")
    ax.axvline(RULES["vina_kcal_mol_le"],linestyle=":",linewidth=1)
    ax.axhline(RULES["cnn_pose_ge"],linestyle=":",linewidth=1)
    ax.set(xlabel="GNINA empirical minimizedAffinity (kcal/mol; lower favorable)",ylabel="GNINA CNN pose score (higher favorable)",
           title="Verified 20-compound GNINA docking: two separate scores")
    ax.legend(fontsize=7)
    fig.tight_layout();fig.savefig(out/"gnina_two_score_comparison.png",dpi=190);plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,6.5))
    matrix=data.sort_values(["tier","ADMET_AI__QED"]).copy()
    image=np.array(matrix[["flag_"+c for c in flags]].astype(int))
    ax.imshow(image,aspect="auto",cmap="Greys",vmin=0,vmax=1)
    ax.set_yticks(range(len(matrix)),matrix.molecule_chembl_id,fontsize=8)
    ax.set_xticks(range(len(flags)),[x.replace("_"," ") for x in flags],rotation=32,ha="right",fontsize=8)
    ax.set_title("Heuristic evidence pass flags, not absolute molecule potency")
    fig.tight_layout();fig.savefig(out/"20_compound_evidence_matrix.png",dpi=190);plt.close(fig)
    if len(priority):
        mols=[Chem.MolFromSmiles(s) for s in priority.canonical_smiles]
        labels=[r.molecule_chembl_id+f"  GNINA {r.gnina_rank1_affinity_kcal_mol:.2f}" for _,r in priority.iterrows()]
        image=Draw.MolsToGridImage(mols,molsPerRow=2,subImgSize=(510,310),legends=labels,returnPNG=False)
        image.save(str(out/"priority_2D_structures.png"))
    print(json.dumps({"status":summary["status"],"priority_ids":summary["balanced_followup_ids"],
                      "conditional_ids":summary["conditional_followup_ids"],
                      "scenario_counts":summary["sensitivity_pass_counts"]},indent=2))
    return summary

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",default=".")
    args=parser.parse_args()
    run(args.root)
