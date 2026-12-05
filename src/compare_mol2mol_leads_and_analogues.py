#!/usr/bin/env python3
"""Report-ready comparative plots: actual 2 seed compounds vs real 20 Mol2Mol analogues.

Compares *model-predicted* activity/logS and actual structural similarity; not
proof of BRAF inhibition, improvement in vivo, or completed GNINA redocking.
"""
import csv,hashlib,json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rdkit import Chem,rdBase
from rdkit.Chem import Draw
ROOT=Path(__file__).resolve().parents[1]
DIR=ROOT/"experiment/results/reinvent4_lead_mol2mol"
SEEDS=ROOT/"experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv"

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run():
    raw=DIR/"lead_seeded_analogue_candidates.csv"
    predictions=DIR/"generated_GNN_MLP_predictions.csv"
    info=DIR/"generated_prediction_manifest.json"
    manifest=DIR/"mol2mol_generation_manifest.json"
    for p in (raw,predictions,info,manifest,SEEDS):
        if not p.is_file():raise RuntimeError("Missing actual input "+str(p))
    gen=pd.read_csv(predictions)
    original=pd.read_csv(raw)
    parents=pd.read_csv(SEEDS)
    meta=json.loads(manifest.read_text());post=json.loads(info.read_text())
    if meta["status"]!="ACTUAL_REINVENT4_MOL2MOL_TWO_SELECTED_LEADS_GENERATION_ONLY" or post["status"]!="REAL_REINVENT4_LEAD_MOL2MOL_GNN_MLP_EXPLORATORY_INFERENCE":
        raise RuntimeError("Actual Mol2Mol generation/inference not confirmed")
    if len(gen)!=20 or len(original)!=20 or gen.generated_id.tolist()!=original.generated_id.tolist() or gen.canonical_smiles.tolist()!=original.canonical_smiles.tolist():
        raise RuntimeError("20 generated IDs/structures not aligned")
    p=parents[parents.molecule_chembl_id.isin(["CHEMBL7312","CHEMBL266979"])]
    assert len(p)==2 and (p.gnina_dock_status=="DOCK_SUCCESS").all()
    byid=p.set_index("molecule_chembl_id")
    keyA="GNN_predicted_pIC50_NOT_MEASURED"
    keyS="ESOL_MLP_predicted_logS_NOT_MEASURED"
    gen["seed_GNN_predicted_pIC50"]=gen.seed_chembl_id.map(byid["GNN_predicted_pIC50"])
    gen["seed_ESOL_MLP_predicted_logS"]=gen.seed_chembl_id.map(byid["ESOL_MLP_predicted_logS"])
    if gen[["seed_GNN_predicted_pIC50","seed_ESOL_MLP_predicted_logS"]].isna().any().any():
        raise RuntimeError("Missing original BRAF lead model predictions")
    gen["delta_predicted_GNN_pIC50"]=gen[keyA]-gen["seed_GNN_predicted_pIC50"]
    gen["delta_predicted_logS"]=gen[keyS]-gen["seed_ESOL_MLP_predicted_logS"]
    outputs=DIR/"report_figures";outputs.mkdir(exist_ok=True)
    gen.to_csv(outputs/"mol2mol_20_vs_own_seed_predicted_deltas.csv",index=False)
    fig,ax=plt.subplots(figsize=(8,5.5))
    for cid,df in gen.groupby("seed_chembl_id"):
        ax.scatter(df[keyA],df[keyS],s=38,alpha=.8,label=f"{cid}: {len(df)} analogues")
    for row in p.itertuples(index=False):
        ax.scatter([row.GNN_predicted_pIC50],[row.ESOL_MLP_predicted_logS],marker="X",s=165,edgecolors="black",linewidth=.7,label=f"{row.molecule_chembl_id} original seed")
    ax.set(xlabel="GCN predicted pIC50 (not measured)",ylabel="ESOL MLP predicted logS (not measured)",
           title="REINVENT4 Mol2Mol: 20 observed analogues vs two screened seeds")
    ax.legend(fontsize=8)
    fig.tight_layout();fig.savefig(outputs/"mol2mol_predicted_activity_solubility_vs_two_seeds.png",dpi=190);plt.close(fig)
    fig,ax=plt.subplots(figsize=(7.5,4.8))
    for cid,df in gen.groupby("seed_chembl_id"):
        ax.scatter(df["Morgan_Tanimoto_to_own_seed"],df["delta_predicted_GNN_pIC50"],s=48,alpha=.8,label=cid)
    ax.axhline(0,linestyle=":",linewidth=1)
    ax.set(xlabel="Morgan r2 / 2048 bit Tanimoto to own input lead",
           ylabel="Predicted GNN pIC50 difference vs seed (not measured)",
           title="Source-centered analogue similarity vs model-inferred shift")
    ax.legend()
    fig.tight_layout();fig.savefig(outputs/"mol2mol_seed_similarity_vs_GNN_delta.png",dpi=190);plt.close(fig)
    selected=[]
    for cid in ("CHEMBL7312","CHEMBL266979"):
        lead=byid.loc[cid]
        seedsmi=str(lead.canonical_smiles)
        selected.append((Chem.MolFromSmiles(seedsmi),cid+" (input seed)"))
        choose=gen[gen.seed_chembl_id==cid].sort_values(["Morgan_Tanimoto_to_own_seed","generated_id"],ascending=[False,True]).drop_duplicates("Murcko_scaffold").head(3)
        for row in choose.itertuples(index=False):
            selected.append((Chem.MolFromSmiles(row.canonical_smiles),row.generated_id+"\n"+"Tanimoto "+str(round(row.Morgan_Tanimoto_to_own_seed,2))))
    if len(selected)!=8 or any(m is None for m,name in selected):
        raise RuntimeError("Need two seeds + six actual analogous molecules for structure figure")
    img=Draw.MolsToGridImage([a for a,b in selected],molsPerRow=2,subImgSize=(500,350),legends=[b for a,b in selected],returnPNG=False)
    img.save(str(outputs/"mol2mol_2_seeds_6_analogue_2D.png"))
    summary={
      "status":"ACTUAL_MOL2MOL_ANALOGUE_TO_SEED_MODEL_COMPARISON_NOT_EXPERIMENTAL_POTENCY",
      "n_seed_leads":2,"n_analogues":len(gen),
      "per_seed":gen.seed_chembl_id.value_counts().to_dict(),
      "scaffold_n":gen.Murcko_scaffold.nunique(),
      "predicted_GNN_higher_than_own_seed_n":int((gen.delta_predicted_GNN_pIC50>0).sum()),
      "predicted_logS_higher_than_own_seed_n":int((gen.delta_predicted_logS>0).sum()),
      "min_max_similarity_to_own_seed":[float(gen.Morgan_Tanimoto_to_own_seed.min()),float(gen.Morgan_Tanimoto_to_own_seed.max())],
      "input_sha256":{str(x.relative_to(ROOT)):sha(x) for x in (raw,predictions,info,manifest,SEEDS)},
      "output_figures":["mol2mol_predicted_activity_solubility_vs_two_seeds.png","mol2mol_seed_similarity_vs_GNN_delta.png","mol2mol_2_seeds_6_analogue_2D.png"],
      "rdkit_version":rdBase.rdkitVersion,
      "limitations":["Predictive delta does not establish improved binding, potency or clinical drug properties.",
         "No new analogue GNINA docking (the original seeds were docked previously).",
         "Out-of-domain GNN model and ESOL solubility MLP limit generalization."]
    }
    (outputs/"comparison_manifest.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps({"status":summary["status"],"n":len(gen),"improved_prediction_counts":[summary["predicted_GNN_higher_than_own_seed_n"],summary["predicted_logS_higher_than_own_seed_n"]]},indent=2))
if __name__=="__main__":run()
