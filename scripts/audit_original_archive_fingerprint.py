#!/usr/bin/env python3
"""Non-mutating comparison: tracked files vs byte-identical user-provided ZIP archive.
Do not overwrite divergent files silently; list all differences before reconciling."""
from pathlib import Path
from zipfile import ZipFile
import csv,json,hashlib
ROOT=Path(__file__).resolve().parents[1]
MAN=ROOT/'ARTIFACT_MANIFEST.csv'
ARCH=ROOT/'experiment/original_run_zips'
OUT=ROOT/'experiment/results/pre_solar_validation'
OUT.mkdir(parents=True,exist_ok=True)
archs={f.name:f for f in ARCH.glob('*.zip')}
rows=list(csv.DictReader(MAN.open(encoding='utf-8')))
results=[]
for archive in sorted({r['origin_zip'] for r in rows}):
    if archive not in archs:raise RuntimeError('Original ZIP missing '+archive)
    with ZipFile(archs[archive]) as z:
        for r in (x for x in rows if x['origin_zip']==archive):
            raw=z.read(r['original_path'])
            sha=hashlib.sha256(raw).hexdigest()
            if sha!=r['sha256'] or len(raw)!=int(r['bytes']):
                raise RuntimeError('Source ZIP entry is inconsistent with manifest '+r['stored_path'])
            dest=ROOT/r['stored_path']
            kind='MISSING_RECOVERABLE' if not dest.exists() else 'IDENTICAL'
            if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()!=sha:
                kind='CONFLICT_DIFFERENT_BYTES'
                if dest.suffix.lower()=='.json':
                    try:
                        if json.loads(raw.decode('utf-8'))==json.loads(dest.read_text(encoding='utf-8')):
                            kind='JSON_SAME_SEMANTICS_DIFFERENT_FORMAT'
                    except Exception:pass
            results.append({'origin_zip':archive,'path':r['stored_path'],
                            'status':kind,'expected_sha256':sha,
                            'tracked_sha256':hashlib.sha256(dest.read_bytes()).hexdigest() if dest.exists() else None})
counts={}
for r in results:counts[r['status']]=counts.get(r['status'],0)+1
report={'status':'ARCHIVE_AUDIT_NON_MUTATING','total_entries':len(results),
    'counts':counts,'conflicts':[r for r in results if r['status'] not in ('IDENTICAL','MISSING_RECOVERABLE')]}
(OUT/'original_archive_audit.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps({'total':len(results),'counts':counts,'conflicts':report['conflicts']},indent=2,ensure_ascii=False))
