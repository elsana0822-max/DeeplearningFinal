#!/usr/bin/env python3
"""Restore all original user-run experiment artifacts after git clone.

Does not overwrite divergent existing files. All restores are byte-identical to
user-uploaded ZIPs and checked against ARTIFACT_MANIFEST.csv.
"""
from pathlib import Path,PurePosixPath
from zipfile import ZipFile
import csv,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
ZIP_DIR=ROOT/'experiment/original_run_zips'
MAPPING={
'DeeplearningFinal_Codex_stage1_compact.zip':'CODEX',
'DeeplearningFinal_RF_Colab_Result.zip':'DEFAULT',
'DeeplearningFinal_Strict_GNN_Result.zip':'DEFAULT',
'DeeplearningFinal_ESOL_MLP_Result.zip':'DEFAULT',
'DeeplearningFinal_ADMET_Result.zip':'DEFAULT',
'DeeplearningFinal_GNINA_Redocking_Result.zip':'DEFAULT',
}
manifest={}
with (ROOT/'ARTIFACT_MANIFEST.csv').open(encoding='utf-8',newline='') as fp:
    for row in csv.DictReader(fp):
        manifest[(row['origin_zip'],row['original_path'])]=row
n_created=n_verified=0
for archive,kind in MAPPING.items():
    path=ZIP_DIR/archive
    if not path.exists():raise RuntimeError(f'Missing original experiment ZIP: {path}')
    with ZipFile(path) as z:
        for info in z.infolist():
            if info.is_dir():continue
            name=info.filename
            if (archive,name) not in manifest:
                raise RuntimeError(f'Unlisted ZIP entry: {archive} / {name}')
            row=manifest[(archive,name)]
            dest=ROOT/row['stored_path']
            if not dest.resolve().is_relative_to(ROOT.resolve()):
                raise RuntimeError('Unsafe ZIP path: '+str(dest))
            data=z.read(info)
            sha=hashlib.sha256(data).hexdigest()
            if sha!=row['sha256'] or len(data)!=int(row['bytes']):
                raise RuntimeError('SHA256/size differs from source manifest: '+name)
            if dest.exists():
                if hashlib.sha256(dest.read_bytes()).hexdigest()!=sha:
                    raise RuntimeError('Refusing to overwrite different existing file: '+str(dest))
                n_verified+=1
                continue
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(data)
            n_created+=1
print('Restore complete: new files',n_created,'already matching',n_verified,'total validated',n_created+n_verified)