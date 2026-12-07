#!/usr/bin/env python3
"""Verify saved Mol2Mol evidence and create a current-state derived scorecard.

No training, generation, model inference, docking or source-artifact rewriting.
"""
from __future__ import annotations
import csv
import hashlib
import io
import json
import math
import platform
import subprocess
import zipfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from rdkit import Chem, DataStructs, rdBase
from rdkit.Chem import rdFingerprintGenerator
from rdkit.Chem.Scaffolds import MurckoScaffold

ROOT = Path(__file__).resolve().parents[1]
BASE = "experiment/results/reinvent4_lead_mol2mol"
OUT = ROOT / BASE / "current_evidence"
SEED_IDS = ("CHEMBL7312", "CHEMBL266979")
ACTIVITY = "GNN_predicted_pIC50_NOT_MEASURED"
SOLUBILITY = "ESOL_MLP_predicted_logS_NOT_MEASURED"
ENDPOINTS = ("AMES", "hERG", "DILI", "ClinTox")

def digest(data):
    return hashlib.sha256(data).hexdigest()

def main():
    inputs, checks = {}, []
    def check(name, condition):
        if not condition:
            raise ValueError("Evidence audit failed: " + name)
        checks.append(name)
    def data(relative, archive=None):
        path = ROOT / relative
        if path.is_file():
            content, location = path.read_bytes(), relative
        elif archive:
            zip_path = ROOT / "experiment/original_run_zips" / archive
            with zipfile.ZipFile(zip_path) as zipped:
                content = zipped.read(relative)
            location = str(zip_path.relative_to(ROOT)) + "::" + relative
            inputs[str(zip_path.relative_to(ROOT))] = {
                "sha256": digest(zip_path.read_bytes()), "source": "archived original ZIP"}
        else:
            raise FileNotFoundError("Missing required evidence: " + relative)
        inputs[relative] = {"sha256": digest(content), "read_from": location}
        return content
    def table(relative, archive=None):
        return list(csv.DictReader(io.StringIO(data(relative, archive).decode("utf-8-sig"))))
    def manifest(relative):
        return json.loads(data(relative))
    def number(row, column):
        value = float(row[column])
        if not math.isfinite(value):
            raise ValueError("Missing/nonfinite " + column)
        return value
    def canonical(smiles, isomeric=True):
        mol = Chem.MolFromSmiles(smiles)
        if mol is None:
            raise ValueError("Invalid recorded SMILES")
        return Chem.MolToSmiles(mol, isomericSmiles=isomeric)
    def local(name):
        return BASE + "/" + name

    meta = manifest(local("mol2mol_generation_manifest.json"))
    pred_meta = manifest(local("generated_prediction_manifest.json"))
    admet_meta = manifest(local("generated_ADMET_manifest.json"))
    compare_meta = manifest(local("report_figures/comparison_manifest.json"))
    candidates = table(local("lead_seeded_analogue_candidates.csv"))
    raw = table(local("raw_mol2mol_lead_analogues.csv"))
    predictions = table(local("generated_GNN_MLP_predictions.csv"))
    admet = table(local("generated_GNN_MLP_ADMET_predictions.csv"))
    old_deltas = table(local("report_figures/mol2mol_20_vs_own_seed_predicted_deltas.csv"))
    parent_path = "experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv"
    original_20 = table(parent_path)
    docking_root = "experiment/results/mol2mol_gnina_22"
    docking_table_path = docking_root + "/final_original/candidate_results.csv"
    docking_by_id, docking_counts = {}, None
    if (ROOT / docking_table_path).is_file():
        docking_audit = manifest(docking_root + "/validation/audit.json")
        docking_manifest = manifest(docking_root + "/final_original/run_manifest.json")
        check("actual Mol2Mol GNINA source audit passed",
              docking_audit.get("status") == "PASS_MOL2MOL_GNINA_RESULTS"
              and docking_manifest["mode"] == "actual_GNINA")
        docking_rows = table(docking_table_path)
        docking_by_id = {r["compound_id"]: r for r in docking_rows}
        check("actual docking inputs retain two seeds and all twenty analogues",
              len(docking_rows) == len(docking_by_id) == 22
              and set(docking_by_id) == set(SEED_IDS) | {r["generated_id"] for r in candidates}
              and all(docking_by_id[r["generated_id"]]["canonical_smiles"] == r["canonical_smiles"]
                      and docking_by_id[r["generated_id"]]["seed_chembl_id"] == r["seed_chembl_id"]
                      and docking_by_id[r["generated_id"]]["role"] == "MOL2MOL_ANALOGUE"
                      for r in candidates))
        docking_counts = {
            "analogue_success": sum(docking_by_id[r["generated_id"]]["status"] == "DOCK_SUCCESS" for r in candidates),
            "analogue_preparation_failed": sum(docking_by_id[r["generated_id"]]["status"] == "PREPARATION_FAILED" for r in candidates),
            "seed_control_success": sum(docking_by_id[cid]["status"] == "DOCK_SUCCESS" for cid in SEED_IDS),
            "actual_total_pose_rows": docking_manifest["counts"]["actual_pose_rows"],
        }
    seed_lines = data(local("seed_final_two_screening_leads.smi")).decode().splitlines()
    data(local("actual_mol2mol_sampling.toml"))
    check("successful generation and inference manifests",
          meta["status"] == "ACTUAL_REINVENT4_MOL2MOL_TWO_SELECTED_LEADS_GENERATION_ONLY"
          and pred_meta["status"] == "REAL_REINVENT4_LEAD_MOL2MOL_GNN_MLP_EXPLORATORY_INFERENCE"
          and admet_meta["status"] == "REAL_REINVENT4_LEAD_MOL2MOL_GNN_MLP_ADMET_INFERENCE")
    expected_hashes = {
        local("lead_seeded_analogue_candidates.csv"): meta["candidate_csv_sha256"],
        local("raw_mol2mol_lead_analogues.csv"): meta["model_output_sha256"],
        local("seed_final_two_screening_leads.smi"): meta["seed_smiles_sha256"],
        parent_path: meta["original_20_screening_table_sha256"],
        local("generated_GNN_MLP_predictions.csv"): admet_meta["source_SHA256"],
        local("generated_GNN_MLP_ADMET_predictions.csv"): admet_meta["output_SHA256"]}
    check("generation, prediction, ADMET source/output hash chain",
          all(inputs[p]["sha256"] == h for p, h in expected_hashes.items())
          and pred_meta["source_sample_sha256"] == meta["candidate_csv_sha256"])
    check("existing comparison input hashes",
          all(p in inputs and inputs[p]["sha256"] == h for p, h in compare_meta["input_sha256"].items()))
    for relative, archive, expected in (
        ("experiment/results/gnn_strict_v600e/model_checkpoint.pt",
         "DeeplearningFinal_Strict_GNN_Result.zip", pred_meta["gnn_checkpoint_sha256"]),
        ("experiment/results/solubility_mlp/mlp_checkpoint.pt",
         "DeeplearningFinal_ESOL_MLP_Result.zip", pred_meta["mlp_checkpoint_sha256"])):
        check("archived model checkpoint: " + relative, digest(data(relative, archive)) == expected)
    check("80 raw and 20 aligned generated records",
          len(raw) == meta["raw_model_rows"] == 80
          and all(len(t) == 20 for t in (candidates, predictions, admet, old_deltas))
          and meta["filtered_analogues"] == pred_meta["molecules"] == admet_meta["molecules"] == 20)
    identifiers = [(r["generated_id"], r["canonical_smiles"], r["seed_chembl_id"]) for r in candidates]
    check("unique IDs and identical ID/SMILES/seed order through all outputs",
          len({x[0] for x in identifiers}) == len({x[1] for x in identifiers}) == 20
          and all([(r["generated_id"], r["canonical_smiles"], r["seed_chembl_id"]) for r in t] == identifiers
                  for t in (predictions, admet, old_deltas)))
    parents = {r["molecule_chembl_id"]: r for r in original_20 if r["molecule_chembl_id"] in SEED_IDS}
    check("two actual selected and docked input leads",
          len(original_20) == 20 and set(parents) == set(SEED_IDS)
          and all(r["gnina_dock_status"] == "DOCK_SUCCESS" for r in parents.values()))
    observed_seed_map = {line.split()[1]: canonical(line.split()[0]) for line in seed_lines}
    check("seed file and original screening structures agree",
          observed_seed_map == {k: canonical(v["canonical_smiles"]) for k, v in parents.items()})
    raw_pairs = {(canonical(r["SMILES"]), canonical(r["Input_SMILES"])) for r in raw}
    check("each selected analogue and its parent are present together in raw model output",
          all((canonical(r["canonical_smiles"]), canonical(r["seed_smiles"])) in raw_pairs
              for r in candidates))
    check("same saved GNN/MLP values in all downstream tables",
          all(abs(number(p, col) - number(a, col)) <= 1e-12
              and abs(number(p, col) - number(d, col)) <= 1e-12
              for p, a, d in zip(predictions, admet, old_deltas) for col in (ACTIVITY, SOLUBILITY)))
    admet_columns = [c for c in admet[0] if c.startswith("ADMET_AI__")]
    check("104 finite ADMET outputs per molecule and no missing entries",
          len(admet_columns) == admet_meta["admet_columns"] == 104 and admet_meta["missing_total"] == 0
          and all(math.isfinite(number(row, col)) for row in admet for col in admet_columns))

    strict = table("experiment/results/strict_v600e_rf/strict_v600e_scaffold_split_and_predictions.csv",
                   "DeeplearningFinal_RF_Colab_Result.zip")
    independent = table("experiment/screening/independent_chembl/candidate_library.csv")
    prior = table("experiment/results/reinvent4_cpu/generated_qc_candidates.csv")
    transfer = table("experiment/results/reinvent4_tl_cpu/generated_qc_candidates.csv")
    reference_smiles = ([r["smiles"] for r in strict] + [r["canonical_smiles"] for r in independent]
                        + [r["canonical_smiles"] for r in prior + transfer]
                        + [r["canonical_smiles"] for r in parents.values()])
    reference_isomeric = {canonical(s) for s in reference_smiles}
    reference_connectivity = {canonical(s, False) for s in reference_smiles}
    candidate_isomeric = {canonical(r["canonical_smiles"]) for r in candidates}
    check("project-local novelty against development, library, earlier generated and parent structures",
          len(strict) == 469 and len(independent) == 1200 and len(prior) == 74 and len(transfer) == 58
          and not (candidate_isomeric & reference_isomeric))
    groups = defaultdict(list)
    for r in candidates:
        groups[canonical(r["canonical_smiles"], False)].append(r["generated_id"])
    connectivity_keys = {s: "CONN_%03d" % (i + 1) for i, s in enumerate(sorted(groups))}
    fps = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=2048)
    seed_fps = {k: fps.GetFingerprint(Chem.MolFromSmiles(v["canonical_smiles"])) for k, v in parents.items()}
    rows = []
    for candidate, predicted, actual_admet, old_delta in zip(candidates, predictions, admet, old_deltas):
        cid, smi = candidate["seed_chembl_id"], candidate["canonical_smiles"]
        parent = parents[cid]
        mol = Chem.MolFromSmiles(smi)
        iso, connectivity = canonical(smi), canonical(smi, False)
        scaffold = Chem.MolToSmiles(MurckoScaffold.GetScaffoldForMol(mol), isomericSmiles=True)
        similarity = DataStructs.TanimotoSimilarity(fps.GetFingerprint(mol), seed_fps[cid])
        if (iso != smi or scaffold != candidate["Murcko_scaffold"]
                or abs(similarity - number(candidate, "Morgan_Tanimoto_to_own_seed")) > 0.000001
                or canonical(candidate["seed_smiles"]) != canonical(parent["canonical_smiles"])):
            raise ValueError("Structural provenance mismatch for " + candidate["generated_id"])
        activity, solubility = number(predicted, ACTIVITY), number(predicted, SOLUBILITY)
        delta_activity = activity - number(parent, "GNN_predicted_pIC50")
        delta_solubility = solubility - number(parent, "ESOL_MLP_predicted_logS")
        if (abs(delta_activity - number(old_delta, "delta_predicted_GNN_pIC50")) > 1e-9
                or abs(delta_solubility - number(old_delta, "delta_predicted_logS")) > 1e-9):
            raise ValueError("Saved comparison delta mismatch")
        row = {
            "generated_id": candidate["generated_id"], "seed_chembl_id": cid,
            "canonical_isomeric_smiles": iso, "connectivity_smiles": connectivity,
            "connectivity_group": connectivity_keys[connectivity],
            "same_connectivity_record_count": len(groups[connectivity]),
            "Murcko_scaffold": scaffold, "Morgan_Tanimoto_to_own_seed": similarity,
            "max_Tanimoto_to_BRAF_development_469": number(predicted, "max_Tanimoto_to_training_469"),
            "legacy_source_BRAF_GNN_prediction": actual_admet["BRAF_GNN_prediction"],
            "legacy_source_ADMET_status": actual_admet["ADMET_status"],
            "legacy_source_admet_status": actual_admet["admet_status"],
            "current_GNN_status": "STORED_INFERENCE_VERIFIED",
            "current_MLP_status": "STORED_INFERENCE_VERIFIED",
            "current_ADMET_status": "STORED_INFERENCE_VERIFIED",
            "current_GNINA_status": docking_by_id[candidate["generated_id"]]["status"] if docking_by_id else "NOT_DOCKED",
            "experimental_BRAF_activity_status": "NOT_MEASURED",
            ACTIVITY: activity, "seed_GNN_predicted_pIC50": number(parent, "GNN_predicted_pIC50"),
            "delta_predicted_GNN_pIC50": delta_activity,
            SOLUBILITY: solubility, "seed_ESOL_MLP_predicted_logS": number(parent, "ESOL_MLP_predicted_logS"),
            "delta_predicted_logS": delta_solubility,
            "both_predictions_higher_than_own_seed": delta_activity > 0 and delta_solubility > 0}
        if docking_by_id:
            docking = docking_by_id[candidate["generated_id"]]
            row["legacy_source_GNINA_status"] = actual_admet["GNINA_status"]
            row["legacy_source_protein_docking_status"] = actual_admet["protein_docking_status"]
            for source, dest in (
                ("rank1_affinity_kcal_mol", "current_GNINA_rank1_affinity_kcal_mol"),
                ("rank1_cnn_pose_score", "current_GNINA_rank1_CNNscore"),
                ("rank1_cnn_affinity", "current_GNINA_rank1_CNNaffinity"),
            ):
                row[dest] = number(docking, source) if docking["status"] == "DOCK_SUCCESS" else None
            row["current_GNINA_error"] = docking["error"]
        for endpoint in ENDPOINTS:
            col = "ADMET_AI__" + endpoint
            score, parent_score = number(actual_admet, col), number(parent, col)
            row[col + "_predicted_positive_score"] = score
            row["seed_" + col + "_predicted_positive_score"] = parent_score
            row["delta_" + col + "_predicted_positive_score"] = score - parent_score
        rows.append(row)
    check("RDKit canonicalization, scaffold, seed association, similarity and stored deltas reproduced", True)
    check("scaffold quota and generation metadata",
          max(Counter(r["Murcko_scaffold"] for r in rows).values()) <= 2
          and len({r["Murcko_scaffold"] for r in rows}) == meta["distinct_scaffolds"] == 14
          and dict(Counter(r["seed_chembl_id"] for r in rows)) == meta["by_seed"])
    check("original generation-stage docking status preserved as a historical snapshot",
          all(r["GNINA_status"] == r["protein_docking_status"] == "NOT_DOCKED" for r in admet))
    higher_activity = [r for r in rows if r["delta_predicted_GNN_pIC50"] > 0]
    higher_solubility = [r for r in rows if r["delta_predicted_logS"] > 0]
    both = [r for r in rows if r["both_predictions_higher_than_own_seed"]]
    check("reported relative prediction counts", len(higher_activity) == 9 and len(higher_solubility) == 6 and len(both) == 4)
    all_generated = prior + transfer + candidates
    all_isomeric = {canonical(r["canonical_smiles"]) for r in all_generated}
    all_connectivity = {canonical(r["canonical_smiles"], False) for r in all_generated}
    check("all three generated sets contain 152 nonduplicated isomeric records",
          len(all_generated) == len(all_isomeric) == 152)
    fingerprint = {str(Path(__file__).relative_to(ROOT)): digest(Path(__file__).read_bytes())}
    for relative in ("src/reinvent4_mol2mol_lead_cpu.py", "src/score_reinvent4_lead_mol2mol.py",
                     "src/admet_reinvent4_lead_mol2mol.py", "src/compare_mol2mol_leads_and_analogues.py"):
        fingerprint[relative] = digest((ROOT / relative).read_bytes())
    git_head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    counts = {
        "raw_output_records": len(raw), "analogue_records": len(rows),
        "analogue_unique_isomeric_smiles": len(candidate_isomeric),
        "analogue_unique_connectivity": len(groups),
        "analogue_unique_Murcko_scaffolds": len({r["Murcko_scaffold"] for r in rows}),
        "analogue_connectivity_overlaps_previous_project_structures": len(set(groups) & reference_connectivity),
        "all_generation_records_74_plus_58_plus_20": len(all_generated),
        "all_generation_unique_isomeric_smiles": len(all_isomeric),
        "all_generation_unique_connectivity": len(all_connectivity),
        "higher_predicted_GNN_records": len(higher_activity),
        "higher_predicted_logS_records": len(higher_solubility),
        "both_higher_prediction_records": len(both),
        "both_higher_unique_connectivity": len({r["connectivity_smiles"] for r in both})}
    admet_summary = {
        endpoint: {
            "lower_predicted_positive_score_than_own_seed_records": sum(r["delta_ADMET_AI__" + endpoint + "_predicted_positive_score"] < 0 for r in rows),
            "higher_predicted_positive_score_than_own_seed_records": sum(r["delta_ADMET_AI__" + endpoint + "_predicted_positive_score"] > 0 for r in rows),
            "delta_min": min(r["delta_ADMET_AI__" + endpoint + "_predicted_positive_score"] for r in rows),
            "delta_max": max(r["delta_ADMET_AI__" + endpoint + "_predicted_positive_score"] for r in rows)}
        for endpoint in ENDPOINTS}
    docking_status_note = (
        f"2026-12-07의 별도 실제 GNINA 결과를 검산하여 유사체 {docking_counts['analogue_success']}/20개 성공, "
        f"유사체 준비 실패 {docking_counts['analogue_preparation_failed']}개, 같은 실행의 출발 구조 "
        f"{docking_counts['seed_control_success']}/2개 성공, 실제 총 {docking_counts['actual_total_pose_rows']} poses를 확인했다. "
        "현재 도킹 상태·점수는 별도 원본 SDF와 연결하며, 원본 생성 CSV의 NOT_DOCKED는 과거 상태로 보존한다. "
        "전체 통합 비교는 experiment/results/mol2mol_gnina_22/analysis/를 함께 읽는다."
        if docking_counts else "새로운 유사체의 GNINA 도킹은 미실시다."
    )
    notes = f"""# Mol2Mol 구조 확장: 현재 상태와 보고서 해석

이 문서는 기존 원본 CSV·manifest·가중치의 해시, 화합물 ID/SMILES, 원래 seed와의 연결을 검산해 만든 **별도 파생 자료**다. 모델을 새로 실행하거나 원본 결과를 수정한 것이 아니다.

## 실제 완료된 연결

CHEMBL7312·CHEMBL266979 → 공식 REINVENT4 Mol2Mol 조건부 생성 → 80개 출력 → 입체표기 포함 고유 SMILES 20개 → 기존 GNN·MLP·ADMET-AI 저장 추론 결과 검증 → 각 자기 seed와 수치 비교.

생성물 20개 모두 GNN·MLP·ADMET-AI 추론 결과가 있고, ADMET는 104개 속성 열/결측 0이다. 원본 최종 합본에 남아 있는 NOT_INFERRED/NOT_COMPUTED는 생성 단계에서 복사된 **옛 상태 열**이다. 원본은 보존했으며 scorecard.csv의 legacy_source_*와 current_* 열을 구분한다. {docking_status_note} BRAF 억제 활성·독성은 실험으로 측정하지 않았다.

## 구조 수를 세는 기준

- 입체표기를 구별하는 canonical isomeric SMILES: **{counts['analogue_unique_isomeric_smiles']}개**.
- 입체표기를 제거한 연결성 기준: **{counts['analogue_unique_connectivity']}개**.
- Murcko scaffold: **{counts['analogue_unique_Murcko_scaffolds']}개**.
- 같은 연결성의 두 쌍: M2M_CHEMBL7312_0003/0012(입체표기 차이), M2M_CHEMBL7312_0015/0016(입체 미지정/지정 차이).
- prior 74개 + BRAF train-only TL 58개 + Mol2Mol 20행 전체: **isomeric SMILES {len(all_isomeric)}개 / 연결성 {len(all_connectivity)}개**.
- 현재 20행과 앞선 개발·스크리닝·생성·seed 집합의 exact isomeric SMILES 중복은 0개다. 입체표기 제거 연결성 중복은 **{counts['analogue_connectivity_overlaps_previous_project_structures']}개**다. 전 세계 문헌·특허 전체에 대한 신규성 검증은 아니다.

## 원래 자기 seed와 예측 비교

GNN 예측 pIC50가 더 높은 행은 **9개**, MLP 예측 logS가 더 높은 행은 **6개**, 두 예측값이 모두 높은 행은 **4개**다. 마지막 4행은 연결성 기준 **{counts['both_higher_unique_connectivity']}개**이고 0015/0016은 같은 예측값이므로 서로 독립적인 네 골격의 개선으로 쓰지 않는다.

두 값이 모두 높은 행의 Δ예측 pIC50는 {min(r['delta_predicted_GNN_pIC50'] for r in both):.6f}~{max(r['delta_predicted_GNN_pIC50'] for r in both):.6f}다. 기존 GNN held-out test MAE 약 0.8405는 전체 시험 집합 오차 크기를 참고하는 값이다. **MAE를 개별 분자의 신뢰구간이나 두 예측차의 통계적 유의성 임계값으로 사용하지 않는다.** 차이에 대한 별도 불확실성 검정을 하지 않았으므로 실제 약효 향상을 단정할 수 없다. 개발 데이터와 낮은 구조 유사도, ESOL에서 다른 화학공간으로의 전이도 해석을 제한한다.

## ADMET 원시 점수 비교

각 행에 자기 seed와 생성물의 AMES·hERG·DILI·ClinTox **예측 양성 점수** 및 생성물−seed 차이를 따로 적었다. 음의 차이는 해당 모델의 양성 점수가 내려갔다는 뜻이며, 실제 독성 감소나 안전성 입증이 아니다. 네 endpoint는 각각의 학습·정의가 다르므로 점수를 더해 안전성 종합점수로 만들지 않는다.

| endpoint | seed보다 낮은 예측 양성 점수 행 | 높은 행 | Δ점수 최솟값 | 최댓값 |
|---|---:|---:|---:|---:|
"""
    for endpoint, detail in admet_summary.items():
        notes += (f"| {endpoint} | {detail['lower_predicted_positive_score_than_own_seed_records']} | "
                  f"{detail['higher_predicted_positive_score_than_own_seed_records']} | "
                  f"{detail['delta_min']:.6f} | {detail['delta_max']:.6f} |\n")
    notes += """
## 보고서에 쓰는 의미

선정한 두 구조를 실제 입력으로 사용해 구조를 확장하고, 생성물과 출발 구조의 여러 예측값을 비교했다는 점이 이 추가 실험의 근거다. 실험 목적은 구조 탐색과 비교의 재현이며, 모델 예측이 소폭 높아진 것을 약효 개선 성공으로 바꾸어 쓰지 않는다. 강화학습과 생물학적 실험은 수행하지 않았다. 새 유사체 도킹은 위의 실제 검산 상태와 별도 원본 결과를 따른다.

재생 명령: python scripts/build_mol2mol_current_evidence.py (RDKit 필요). audit.json에는 실제 런타임 버전, 코드·원본 데이터·출력 SHA256, 입체표기와 연결성 정의, 단계별 완료 범위 및 검산 항목을 저장한다. 엄격 개발 데이터와 모델 가중치가 아직 복원되지 않았으면 원본 ZIP의 해당 member bytes를 읽어 검증하며 원본을 덮어쓰지 않는다.
"""
    audit = {
        "status": "VERIFIED_STORED_MOL2MOL_CURRENT_EVIDENCE_NOT_NEW_MODEL_EXECUTION",
        "audited_utc": datetime.now(timezone.utc).isoformat(),
        "repository_base_commit": git_head,
        "runtime": {"python": platform.python_version(), "rdkit": rdBase.rdkitVersion, "platform": platform.platform()},
        "source_inference_versions": {"torch": pred_meta["torch_version"], "rdkit": pred_meta["rdkit_version"], "admet_ai": admet_meta["admet_ai_version"]},
        "code_sha256": fingerprint, "inputs": inputs, "checks_passed": checks, "counts": counts,
        "same_connectivity_groups": [ids for ids in groups.values() if len(ids) > 1],
        "current_status": {"GNN": "STORED_INFERENCE_VERIFIED", "MLP": "STORED_INFERENCE_VERIFIED", "ADMET": "STORED_INFERENCE_VERIFIED", "new_analogue_GNINA": "VERIFIED_STORED_DOCKING_WITH_DOCUMENTED_PREPARATION_FAILURE" if docking_counts else "NOT_DOCKED", "biological_validation": "NOT_MEASURED"},
        "actual_GNINA_counts": docking_counts,
        "ADMET_endpoint_comparisons": admet_summary,
        "both_higher_prediction_rows": [
            {k: r[k] for k in ("generated_id", "seed_chembl_id", "connectivity_group", "delta_predicted_GNN_pIC50", "delta_predicted_logS")} for r in both],
        "count_definitions": {
            "isomeric": "RDKit canonical SMILES with isomericSmiles=True",
            "connectivity": "RDKit canonical SMILES with isomericSmiles=False; no tautomer/protonation normalization",
            "scaffold": "RDKit Bemis-Murcko scaffold with isomeric canonical SMILES"},
        "numeric_comparison_tolerances": {
            "saved_prediction_absolute_tolerance": 1e-12,
            "saved_delta_absolute_tolerance": 1e-9,
            "rounded_Tanimoto_absolute_tolerance": 1e-6},
        "limitations": [
            "Stored results verified; no new generation, retraining, inference, docking or biological experiment.",
            "Exact canonical isomeric SMILES uniqueness differs from connectivity uniqueness and global novelty.",
            "Four rows with both higher predictions represent three connectivity groups; predictions do not establish improved potency.",
            "Legacy NOT_COMPUTED columns are source-stage snapshots, not the verified current inference state.",
            "ADMET positive-score deltas are endpoint-specific model comparisons, not demonstrated toxicity or safety changes.",
            "GNN test MAE is not an individual confidence interval or a significance threshold for prediction deltas. No paired uncertainty test was performed."]}
    OUT.mkdir(parents=True, exist_ok=True)
    scorecard = OUT / "scorecard.csv"
    with scorecard.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    report_notes = OUT / "REPORT_NOTES.md"
    report_notes.write_text(notes, encoding="utf-8")
    audit["output_sha256"] = {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in (scorecard, report_notes)}
    (OUT / "audit.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": audit["status"], "counts": counts, "output_directory": str(OUT.relative_to(ROOT))}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()

