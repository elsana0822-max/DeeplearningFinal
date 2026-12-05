#!/usr/bin/env python3
"""Real ADMET-AI inference for 20 authentic lead-conditioned Mol2Mol generated analogues.

Do not interpret output as measured toxicity, efficacy, or BRAF selectivity.
Verify exact generated SMILES and GNN/MLP provenance before starting inference.
"""
from pathlib import Path
from importlib.metadata import version
import hashlib,json,sys,time,datetime
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"experiment/results/reinvent4_lead_mol2mol"
SOURCE=OUT/"generated_GNN_MLP_predictions.csv"
META=OUT/"generated_prediction_manifest.json"
GEN=OUT/"mol2mol_generation_manifest.json"

def main():
    for p in (SOURCE,META,GEN):
        if not p.is_file():raise RuntimeError("Required REINVENT4 actual source absent: "+str(p))
    metadata=json.loads(META.read_text())
    generated=json.loads(GEN.read_text())
    x=pd.read_csv(SOURCE,encoding="utf-8-sig")
    if metadata.get("status")!="REAL_REINVENT4_LEAD_MOL2MOL_GNN_MLP_EXPLORATORY_INFERENCE":
        raise RuntimeError("No confirmed generated GNN/MLP predictions")
    if generated.get("status")!="ACTUAL_REINVENT4_MOL2MOL_TWO_SELECTED_LEADS_GENERATION_ONLY":
        raise RuntimeError("Missing verified official RNN generation")
    if len(x)!=20 or len(x)!=generated["filtered_candidates"] or not x.generated_id.is_unique or not x.canonical_smiles.is_unique:
        raise RuntimeError("Generated CSV count/uniqueness mismatch")
    import torch
    from admet_ai import ADMETModel
    ver=version("admet-ai")
    if ver!="2.0.1":raise RuntimeError("Expected ADMET-AI 2.0.1, not "+ver)
    torch.set_num_threads(2)
    model=ADMETModel(num_workers=0)
    all_data=[];columns=None
    smiles=x.canonical_smiles.astype(str).tolist()
    for start in range(0,len(smiles),24):
        batch=smiles[start:start+24]
        pred=model.predict(smiles=batch)
        if not isinstance(pred,pd.DataFrame) or len(pred)!=len(batch):
            raise RuntimeError("ADMET batch failed at "+str(start))
        if pred.index.astype(str).tolist()!=batch:
            raise RuntimeError("ADMET SMILES ID alignment failure")
        names=pred.columns.tolist()
        if columns is None:columns=names
        if names!=columns:raise RuntimeError("ADMET properties changed between batches")
        tmp=pred.copy()
        tmp.insert(0,"canonical_smiles",batch)
        all_data.append(tmp)
        print("ADMET inferred",start+len(batch),"/",len(smiles),flush=True)
    whole=pd.concat(all_data,ignore_index=True).rename(columns={name:"ADMET_AI__"+name for name in columns})
    result=x.merge(whole,on="canonical_smiles",how="left",sort=False,validate="one_to_one")
    if len(result)!=len(x) or result.generated_id.tolist()!=x.generated_id.tolist():
        raise RuntimeError("ADMET generated molecule rows misaligned")
    col=[name for name in result.columns if name.startswith("ADMET_AI__")]
    if len(col)<50:raise RuntimeError("Expected many actual ADMET endpoints")
    missing={name:int(result[name].isna().sum()) for name in col}
    if any(np.isinf(pd.to_numeric(result[name],errors="coerce")).any() for name in col):
        raise RuntimeError("Inf ADMET output")
    target=OUT/"generated_GNN_MLP_ADMET_predictions.csv"
    result.to_csv(target,index=False)
    manifest={
      "status":"REAL_REINVENT4_LEAD_MOL2MOL_GNN_MLP_ADMET_INFERENCE",
      "admet_ai_version":ver,
      "molecules":len(result),
      "admet_columns":len(col),
      "missing_total":sum(missing.values()),
      "missing_by_endpoint":missing,
      "source_SHA256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
      "output_SHA256":hashlib.sha256(target.read_bytes()).hexdigest(),
      "scientific_warning":"These are predicted endpoints for two-lead Mol2Mol analogues, not measured toxicity/BRAF selectivity or actual GNINA docking.",
      "note":"104 ADMET columns include percentiles; NOT 104 separate models.",
      "evaluated_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
      "torch_version":torch.__version__,
    }
    (OUT/"generated_ADMET_manifest.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False)+"\n")
    (OUT/"generated_ADMET_failure.json").unlink(missing_ok=True)
    print(json.dumps({"status":manifest["status"],"count":len(result),"admet_fields":len(col),"missing":manifest["missing_total"]},indent=2))
if __name__=="__main__":
  try:main()
  except BaseException as e:
    import traceback
    (OUT/"generated_ADMET_failure.json").write_text(json.dumps({"status":"FAILED_GENERATED_ADMET_NOT_CLAIMED","error":str(e),"traceback":traceback.format_exc()[-3200:]},ensure_ascii=False,indent=2))
    raise
