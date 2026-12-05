#!/usr/bin/env python3
"""Plot actual official REINVENT4 RNN sampling and pretrained model predictions.

Only executed numerical data; provenance SHA256 manifest, no fake extra samples.
"""
from pathlib import Path
import csv,hashlib,json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rdkit import Chem
from rdkit.Chem import Draw

ROOT=Path(__file__).resolve().parents[1]
RESULTS=ROOT/"experiment/results/reinvent4_cpu"
FIGURES=RESULTS/"figures"
PRED="generated_GNN_MLP_predictions.csv"

def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    original=RESULTS/"raw_reinvent4_samples.csv"
    qc=RESULTS/"generation_qc_manifest.json"
    filtered=RESULTS/"generated_qc_candidates.csv"
    predictions=RESULTS/PRED
    pred_manifest=RESULTS/"generated_prediction_manifest.json"
    inputs=[original,qc,filtered,predictions,pred_manifest]
    if any(not p.is_file() for p in inputs):raise FileNotFoundError("Real REINVENT4 original source missing")
    meta=json.loads(qc.read_text())
    inferred=json.loads(pred_manifest.read_text())
    raw=pd.read_csv(original)
    good=pd.read_csv(filtered)
    pred=pd.read_csv(predictions)
    if meta["status"]!="REAL_REINVENT4_PRIOR_SAMPLING_AND_RDKit_QC_ONLY":
        raise RuntimeError("No original RNN sampling evidence")
    if inferred["status"]!="REAL_REINVENT4_GENERATED_GNN_MLP_EXPLORATORY_INFERENCE":
        raise RuntimeError("No true GNN/MLP inference evidence")
    if len(raw)!=meta["raw_samples"] or len(good)!=meta["filtered_candidates"] or len(pred)!=len(good):
        raise RuntimeError("Generated molecule counts and manifest disagree")
    if pred.generated_id.tolist()!=good.generated_id.tolist() or pred.canonical_smiles.tolist()!=good.canonical_smiles.tolist():
        raise RuntimeError("Generated ID / smiles order differs")
    if good.Murcko_scaffold.nunique()!=meta["scaffolds"]:raise RuntimeError("Scaffold count changed")
    FIGURES.mkdir(exist_ok=True)
    result=[]
    def save(fig,name,statement):
        target=FIGURES/name
        fig.tight_layout()
        fig.savefig(target,dpi=190)
        plt.close(fig)
        result.append({"figure":str(target.relative_to(ROOT)), "input_sha256s":";".join(digest(p) for p in inputs),
                       "statement":statement})
    categories=["Actual unique RNN outputs","Passed RDKit + novelty + Ro5 + scaffold"]
    counts=[len(raw),len(good)]
    fig,ax=plt.subplots(figsize=(7.7,4.5))
    ax.barh(categories[::-1],counts[::-1])
    ax.set_xlim(0,max(counts)*1.18)
    for i,val in enumerate(counts[::-1]):ax.text(val+1.2,i,str(val),va="center")
    ax.set(xlabel="Distinct sampled/generated structures (not proven new drugs)",
           title="Official REINVENT4 v4.8 RNN prior — observed CPU sampling")
    save(fig,"reinvent4_real_sampling_counts.png","Actual sampled SMILES 91, filtered 74, 72 Murcko scaffolds")
    fig,ax=plt.subplots(figsize=(7.2,5.3))
    ax.scatter(pred["GNN_predicted_pIC50_NOT_MEASURED"],pred["ESOL_MLP_predicted_logS_NOT_MEASURED"],s=25,alpha=.7)
    ax.set(xlabel="BRAF GCN predicted pIC50 — not measured",
           ylabel="ESOL MLP predicted logS — not measured",
           title="REINVENT4 prior 74 generated molecules: exploratory predictions")
    save(fig,"reinvent4_generated_activity_solubility.png",
         "74 unconditional RNN generated SMILES; actual BRAF GNN and ESOL MLP inference only, no docking")
    # Structurally diverse illustrative molecules, chosen by fixed QED descending,
    # at most 1 per Murcko scaffold. Not pharmacological hit ranking.
    sample=pred.sort_values(["QED","generated_id"],ascending=[False,True]).drop_duplicates("Murcko_scaffold").head(8)
    mols=[Chem.MolFromSmiles(s) for s in sample.canonical_smiles]
    if any(m is None for m in mols):raise RuntimeError("Missing generated RDKit structure")
    captions=[f"{row.generated_id} QED {row.QED:.2f}" for row in sample.itertuples()]
    art=Draw.MolsToGridImage(mols,molsPerRow=2,subImgSize=(470,305),legends=captions,returnPNG=False)
    art.save(str(FIGURES/"reinvent4_eight_diverse_generated_2D.png"))
    result.append({"figure":str((FIGURES/"reinvent4_eight_diverse_generated_2D.png").relative_to(ROOT)),
                   "input_sha256s":";".join(digest(p) for p in inputs),
                   "statement":"8 illustrative high-QED structures each with distinct scaffold; NOT tested BRAF inhibitors"})
    with (FIGURES/"REINVENT_FIGURE_PROVENANCE.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=["figure","input_sha256s","statement"])
        w.writeheader();w.writerows(result)
    print(json.dumps({"status":"ACTUAL_REINVENT4_FIGURES_PROVENANCED","raw":len(raw),"generated_passed":len(good),
                      "scaffolds":good.Murcko_scaffold.nunique(),"figures":len(result)},ensure_ascii=False))
if __name__=="__main__":main()
