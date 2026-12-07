#!/usr/bin/env python3
"""Describe the two stored screening priorities from their actual molecular graphs.

No predictions, docking, or original result files are changed. Run from any cwd:
    python scripts/build_final_candidate_structure_evidence.py
Requires RDKit. Atom indices refer to the stored source SMILES parsed by RDKit.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

from rdkit import Chem, rdBase
from rdkit.Chem import Descriptors, Lipinski, rdCIPLabeler, rdMolDescriptors


SOURCE = Path("experiment/screening/independent_chembl/gnina_pilot/final_selection/balanced_followup_shortlist.csv")
CROSSCHECK = Path("experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv")
FIGURE = SOURCE.parent / "priority_2D_structures.png"
OUTPUT = SOURCE.parent / "structure_evidence"
IDS = ("CHEMBL7312", "CHEMBL266979")
PATTERNS = {
    "ester": "[CX3](=[OX1])[OX2H0][#6]",
    "methyl_ester": "[CX3](=[OX1])[OX2H0][CH3]",
    "ketone": "[CX3](=[OX1])([#6])[#6]",
    "alcohol": "[OX2H][CX4]",
    "secondary_alcohol": "[CX4;H1]([OX2H])([#6])[#6]",
    "tertiary_alcohol": "[CX4;H0]([OX2H])([#6])([#6])[#6]",
    "secondary_amine_nonamide": "[NX3;H1;!$(NC=O)]([#6])[#6]",
    "carbon_carbon_double_bond": "[CX3]=[CX3]",
    "tert_butyl": "[CX4]([CH3])([CH3])[CH3]",
}


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_rows(path: Path) -> dict[str, dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return {r["molecule_chembl_id"]: r for r in csv.DictReader(handle)}


def describe(row: dict[str, str]) -> tuple[dict, dict]:
    mol = Chem.MolFromSmiles(row["canonical_smiles"])
    if mol is None:
        raise ValueError(f"Invalid source SMILES: {row['molecule_chembl_id']}")
    Chem.AssignStereochemistry(mol, cleanIt=True, force=True)
    rdCIPLabeler.AssignCIPLabels(mol)
    stereo = Chem.FindMolChiralCenters(mol, includeUnassigned=True, useLegacyImplementation=False)
    groups = {}
    for name, smarts in PATTERNS.items():
        query = Chem.MolFromSmarts(smarts)
        matches = mol.GetSubstructMatches(query, uniquify=True)
        groups[name] = {"smarts": smarts, "count": len(matches), "atom_index_matches": [list(m) for m in matches]}
    alkenes = [
        {"atom_indices": [b.GetBeginAtomIdx(), b.GetEndAtomIdx()],
         "CIP_E_Z": b.GetProp("_CIPCode") if b.HasProp("_CIPCode") else "UNASSIGNED"}
        for b in mol.GetBonds()
        if b.GetBondType() == Chem.BondType.DOUBLE
        and b.GetBeginAtom().GetAtomicNum() == 6 and b.GetEndAtom().GetAtomicNum() == 6
    ]
    result = {
        "molecule_chembl_id": row["molecule_chembl_id"],
        "source_smiles": row["canonical_smiles"],
        "RDKit_canonical_isomeric_smiles": Chem.MolToSmiles(mol, isomericSmiles=True),
        "molecular_formula": rdMolDescriptors.CalcMolFormula(mol),
        "molecular_weight_Da": round(Descriptors.MolWt(mol), 3),
        "heavy_atoms": mol.GetNumHeavyAtoms(),
        "rings": rdMolDescriptors.CalcNumRings(mol),
        "aromatic_rings": rdMolDescriptors.CalcNumAromaticRings(mol),
        "HBD": Lipinski.NumHDonors(mol),
        "HBA": Lipinski.NumHAcceptors(mol),
        "rotatable_bonds_RDKit_Strict": rdMolDescriptors.CalcNumRotatableBonds(mol, rdMolDescriptors.NumRotatableBondsOptions.Strict),
        "assigned_tetrahedral_centers": sum(label != "?" for _, label in stereo),
        "unassigned_tetrahedral_centers": sum(label == "?" for _, label in stereo),
        "assigned_alkene_E_Z_bonds": sum(b["CIP_E_Z"] in ("E", "Z") for b in alkenes),
        **{f"functional_group_{name}": values["count"] for name, values in groups.items()},
    }
    for field, source_field in (("molecular_weight_Da", "mw"), ("HBD", "hbd"), ("HBA", "hba")):
        if abs(float(result[field]) - float(row[source_field])) > 0.001:
            raise ValueError(f"Source descriptor mismatch: {row['molecule_chembl_id']} {field}")
    detail = {
        "molecule_chembl_id": row["molecule_chembl_id"],
        "functional_groups": groups,
        "ring_atom_indices": [list(ring) for ring in mol.GetRingInfo().AtomRings()],
        "tetrahedral_centers": [{"atom_index": index, "CIP": label} for index, label in stereo],
        "alkene_stereochemistry": alkenes,
        "atoms": [{"index": atom.GetIdx(), "element": atom.GetSymbol(), "hydrogen_count": atom.GetTotalNumHs(),
                   "formal_charge": atom.GetFormalCharge(), "in_ring": atom.IsInRing()} for atom in mol.GetAtoms()],
        "bonds": [{"atom_indices": [b.GetBeginAtomIdx(), b.GetEndAtomIdx()], "type": str(b.GetBondType())} for b in mol.GetBonds()],
    }
    return result, detail


README = """# 최종 우선 검토 구조 두 개의 분자구조 설명 근거

이 자료는 실제 선정된 **CHEMBL7312·CHEMBL266979의 저장 SMILES를 직접 해석**한 보고서 지원 근거다. 두 구조는 계산상 후속 검토 우선순위이며 실측 BRAF 저해제나 임상 후보로 확정한 것이 아니다. 신규 유사체와 구분하며 원본 선택표·구조 그림을 변경하지 않았다.

## 구조와 계산한 특성

| 항목 | CHEMBL7312 | CHEMBL266979 |
|---|---|---|
| 분자식 | C13H25NO3 | C22H36O5 |
| 분자량 (Da) | 243.347 | 380.525 |
| 고리 / 방향족 고리 | 1 / 0 | 1 / 0 |
| 중심 고리 | 포화 cyclopentane | cyclopentanone (고리 안 케톤) |
| HBD / HBA | 2 / 4 | 2 / 5 |
| 회전 가능 결합 (RDKit Strict) | 5 | 12 |
| 지정 / 미지정 사면체 입체중심 | 0 / 1 | 3 / 1 |
| C=C와 입체표기 | 없음 | 2개, E 1개·Z 1개 |

HBD·HBA와 회전 가능 결합 수는 저장된 중성 SMILES와 명시한 RDKit 정의의 구조 기술자다. 특정 pH의 전하·양성자화 상태나 실제 단백질과의 수소결합 수를 의미하지 않는다. 작용기 SMARTS는 겹칠 수 있다. 예를 들어 methyl ester는 ester에, secondary/tertiary alcohol은 alcohol에 포함되므로 이 열을 단순 합산하지 않는다.

## CHEMBL7312: 작은 포화 고리와 아미노알코올을 잇는 에스터

다섯 탄소로 이루어진 **포화 cyclopentane 고리**가 고리 밖의 carbonyl 탄소에 연결된다. 연결 순서는 **cyclopentane–C(=O)–O–CH2–CH(OH)–CH2–NH–C(CH3)3**다. 즉 cyclopentanecarboxylate 부분과 세 탄소의 아미노알코올 사슬을 **에스터**가 연결하고, 사슬 끝의 **2차 아민**에는 **tert-butyl**기가 붙어 있다. 에스터 1개, 2차 알코올 1개, 2차 아민 1개가 확인되며 방향족 고리나 C=C는 없다. OH를 가진 사슬 탄소는 입체중심이지만 원본 SMILES는 그 배치를 지정하지 않는다.

보고서에서는 이 구조가 비교 대상보다 작고 회전 가능 결합이 적으며 아민·알코올·에스터를 함께 가진다는 점을 서술할 수 있다. 이 구조 차이만으로 더 잘 녹거나 더 강하게 결합한다고 확정하지 않는다. 용해도·활성·독성 결과는 해당 모델의 별도 예측표를 인용하고, 작용기의 존재를 BRAF 결합기전이나 약효 증거로 바꾸지 않는다.

## CHEMBL266979: hydroxycyclopentanone 중심과 두 불포화 측쇄

중심은 **비방향족 5원 cyclopentanone 고리**이며 고리 탄소 하나에 **2차 알코올**이 있다. 인접한 두 고리 탄소에서 서로 다른 긴 측쇄가 뻗는다. 한쪽 측쇄의 고리에서 바깥으로 향한 연결은 **고리–CH=CH–CH2–C(OH)(CH3)–CH2–CH2–CH2–CH3**이며, 이 C=C는 **E**, 가지친 OH 탄소의 알코올은 **3차 알코올**이다. 다른 쪽은 **고리–CH2–CH2–CH=CH–CH2–CH2–C(=O)–O–CH3**로 이어지는 **methyl ester** 말단 사슬이며, 이 C=C는 **Z**다.

따라서 전체 구조에서 **고리 케톤 1개, 에스터 1개, 알코올 2개, C=C 2개**가 확인된다. 질소와 방향족 고리는 없다. 저장 SMILES에는 고리의 사면체 입체중심 3개가 지정되어 있고, 가지친 3차 알코올 탄소의 입체배치는 미지정이다. 원본 SMILES 순서로 부여한 원자 인덱스와 CIP 표기는 `structure_details.json`에 있으므로 원자 인덱스를 정식 화합물 명명의 위치 번호로 쓰지 않는다.

CHEMBL7312보다 더 큰 분자량과 더 많은 회전 가능 결합, 긴 탄소 사슬을 갖는다는 점이 구조 비교의 근거다. 두 OH와 carbonyl들이 존재하지만 이것만으로 높은 용해도·선택성·안전성을 보장하지 않는다. 긴 측쇄의 존재와 도킹 점수의 차이를 인과적 SAR로 단정하지 않는다.

## 보고서 그림과 해석의 한계

기존 [두 구조의 실제 2D 그림](../priority_2D_structures.png)을 사용하고 그림의 ID를 이 설명과 연결한다. 그림 아래에는 중심 고리, 에스터/아민/알코올 또는 케톤·불포화 측쇄, 미지정 입체중심을 짧게 설명한다. 이 자료는 **분자 그래프와 기술자**의 근거다. 결합 포켓 접촉을 설명하려면 별도 실제 pose·접촉 분석을 사용해야 하며, 여기서 특정 잔기와의 수소결합·pharmacophore·표적 선택성·작용기별 활성 기여를 새로 주장하지 않는다. 현재 구조의 SMILES가 서로 다르다는 사실만으로 전 세계 신규성도 주장하지 않는다.

## 재생과 출처

저장소 루트에서 `python scripts/build_final_candidate_structure_evidence.py`를 실행한다. `balanced_followup_shortlist.csv`의 두 ID·정확한 SMILES를 `pilot_20_complete_multimodel_after_retry.csv`와 대조하고 RDKit으로 계산한다. 물성 중 분자량·HBD·HBA는 선택표의 기존 값과도 대조한다. `structure_descriptors.csv`는 두 행의 결과, `structure_details.json`은 원자·결합·고리·SMARTS 매치·입체표기, `manifest.json`은 원본·코드·그림·출력 SHA256과 RDKit 버전을 기록한다. 원본 예측과 도킹을 재실행하지 않는다.
"""


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().repo_root.resolve()
    source = load_rows(root / SOURCE)
    crosscheck = load_rows(root / CROSSCHECK)
    if set(source) != set(IDS):
        raise ValueError("Expected exactly the two stored final priorities")
    rows, details = [], []
    for identifier in IDS:
        if source[identifier]["canonical_smiles"] != crosscheck[identifier]["canonical_smiles"]:
            raise ValueError(f"Source ID/SMILES mismatch: {identifier}")
        row, detail = describe(source[identifier])
        rows.append(row)
        details.append(detail)
    output = root / OUTPUT
    output.mkdir(parents=True, exist_ok=True)
    with (output / "structure_descriptors.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (output / "structure_details.json").write_text(json.dumps({
        "atom_index_convention": "Zero-based RDKit indices from the exact stored source SMILES, not IUPAC locants",
        "functional_group_counts_can_overlap": True,
        "structures": details,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (output / "README.md").write_text(README, encoding="utf-8")
    sources = (SOURCE, CROSSCHECK, FIGURE)
    manifest = {
        "status": "VERIFIED_STORED_TWO_PRIORITY_MOLECULAR_GRAPHS",
        "rdkit_version": rdBase.rdkitVersion,
        "source_files": {str(path): {"sha256": sha(root / path), "size_bytes": (root / path).stat().st_size} for path in sources},
        "code_path": "scripts/build_final_candidate_structure_evidence.py",
        "code_sha256": sha(Path(__file__)),
        "ids": list(IDS),
        "checks": {"exact_two_selected_IDs": True, "exact_SMILES_match_stored_20": True, "MW_HBD_HBA_match_source": True},
        "new_model_inference_or_docking": False,
        "formal_name_or_binding_mechanism_assigned": False,
        "descriptor_definition": "RDKit graph descriptors for the stored neutral SMILES; Strict rotatable-bond option; overlapping SMARTS counts",
        "outputs": {path.name: {"sha256": sha(path), "size_bytes": path.stat().st_size} for path in sorted(output.iterdir()) if path.is_file() and path.name != "manifest.json"},
    }
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": manifest["status"], "rows": len(rows), "output": str(OUTPUT), "rdkit": rdBase.rdkitVersion}))


if __name__ == "__main__":
    main()
