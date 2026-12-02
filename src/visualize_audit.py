#!/usr/bin/env python3
"""Visualize actual observed ChEMBL stage counts; refuse absent results."""
from pathlib import Path
import csv
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
file=ROOT/"experiment"/"results"/"counts.csv"
if not file.exists():
    raise SystemExit("Missing counts.csv. Run fetch_chembl.py and audit_chembl.py first.")
with file.open(encoding="utf-8-sig",newline="") as fp:
    rows=list(csv.DictReader(fp))
if not rows:
    raise SystemExit("Empty counts.csv")
labels=[x["stage"].replace("_","\n") for x in rows]
values=[int(x["count"]) for x in rows]
fig,ax=plt.subplots(figsize=(9,4.6))
ax.barh(labels[::-1],values[::-1])
ax.set_xlabel("Observed records / distinct molecules")
ax.set_title("ChEMBL BRAF IC50 audit — actual counts, NOT ML predictions")
for idx,n in enumerate(values[::-1]):
    ax.text(n,idx,f" {n:,}",va="center")
ax.set_xlim(0,max(values)*1.18 if max(values)>0 else 1)
fig.tight_layout()
dest=ROOT/"experiment"/"figures"/"chembl_audit_counts.png"
dest.parent.mkdir(parents=True,exist_ok=True)
fig.savefig(dest,dpi=180)
print(dest)
