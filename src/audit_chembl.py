#!/usr/bin/env python3
"""Strict preliminary BRAF-V600E IC50 audit. Unknown WT/variant = unverified.

Do not use PASS_PRELIMINARY for model training without manual assay checks
and additional RDKit chemical QC.
"""
from __future__ import annotations
import csv
import json
import math
import re
from collections import Counter,defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/"experiment"/"data"
RAW=DATA/"raw"
RESULT=ROOT/"experiment"/"results"
V600E=re.compile(r"\bV\s*600\s*E\b|\bVAL\s*600\s*GLU\b|p\.Val600Glu",re.I)
OTHER_V600=re.compile(r"\bV\s*600\s*(?:K|D|R|M|G|A)\b",re.I)
EXPLICIT_WT=re.compile(r"\b(?:WILD[\s-]*TYPE|WT)\b",re.I)

def read_jsonl(path):
    with path.open(encoding="utf-8") as fp:
        for n,line in enumerate(fp,1):
            if line.strip():
                try:
                    yield json.loads(line)
                except Exception as exc:
                    raise ValueError(f"{path.name}:{n}: bad JSON: {exc}")

def first_nonempty(*values):
    for value in values:
        if value is not None and str(value).strip():
            return str(value).strip()
    return ""

def variant_bucket(activity,assay):
    metadata=first_nonempty(activity.get("assay_variant_mutation"),
                             assay.get("variant_sequence_mutation"),
                             assay.get("assay_variant_mutation"))
    description=first_nonempty(activity.get("assay_description"),
                                assay.get("description"))
    if metadata:
        if V600E.search(metadata):
            mutations=re.findall(r"(?<!\w)[A-Z]\d{2,4}[A-Z](?!\w)",metadata.upper())
            if len(set(mutations))>1:
                return "V600E_PLUS_OTHER_MUTATIONS"
            return "V600E_CONFIRMED"
        if EXPLICIT_WT.search(metadata):
            return "WT_EXPLICIT"
        return "OTHER_VARIANT"
    if V600E.search(description):
        return "V600E_DESCRIPTION_ONLY"
    if OTHER_V600.search(description):
        return "OTHER_VARIANT_DESCRIPTION"
    if EXPLICIT_WT.search(description):
        return "WT_DESCRIPTION_ONLY"
    return "VARIANT_UNRESOLVED"

def audit_activity(activity,assay):
    bucket=variant_bucket(activity,assay)
    reasons=[]
    assay_type=first_nonempty(activity.get("assay_type"),assay.get("assay_type"))
    confidence=first_nonempty(activity.get("confidence_score"),assay.get("confidence_score"))
    relation=first_nonempty(activity.get("standard_relation"))
    units=first_nonempty(activity.get("standard_units"))
    smiles=first_nonempty(activity.get("canonical_smiles"))
    validity=first_nonempty(activity.get("data_validity_comment"))
    raw_value=activity.get("standard_value")
    if bucket!="V600E_CONFIRMED":
        reasons.append("unconfirmed_variant:"+bucket)
    if assay_type!="B":
        reasons.append("non_binding_assay")
    try:
        if int(confidence)<8:
            reasons.append("low_target_confidence")
    except (ValueError,TypeError):
        reasons.append("missing_target_confidence")
    if relation!="=":
        reasons.append("censored_or_unqualified_measurement")
    if units!="nM":
        reasons.append("non_nM_units")
    if validity:
        reasons.append("data_validity_comment")
    if str(activity.get("potential_duplicate","")).lower() in ("true","1"):
        reasons.append("potential_duplicate")
    if not smiles:
        reasons.append("missing_smiles")
    try:
        nm=float(raw_value)
        if not 0<nm<math.inf:
            raise ValueError()
    except (ValueError,TypeError):
        reasons.append("invalid_ic50")
        nm=None
    pic50=9-math.log10(nm) if nm is not None else None
    return dict(
        activity_id=activity.get("activity_id"),assay_chembl_id=activity.get("assay_chembl_id"),
        molecule_chembl_id=activity.get("molecule_chembl_id"),canonical_smiles=smiles,
        variant_class=bucket,assay_type=assay_type,confidence_score=confidence,
        standard_type=activity.get("standard_type"),standard_relation=relation,
        standard_units=units,standard_value=raw_value,pIC50=pic50,
        status="PASS_PRELIMINARY" if not reasons else "EXCLUDE_OR_REVIEW",
        reason=";".join(reasons),
        assay_description=first_nonempty(activity.get("assay_description"),assay.get("description")))

def write_csv(path,rows,fields):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",newline="",encoding="utf-8-sig") as fp:
        writer=csv.DictWriter(fp,fieldnames=fields,extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

def main():
    status_path=DATA/"download_status.json"
    if not status_path.exists():
        raise SystemExit("Missing download_status.json: run fetch_chembl.py")
    status=json.loads(status_path.read_text(encoding="utf-8"))
    if status.get("status")!="COMPLETE" or any(
        status.get("queries",{}).get(x,{}).get("status")!="COMPLETE" 
        for x in ("assay","activity")):
        raise SystemExit("Download is not COMPLETE. Audit stopped.")
    assays={x["assay_chembl_id"]:x for x in read_jsonl(RAW/"assays.jsonl")}
    activities=list(read_jsonl(RAW/"ic50_activities.jsonl"))
    expected=status["queries"]["activity"]["records"]
    if len(activities)!=expected:
        raise SystemExit("Raw records do not match download manifest")
    if any(x.get("assay_chembl_id") not in assays for x in activities):
        raise SystemExit("Missing linked assays. Audit stopped.")
    out=[audit_activity(x,assays[x["assay_chembl_id"]]) for x in activities]
    fields=["activity_id","assay_chembl_id","molecule_chembl_id","canonical_smiles",
            "variant_class","assay_type","confidence_score","standard_type",
            "standard_relation","standard_units","standard_value","pIC50",
            "status","reason","assay_description"]
    RESULT.mkdir(parents=True,exist_ok=True)
    write_csv(RESULT/"braf_ic50_full_audit.csv",out,fields)
    selected=[x for x in out if x["status"]=="PASS_PRELIMINARY"]
    write_csv(RESULT/"v600e_preliminary_ic50.csv",selected,fields)
    groups=defaultdict(list)
    for row in selected:
        groups[row["molecule_chembl_id"]].append(row["pIC50"])
    summary={
        "status":"PRELIMINARY_NOT_TRAINING_READY",
        "total_target_ic50_records":len(out),
        "variant_class_counts":dict(Counter(x["variant_class"] for x in out)),
        "status_counts":dict(Counter(x["status"] for x in out)),
        "exclusion_reason_counts":dict(Counter(y for x in out for y in x["reason"].split(";") if y)),
        "preliminary_v600e_rows":len(selected),
        "preliminary_unique_molecules":len(groups),
        "important_limitation":"Assay type B is not definitive single-protein evidence. Manually review descriptions and validate structures/duplicates before GNN training."}
    (RESULT/"audit_summary.json").write_text(
        json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    write_csv(RESULT/"counts.csv",[
        {"stage":"all_target_ic50","count":len(out),"meaning":"All target BRAF IC50 source rows"},
        {"stage":"v600e_preliminary","count":len(selected),"meaning":"Strict preliminary V600E + binding/quality filter"},
        {"stage":"v600e_unique_molecules_preliminary","count":len(groups),"meaning":"Compound IDs before additional manual QC"}],
        ["stage","count","meaning"])
    print(json.dumps(summary,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
