#!/usr/bin/env python3
"""Restore and verify user-run GNINA 20-candidate SDF/log originals from the pinned ZIP.

This never docks new molecules, recomputes scores, or mutates historical results.
The original ZIP is immutable and carries the exact 98 source files. Extracted
copies are placed in a distinct subtree to preserve earlier partial pilot data.
"""
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

import numpy as np
import pandas as pd
from rdkit import Chem

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / 'experiment/original_run_zips/DeeplearningFinal_GNINA_20_FinalAfterRetry.zip'
EXPECTED_ZIP_SHA256 = '4efab4bffc2ccc3d29329c2c14ae7042e7273e7575dbfe1fd333ba54dc87d2a0'
SOURCE_PREFIX = 'experiment/results/gnina_candidates_20/'
DEST_ROOT = ROOT / 'experiment/results/gnina_candidates_20/final_original'
SCORE_DIR = ROOT / 'experiment/results/gnina_candidates_20'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def restore():
    if not ZIP.is_file():
        raise FileNotFoundError('Missing source ZIP: ' + str(ZIP))
    src_hash = digest(ZIP.read_bytes())
    if src_hash != EXPECTED_ZIP_SHA256:
        raise ValueError('Original user ZIP SHA256 mismatch; refuse to restore')
    records = []
    created = existing = 0
    with ZipFile(ZIP) as z:
        if z.testzip() is not None:
            raise ValueError('ZIP CRC validation failed')
        all_files = [x for x in z.infolist() if not x.is_dir()]
        if len(all_files) != 98:
            raise ValueError(f'Expected 98 original files, got {len(all_files)}')
        seen = set()
        for entry in all_files:
            name = entry.filename
            if not name.startswith(SOURCE_PREFIX):
                raise ValueError('Unexpected source ZIP entry: ' + name)
            relative = PurePosixPath(name[len(SOURCE_PREFIX):])
            if relative.is_absolute() or not relative.parts or any(x in ('..', '.') for x in relative.parts):
                raise ValueError('Unsafe ZIP entry: ' + name)
            if str(relative) in seen:
                raise ValueError('Duplicate ZIP entry: ' + name)
            seen.add(str(relative))
            dest = DEST_ROOT.joinpath(*relative.parts)
            if not dest.resolve().is_relative_to(DEST_ROOT.resolve()):
                raise ValueError('ZIP path escaped destination: ' + name)
            data = z.read(entry)
            if dest.is_file():
                if digest(dest.read_bytes()) != digest(data):
                    raise ValueError('Existing original-file content mismatch: ' + str(dest))
                existing += 1
            else:
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
                created += 1
            records.append({'path': str(relative), 'size_bytes': len(data), 'sha256': digest(data)})

    source_manifest = json.loads((DEST_ROOT / 'docking_manifest.json').read_text(encoding='utf-8'))
    if source_manifest.get('counts') != {'success': 20, 'failed': 0, 'not_run': 0}:
        raise ValueError('Final dock manifest is not 20 successes')
    original_rows = pd.read_csv(DEST_ROOT / 'candidate_docking_results.csv')
    original_poses = pd.read_csv(DEST_ROOT / 'all_docking_pose_scores.csv')
    github_rows = pd.read_csv(SCORE_DIR / 'candidate_docking_results_final_after_retry.csv')
    github_poses = pd.read_csv(SCORE_DIR / 'all_docking_pose_scores_final_after_retry.csv')
    if len(original_rows) != 20 or len(github_rows) != 20:
        raise ValueError('Expected 20 score rows')
    if len(original_poses) != 100 or len(github_poses) != 100:
        raise ValueError('Expected 100 pose rows')
    if original_rows.molecule_chembl_id.nunique() != 20 or original_poses.molecule_chembl_id.nunique() != 20:
        raise ValueError('Duplicate or missing compound IDs')
    joined = original_rows.merge(github_rows, on=['molecule_chembl_id', 'canonical_smiles'],
                                 suffixes=('_original', '_stored'), validate='one_to_one')
    if len(joined) != 20:
        raise ValueError('Original and stored docking IDs/SMILES differ')
    for key in ['affinity_kcal_mol', 'cnn_pose_score', 'cnn_affinity']:
        if not np.allclose(joined[key + '_original'], joined[key + '_stored'], atol=1e-6):
            raise ValueError('Score values differ: ' + key)
    pair = original_poses.merge(github_poses, on=['molecule_chembl_id', 'pose_rank'],
                                suffixes=('_original', '_stored'), validate='one_to_one')
    if len(pair) != 100:
        raise ValueError('Original and stored pose keys differ')
    for key in ['minimizedAffinity', 'CNNscore', 'CNNaffinity']:
        if not np.allclose(pair[key + '_original'], pair[key + '_stored'], atol=1e-6):
            raise ValueError('Pose scores differ: ' + key)
    for cid in original_rows.molecule_chembl_id:
        file = DEST_ROOT / 'docked_poses' / f'{cid}.sdf'
        if not file.is_file():
            raise ValueError('Missing raw original docking SDF: ' + cid)
        molecules = [m for m in Chem.SDMolSupplier(str(file), removeHs=False) if m is not None]
        if len(molecules) != 5:
            raise ValueError('Expected exactly 5 actual poses in: ' + cid)
        scores = original_poses.loc[original_poses.molecule_chembl_id == cid].sort_values('pose_rank')
        for molecule, (_, row) in zip(molecules, scores.iterrows()):
            if molecule.GetNumConformers() != 1:
                raise ValueError('Missing 3D coordinates: ' + cid)
            for attr, col in [('minimizedAffinity','minimizedAffinity'), ('CNNscore','CNNscore'), ('CNNaffinity','CNNaffinity')]:
                if not molecule.HasProp(attr) or abs(float(molecule.GetProp(attr))-float(row[col])) > 1e-6:
                    raise ValueError(f'Original SDF score mismatch: {cid} {attr}')
    report = {
        'status': 'PASS_RAW_GNINA_RESTORED_ALL_98_FILES_AND_100_POSES',
        'source_zip': str(ZIP.relative_to(ROOT)),
        'source_zip_sha256': src_hash,
        'restored_original_files': len(records),
        'docked_molecules': 20, 'pose_sdfs_scored': 100,
        'reconstruction_note': 'The extracted final_original files are byte-identical to the FinalAfterRetry ZIP; historical partial-run files outside final_original remain unchanged.',
        'original_file_hashes': records,
    }
    out = DEST_ROOT / 'RESTORATION_MANIFEST.json'
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({**{k: report[k] for k in ('status', 'source_zip_sha256','restored_original_files','docked_molecules','pose_sdfs_scored')}, 'created_files':created, 'already_matching_files':existing}, indent=2))
    return report


if __name__ == '__main__':
    restore()