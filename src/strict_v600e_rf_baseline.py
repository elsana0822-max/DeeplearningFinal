#!/usr/bin/env python3
"""Scaffold-held-out exploratory RF baseline for Codex strict BRAF V600E IC50.
Never interpret this as a finalized GNN training dataset or evidence of efficacy.
"""
from pathlib import Path
import argparse, hashlib, json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rdkit import Chem, DataStructs, rdBase
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold
from sklearn.model_selection import GroupShuffleSplit
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import sklearn

def build_dataset(raw):
    required={"rdkit_isomeric_smiles","variant_class","pIC50_median","assay_chembl_id","evidence_sources"}
    if required-set(raw.columns):
        raise ValueError("Missing fields: "+str(required-set(raw.columns)))
    if len(raw)<20 or set(raw["variant_class"].dropna())!={"V600E"}:
        raise ValueError("Insufficient data or unexpected variant class")
    if not raw["evidence_sources"].fillna("").str.contains("structured_variant",regex=False).all():
        raise ValueError("Unconfirmed mutation annotation")
    raw=raw.copy()
    raw["pIC50_median"]=pd.to_numeric(raw["pIC50_median"],errors="coerce")
    if not np.isfinite(raw["pIC50_median"]).all():raise ValueError("Invalid pIC50")
    records=[];excluded=[]
    for smiles,grp in raw.groupby("rdkit_isomeric_smiles",sort=True):
        mol=Chem.MolFromSmiles(smiles)
        if mol is None or len(Chem.GetMolFrags(mol))!=1:
            excluded.append({"smiles":str(smiles),"reason":"invalid_or_multifragment"})
            continue
        if grp.pIC50_median.max()-grp.pIC50_median.min()>1.:
            excluded.append({"smiles":smiles,"reason":"cross_assay_disagreement_gt_1_log"})
            continue
        canonical=Chem.MolToSmiles(mol,isomericSmiles=True)
        scaffold=Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(mol),isomericSmiles=True)
        records.append({"smiles":canonical,"pIC50":float(grp.pIC50_median.median()),
                        "n_assays":int(grp.assay_chembl_id.nunique()),
                        "n_assay_level_groups":len(grp),"scaffold":scaffold or "__ACYCLIC__"})
    df=pd.DataFrame(records)
    if df.empty or df.smiles.duplicated().any() or df.scaffold.nunique()<10:
        raise ValueError("Empty/duplicate structures or insufficient scaffolds")
    return df,pd.DataFrame(excluded)

def split_by_scaffold(df):
    splitter=GroupShuffleSplit(n_splits=1,test_size=.2,random_state=42)
    tr,hold=next(splitter.split(df,groups=df.scaffold))
    train=df.iloc[tr].copy();remain=df.iloc[hold].copy()
    splitter2=GroupShuffleSplit(n_splits=1,test_size=.5,random_state=43)
    va,te=next(splitter2.split(remain,groups=remain.scaffold))
    validation=remain.iloc[va].copy();test=remain.iloc[te].copy()
    for name,part in (("train",train),("validation",validation),("test",test)):
        if len(part)<10:raise ValueError(f"Small partition: {name} ({len(part)})")
        part["split"]=name
    result=pd.concat([train,validation,test]).sort_index()
    groups={k:set(result.loc[result.split==k,"scaffold"]) for k in ("train","validation","test")}
    assert not(groups["train"]&groups["validation"] or groups["train"]&groups["test"] or groups["validation"]&groups["test"])
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--input",required=True)
    parser.add_argument("--out",required=True)
    a=parser.parse_args()
    source=Path(a.input);dest=Path(a.out)
    if not source.exists():raise SystemExit("Missing real input: "+str(source))
    dest.mkdir(parents=True,exist_ok=True)
    raw=pd.read_csv(source,encoding="utf-8-sig")
    df,excluded=build_dataset(raw)
    df=split_by_scaffold(df)
    gen=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=2048)
    X=np.zeros((len(df),2048),dtype=np.int8)
    for i,smiles in enumerate(df.smiles):
        DataStructs.ConvertToNumpyArray(gen.GetFingerprint(Chem.MolFromSmiles(smiles)),X[i])
    y=df.pIC50.to_numpy(dtype=float);train=df.split.to_numpy()=="train"
    rf=RandomForestRegressor(n_estimators=300,max_features="sqrt",min_samples_leaf=2,random_state=42,n_jobs=2)
    rf.fit(X[train],y[train])
    prediction=rf.predict(X);mean_pred=np.full(len(df),y[train].mean())
    df["rf_prediction_pIC50"]=prediction
    df["train_mean_prediction_pIC50"]=mean_pred
    metrics={}
    for partition in ("train","validation","test"):
        mask=df.split.to_numpy()==partition
        for name,arr in (("RF",prediction),("train_mean",mean_pred)):
            true=y[mask];pred=arr[mask]
            metrics[f"{name}_{partition}"]={
                "n":int(mask.sum()),"MAE":float(mean_absolute_error(true,pred)),
                "RMSE":float(np.sqrt(mean_squared_error(true,pred))),
                "R2":float(r2_score(true,pred))}
    summary={"status":"EXPLORATORY_RF_BASELINE_NOT_FINAL_TRAINING",
        "source_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
        "source_rows":len(raw),"processed_unique_structures":len(df),
        "excluded_structures_by_reason":excluded.reason.value_counts().to_dict() if len(excluded) else {},
        "scaffold_count":int(df.scaffold.nunique()),"split_counts":df.split.value_counts().to_dict(),
        "model":"Morgan radius=2 2048-bit RandomForest, 300 trees; scaffold-disjoint split",
        "rdkit_version":rdBase.rdkitVersion,"sklearn_version":sklearn.__version__,
        "random_state":42,"metrics":metrics,
        "limitation":"Assay and document effects remain; this does not establish mutant specificity or clinical efficacy."}
    df.to_csv(dest/"strict_v600e_scaffold_split_and_predictions.csv",index=False)
    excluded.to_csv(dest/"excluded_structures.csv",index=False)
    (dest/"rf_baseline_metrics.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    test=df.loc[df.split=="test"]
    fig,ax=plt.subplots(figsize=(6,5))
    ax.scatter(test.pIC50,test.rf_prediction_pIC50,s=18,alpha=.75)
    low=min(test.pIC50.min(),test.rf_prediction_pIC50.min())
    high=max(test.pIC50.max(),test.rf_prediction_pIC50.max())
    ax.plot([low,high],[low,high],linestyle="--")
    ax.set(xlabel="Measured pIC50",ylabel="RF predicted pIC50",title="Strict BRAF V600E RF (held-out scaffolds)")
    fig.tight_layout();fig.savefig(dest/"rf_test_scatter.png",dpi=160);plt.close(fig)
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
