"""Restore exact archive bytes only after proving semantic equivalence; retain prior copies."""
from pathlib import Path
from zipfile import ZipFile
import csv, io, json, hashlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'report/refresh'
OUT.mkdir(parents=True,exist_ok=True)
def sha(b): return hashlib.sha256(b).hexdigest()
def equivalent(p,a,b):
    if p.suffix=='.json':
        return json.loads(a.decode('utf-8-sig'))==json.loads(b.decode('utf-8-sig'))
    if p.suffix=='.csv':
        def rows(x): return list(csv.reader(io.StringIO(x.decode('utf-8-sig'),newline='')))
        return rows(a)==rows(b)
    return False
records=[]; pending=[]
for r in csv.DictReader((ROOT/'ARTIFACT_MANIFEST.csv').open(encoding='utf-8')):
    p=ROOT/r['stored_path']
    assert p.resolve().is_relative_to(ROOT.resolve())
    with ZipFile(ROOT/'experiment/original_run_zips'/r['origin_zip']) as z:
        raw=z.read(r['original_path'])
    assert sha(raw)==r['sha256'] and len(raw)==int(r['bytes'])
    if not p.exists(): continue
    old=p.read_bytes()
    if old==raw: continue
    try: same=equivalent(p,old,raw)
    except Exception: same=False
    records.append({'path':r['stored_path'],'previous_sha256':sha(old),'original_sha256':sha(raw),'semantic_equal':same})
    if same: pending.append((p,old,raw))
report={'status':'BLOCKED_CONTENT_DIFFERENCE' if any(not x['semantic_equal'] for x in records) else 'EQUIVALENT_FORMAT_DIFFERENCES_ONLY','records':records}
(OUT/'archive_reconciliation.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
if report['status'].startswith('BLOCKED'): raise SystemExit(1)
for p,old,raw in pending:
    backup=OUT/'previous_bytes'/p.relative_to(ROOT)
    backup.parent.mkdir(parents=True,exist_ok=True)
    backup.write_bytes(old)
    p.write_bytes(raw)
    assert sha(p.read_bytes())==sha(raw)
