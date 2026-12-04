#!/usr/bin/env python3
"""Render figure-grade plots only from verified experiment output files.

No synthetic metrics or compounds. Graph inputs and figure paths are recorded
in FIGURE_PROVENANCE.csv for Solar Pro4's reproducibility audit.
"""
from pathlib import Path
import csv,json,hashlib
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
F=ROOT/'experiment/figures';F.mkdir(parents=True,exist_ok=True)
R=ROOT/'experiment/results'
S=ROOT/'experiment/source_codex37'
records=[]
def save(fig,name,sources,claim):
    target=F/name
    fig.tight_layout();fig.savefig(target,dpi=180);plt.close(fig)
    for p in sources:
        records.append({'figure':str(target.relative_to(ROOT)),
            'input_path':str(p.relative_to(ROOT)),
            'input_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
            'message':claim})

def main():
    counts_path=S/'filter_counts.csv'
    src=pd.read_csv(counts_path)
    stages=['00_all_activities','01_IC50_only','04_binding_assay_B',
            '05_direct_single_target_confidence9','06_single_protein_format',
            '07_exact_relation','12_not_chembl_potential_duplicate',
            '14_rdkit_valid_single_fragment','17_V600E_evidence_only']
    vals=[]
    for name in stages:
        rows=src.loc[src.stage==name,'retained_rows']
        if len(rows)!=1:raise RuntimeError('Missing original Codex count '+name)
        vals.append(int(rows.iloc[0]))
    labels=['All activity','IC50','Binding B','Confidence 9','Single protein',
            'Exact = relation','No flagged duplicate','Valid RDKit molecule','V600E confirmed']
    fig,ax=plt.subplots(figsize=(10,5.8))
    ax.barh(labels[::-1],vals[::-1])
    for i,n in enumerate(vals[::-1]):ax.text(n,i,' '+format(n,','),va='center')
    ax.set(xlabel='ChEMBL BRAF activity records (not distinct molecules)',title='Actual ChEMBL37 strict BRAF V600E evidence funnel')
    save(fig,'chembl_strict_filter_funnel.png',[counts_path],'ChEMBL strict activity count funnel; 25,898 -> 499 rows')

    rf_path=R/'strict_v600e_rf/rf_baseline_metrics.json';gnn_path=R/'gnn_strict_v600e/gnn_metrics.json'
    rf=json.loads(rf_path.read_text());gnn=json.loads(gnn_path.read_text())
    maes=[rf['metrics']['RF_test']['MAE'],gnn['metrics']['test']['mae']]
    fig,ax=plt.subplots(figsize=(6.5,4.3))
    ax.bar(['Random Forest\n(non-deep learning)','GCN GNN\n(deep learning)'],maes)
    ax.set_ylim(0,max(maes)*1.35)
    for i,v in enumerate(maes):ax.text(i,v+max(maes)*.02,f'{v:.3f}',ha='center')
    ax.set(ylabel='Test MAE (pIC50; lower is better)',
           title='Identical 45-compound scaffold-held-out test')
    save(fig,'rf_vs_gnn_pIC50_mae.png',[rf_path,gnn_path],
         'RF vs GNN on identical 45 compounds; pIC50 MAE')

    esol_path=R/'solubility_mlp/esol_scaffold_split_and_predictions.csv'
    braf_path=R/'solubility_mlp/braf469_predicted_logS.csv'
    esol=pd.read_csv(esol_path);braf=pd.read_csv(braf_path)
    if len(braf)!=469:raise RuntimeError('BRAF MLP outputs count mismatch')
    fig,ax=plt.subplots(figsize=(7.0,4.7))
    ax.boxplot([esol.MolWt.to_numpy(),braf.MolWt.to_numpy()],tick_labels=['Measured ESOL set','BRAF469 structures'])
    ax.set(ylabel='Molecular weight (Da)',title='Domain shift: ESOL training source vs BRAF predictions')
    save(fig,'esol_braf_mw_domain_shift.png',[esol_path,braf_path],
         'Molecular weight shift; ESOL test error not necessarily valid for BRAF candidates')

    pose_path=R/'gnina_redocking/redocking_manifest.json'
    pose=json.loads(pose_path.read_text())
    rmsd=pose['pose_rmsd_angstrom']
    if len(rmsd)!=5:raise RuntimeError('GNINA redocking expected 5 poses')
    fig,ax=plt.subplots(figsize=(7,4.5))
    ax.bar(range(1,6),rmsd)
    ax.axhline(2.0,linestyle='--',linewidth=1.4,label='Project RMSD criterion 2Å')
    ax.set(xticks=range(1,6),xlabel='Ranked redocking pose',ylabel='Heavy-atom RMSD from crystallographic 5I4 (Å)',
           title='GNINA reference ligand redocking: 7P3V chain B')
    ax.legend()
    save(fig,'gnina_redocking_pose_rmsd.png',[pose_path],
         'GNINA reference 5I4 pose recovery only; NOT unseen-candidate docking')

    path=F/'FIGURE_PROVENANCE.csv'
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['figure','input_path','input_sha256','message'])
        w.writeheader();w.writerows(records)
    print('Generated figures:',sorted({r['figure'] for r in records}));print('Figure provenance rows:',len(records))
if __name__=='__main__':main()