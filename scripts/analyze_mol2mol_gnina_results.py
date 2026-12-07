#!/usr/bin/env python3
"""Join stored Mol2Mol predictions with actual Colab docking; never run a model.

The primary comparison uses rank 1 against the matching seed from the same run.
All 20 analogue records, including preparation failures, remain in the output.
No numerical direction flag is a statistical test or proof of measured activity.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import zipfile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
from rdkit import Chem, rdBase

ARCHIVE = "experiment/original_run_zips/mol2mol_gnina_22/Mol2Mol_GNINA_22_Result.zip"
EVIDENCE = "experiment/results/reinvent4_lead_mol2mol/current_evidence/scorecard.csv"
PREDICTIONS = "experiment/results/reinvent4_lead_mol2mol/generated_GNN_MLP_ADMET_predictions.csv"
PARENTS = "experiment/screening/independent_chembl/gnina_pilot/pilot_20_complete_multimodel_after_retry.csv"
OUTPUT = "experiment/results/mol2mol_gnina_22/analysis"
TOX = ("AMES", "hERG", "DILI", "ClinTox")
GREEN, RED, GRAY = "#087f8c", "#c44e52", "#7d8590"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def csv_rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8-sig"))))


def number(value):
    if value in (None, ""):
        return None
    value = float(value)
    if not math.isfinite(value):
        raise ValueError("Non-finite source number")
    return value


def require_close(left, right, context):
    if not math.isclose(float(left), float(right), rel_tol=0, abs_tol=1e-9):
        raise ValueError("Source value mismatch: " + context)


def canonical(smiles, isomeric=True):
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError("Invalid SMILES in stored source")
    return Chem.MolToSmiles(mol, canonical=True, isomericSmiles=isomeric)


def write_csv(path, rows, fields=None):
    if fields is None:
        fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def directions(rows):
    success = [r for r in rows if r["current_GNINA_status"] == "DOCK_SUCCESS"]
    def selected(field):
        r = [x for x in success if x[field]]
        return {"record_count": len(r), "connectivity_count": len({x["connectivity_smiles"] for x in r}),
                "ids": [x["generated_id"] for x in r]}
    return {
        "evaluated_records": len(success),
        "evaluated_connectivities": len({r["connectivity_smiles"] for r in success}),
        "rank1_affinity_more_negative": selected("rank1_affinity_more_negative_than_current_seed"),
        "rank1_CNNpose_higher": selected("rank1_CNNpose_higher_than_current_seed"),
        "rank1_CNNaffinity_higher": selected("rank1_CNNaffinity_higher_than_current_seed"),
        "both_rank1_affinity_and_CNNpose_directionally_better": selected("both_rank1_docking_directions_better"),
    }


def make_figures(rows, selected, figures):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10,
                         "axes.spines.top": False, "axes.spines.right": False,
                         "figure.facecolor": "white", "savefig.facecolor": "white"})
    labels = [r["generated_id"].replace("M2M_CHEMBL", "") for r in rows]
    y = np.arange(len(rows))
    fig, axes = plt.subplots(1, 2, figsize=(12.3, 10.2), sharey=True)
    settings = [
        ("delta_rank1_affinity_kcal_mol_vs_current_seed", "Rank-1 affinity difference (kcal/mol)", True, (-2.1, 15.8)),
        ("delta_rank1_CNNpose_vs_current_seed", "Rank-1 CNN pose score difference", False, (-0.39, 0.11)),
    ]
    for ax, (field, title, lower, bounds) in zip(axes, settings):
        for index, row in enumerate(rows):
            value = row[field]
            if value is None:
                ax.text(bounds[0] + (bounds[1] - bounds[0]) * 0.05, index,
                        "Preparation failed", va="center", color=GRAY, fontsize=9)
                continue
            favorable = value < 0 if lower else value > 0
            ax.barh(index, value, color=GREEN if favorable else RED, height=0.68)
            offset = (bounds[1] - bounds[0]) * 0.014
            text_x = offset if lower and value < 0 else value + (offset if value >= 0 else -offset)
            text_align = "left" if value >= 0 or lower else "right"
            ax.text(text_x, index, f"{value:+.3f}", va="center", ha=text_align, fontsize=8.5)
        ax.axvline(0, color="#3b4252", linewidth=0.8)
        ax.set_xlim(*bounds)
        ax.set_xlabel("Analogue minus its own seed, from the same GNINA run")
        ax.set_title(title + ("\nMore negative is the preferred score direction" if lower else "\nHigher is the preferred score direction"), fontsize=11)
        ax.grid(axis="x", alpha=0.15)
        ax.set_axisbelow(True)
    axes[0].set_yticks(y, labels)
    axes[0].invert_yaxis()
    axes[0].set_ylabel("Analogue ID (prefix M2M_CHEMBL omitted)")
    fig.suptitle("Mol2Mol evaluation: 20 analogue records, 19 docked + 1 preparation failure", fontsize=14, y=0.98)
    fig.legend(handles=[Patch(color=GREEN, label="Preferred numerical direction"), Patch(color=RED, label="Opposite numerical direction")],
               loc="lower center", ncol=2, bbox_to_anchor=(0.5, 0.025), frameon=False)
    fig.text(0.5, 0.013, "Rank-1 values are retained, including the +6.64231 affinity of analogue 7312_0008. Directions do not prove activity improvement.",
             ha="center", fontsize=8.5)
    fig.subplots_adjust(left=0.15, right=0.97, bottom=0.11, top=0.88, wspace=0.14)
    fig.savefig(figures / "mol2mol_rank1_docking_deltas.png", dpi=180)
    plt.close(fig)

    fig, axes = plt.subplots(2, 3, figsize=(13.0, 6.8))
    labels = [r["generated_id"].replace("M2M_CHEMBL", "") for r in selected]
    metrics = [
        ("delta_rank1_affinity_kcal_mol_vs_current_seed", "GNINA affinity (kcal/mol)", True),
        ("delta_rank1_CNNpose_vs_current_seed", "GNINA CNN pose score", False),
        ("delta_predicted_GNN_pIC50", "GNN predicted pIC50", False),
        ("delta_predicted_logS", "MLP predicted logS", False),
        ("delta_ADMET_AI__hERG_predicted_positive_score", "ADMET hERG positive score", True),
        ("delta_ADMET_AI__DILI_predicted_positive_score", "ADMET DILI positive score", True),
    ]
    for ax, (field, title, lower) in zip(axes.flat, metrics):
        values = [float(r[field]) for r in selected]
        colors = [GREEN if (v < 0 if lower else v > 0) else RED for v in values]
        ax.barh(range(len(values)), values, color=colors, height=0.55)
        span = max(max(values) - min(values), max(abs(v) for v in values), 0.01)
        low, high = min(0, min(values)) - span * 0.28, max(0, max(values)) + span * 0.38
        ax.set_xlim(low, high)
        for j, value in enumerate(values):
            text_x = value + span * 0.035 if value >= 0 else span * 0.035
            ax.text(text_x, j, f"{value:+.3f}", va="center", ha="left", fontsize=9)
        ax.axvline(0, color="#3b4252", linewidth=0.8)
        ax.set_yticks(range(len(values)), labels, fontsize=9)
        ax.invert_yaxis()
        ax.set_title(title + ("\nLower preferred" if lower else "\nHigher preferred"), fontsize=11)
        ax.grid(axis="x", alpha=0.15)
        ax.set_axisbelow(True)
    fig.suptitle("Three analogues with both rank-1 docking directions improved: model trade-offs", fontsize=14, y=0.98)
    fig.text(0.5, 0.024, "All bars: analogue minus its own seed. Separate model scales; no weighted total or statistical significance claim. None improves every displayed metric.",
             ha="center", fontsize=8.7)
    fig.subplots_adjust(left=0.10, right=0.98, bottom=0.11, top=0.85, wspace=0.55, hspace=0.62)
    fig.savefig(figures / "mol2mol_three_docking_improved_tradeoffs.png", dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.repo_root.resolve()
    source_paths = [ARCHIVE, EVIDENCE, PREDICTIONS, PARENTS]
    source_hashes = {p: {"sha256": sha((root / p).read_bytes()), "size_bytes": (root / p).stat().st_size} for p in source_paths}
    evidence = csv_rows((root / EVIDENCE).read_bytes())
    raw_predictions = csv_rows((root / PREDICTIONS).read_bytes())
    historical_parents = {r["molecule_chembl_id"]: r for r in csv_rows((root / PARENTS).read_bytes())}
    with zipfile.ZipFile(root / ARCHIVE) as archive:
        if archive.testzip() is not None:
            raise ValueError("Source result ZIP failed CRC")
        inventory = json.loads(archive.read("archive_manifest.json"))
        members = ["candidate_results.csv", "all_pose_scores.csv", "comparison_to_current_seeds.csv", "run_manifest.json"]
        payloads = {p: archive.read(p) for p in members}
        for p, data in payloads.items():
            record = inventory["files"][p]
            if sha(data) != record["sha256"] or len(data) != record["size_bytes"]:
                raise ValueError("Source ZIP inventory mismatch: " + p)
        docked = csv_rows(payloads["candidate_results.csv"])
        poses = csv_rows(payloads["all_pose_scores.csv"])
        stored_comparison = {r["compound_id"]: r for r in csv_rows(payloads["comparison_to_current_seeds.csv"])}
        run = json.loads(payloads["run_manifest.json"])
    by_id = {r["compound_id"]: r for r in docked}
    e_by_id = {r["generated_id"]: r for r in evidence}
    p_by_id = {r["generated_id"]: r for r in raw_predictions}
    analogues = [r for r in docked if r["role"] == "MOL2MOL_ANALOGUE"]
    seeds = {r["compound_id"]: r for r in docked if r["role"] == "SEED_CONTROL"}
    if len(by_id) != len(docked) or len(e_by_id) != len(evidence) or len(p_by_id) != len(raw_predictions):
        raise ValueError("Duplicate source IDs")
    if {r["compound_id"] for r in analogues} != set(e_by_id) or set(p_by_id) != set(e_by_id):
        raise ValueError("Prediction and docking analogue ID sets differ")
    if run["counts"]["total"] != len(docked) or run["counts"]["actual_pose_rows"] != len(poses):
        raise ValueError("Run counts disagree with CSVs")
    if any(r["status"] != "DOCK_SUCCESS" for r in seeds.values()):
        raise ValueError("Same-run seed comparison requires successful seed controls")
    admet_columns = [k for k in raw_predictions[0] if k.startswith("ADMET_AI__")]
    joined = []
    for actual in analogues:
        cid, sid = actual["compound_id"], actual["seed_chembl_id"]
        pred, ev, seed = p_by_id[cid], e_by_id[cid], seeds[sid]
        if not (sid == ev["seed_chembl_id"] == pred["seed_chembl_id"]):
            raise ValueError("Seed identity mismatch: " + cid)
        if len({canonical(actual["canonical_smiles"]), canonical(ev["canonical_isomeric_smiles"]), canonical(pred["canonical_smiles"])}) != 1:
            raise ValueError("Isomeric structure mismatch: " + cid)
        for field in ("GNN_predicted_pIC50_NOT_MEASURED", "ESOL_MLP_predicted_logS_NOT_MEASURED"):
            require_close(ev[field], pred[field], cid + ": " + field)
        for endpoint in TOX:
            require_close(ev[f"ADMET_AI__{endpoint}_predicted_positive_score"], pred[f"ADMET_AI__{endpoint}"], cid + ": " + endpoint)
        row = dict(ev)
        row["source_current_evidence_GNINA_status"] = ev["current_GNINA_status"]
        row["current_GNINA_status"] = actual["status"]
        row["actual_GNINA_error"] = actual["error"]
        row["comparison_scope"] = "SAME_RUN_OWN_SEED_RANK1_NUMERICAL_DIRECTIONS_ONLY"
        for field in ("MW_Da", "logP", "HBD", "HBA", "Ro5_violations"):
            row[field] = pred[field]
        for field in admet_columns:
            if number(pred[field]) is None:
                raise ValueError("Missing stored ADMET output: " + cid + ": " + field)
            row[field] = pred[field]
        for field in ("rank1_affinity_kcal_mol", "rank1_cnn_pose_score", "rank1_cnn_affinity", "rank1_CNN_VS", "best_affinity_kcal_mol", "best_affinity_pose_rank", "num_poses", "unassigned_stereocenter_count"):
            row["actual_GNINA_" + field] = number(actual[field])
        for field in ("rank1_affinity_kcal_mol", "rank1_cnn_pose_score", "rank1_cnn_affinity"):
            row["current_seed_" + field] = number(seed[field])
        success = actual["status"] == "DOCK_SUCCESS"
        row["delta_rank1_affinity_kcal_mol_vs_current_seed"] = number(actual["rank1_affinity_kcal_mol"]) - number(seed["rank1_affinity_kcal_mol"]) if success else None
        row["delta_rank1_CNNpose_vs_current_seed"] = number(actual["rank1_cnn_pose_score"]) - number(seed["rank1_cnn_pose_score"]) if success else None
        row["delta_rank1_CNNaffinity_vs_current_seed"] = number(actual["rank1_cnn_affinity"]) - number(seed["rank1_cnn_affinity"]) if success else None
        row["rank1_affinity_more_negative_than_current_seed"] = row["delta_rank1_affinity_kcal_mol_vs_current_seed"] < 0 if success else None
        row["rank1_CNNpose_higher_than_current_seed"] = row["delta_rank1_CNNpose_vs_current_seed"] > 0 if success else None
        row["rank1_CNNaffinity_higher_than_current_seed"] = row["delta_rank1_CNNaffinity_vs_current_seed"] > 0 if success else None
        row["both_rank1_docking_directions_better"] = row["rank1_affinity_more_negative_than_current_seed"] and row["rank1_CNNpose_higher_than_current_seed"] if success else None
        row["rank1_affinity_positive_review_flag"] = number(actual["rank1_affinity_kcal_mol"]) > 0 if success else None
        row["best_affinity_is_not_rank1"] = number(actual["best_affinity_pose_rank"]) != 1 if success else None
        row["all_four_toxicity_positive_scores_lower_than_seed"] = all(float(row[f"delta_ADMET_AI__{x}_predicted_positive_score"]) < 0 for x in TOX)
        if success:
            comparison = stored_comparison[cid]
            require_close(row["delta_rank1_affinity_kcal_mol_vs_current_seed"], comparison["delta_rank1_affinity"], cid + ": affinity delta")
            require_close(row["delta_rank1_CNNpose_vs_current_seed"], comparison["delta_rank1_CNNscore"], cid + ": CNN pose delta")
        joined.append(row)

    control_rows = []
    for cid, seed in seeds.items():
        old = historical_parents[cid]
        if canonical(seed["canonical_smiles"]) != canonical(old["canonical_smiles"]):
            raise ValueError("Historical seed structure mismatch")
        rec = {"seed_chembl_id": cid, "canonical_smiles": seed["canonical_smiles"], "current_run_status": seed["status"], "current_run_num_poses": int(seed["num_poses"])}
        for field, old_field in [("rank1_affinity_kcal_mol", "gnina_rank1_affinity_kcal_mol"), ("rank1_cnn_pose_score", "gnina_rank1_cnn_pose_score"), ("rank1_cnn_affinity", "gnina_rank1_cnn_affinity")]:
            rec["current_run_" + field] = number(seed[field])
            rec["historical_REFERENCE_ONLY_" + field] = number(old[old_field])
            rec["current_minus_historical_" + field] = number(seed[field]) - number(old[old_field])
        control_rows.append(rec)

    out = root / OUTPUT
    figures = out / "figures"
    figures.mkdir(parents=True, exist_ok=True)
    selected = [r for r in joined if r["both_rank1_docking_directions_better"]]
    pre_both = [r for r in joined if float(r["delta_predicted_GNN_pIC50"]) > 0 and float(r["delta_predicted_logS"]) > 0]
    trade_fields = ["generated_id", "seed_chembl_id", "connectivity_smiles", "actual_GNINA_rank1_affinity_kcal_mol", "current_seed_rank1_affinity_kcal_mol", "delta_rank1_affinity_kcal_mol_vs_current_seed", "actual_GNINA_rank1_cnn_pose_score", "current_seed_rank1_cnn_pose_score", "delta_rank1_CNNpose_vs_current_seed", "actual_GNINA_rank1_cnn_affinity", "delta_rank1_CNNaffinity_vs_current_seed", "GNN_predicted_pIC50_NOT_MEASURED", "delta_predicted_GNN_pIC50", "ESOL_MLP_predicted_logS_NOT_MEASURED", "delta_predicted_logS"]
    trade_fields += [prefix + f"ADMET_AI__{endpoint}_predicted_positive_score" for endpoint in TOX for prefix in ("", "seed_", "delta_")]
    trade_fields += ["ADMET_AI__QED", "ADMET_AI__PAINS_alert", "ADMET_AI__BRENK_alert", "all_four_toxicity_positive_scores_lower_than_seed"]
    trade_rows = [{k: r[k] for k in trade_fields} for r in selected]
    write_csv(out / "integrated_20_analogue_scorecard.csv", joined)
    write_csv(out / "seed_control_comparison.csv", control_rows)
    write_csv(out / "three_docking_improved_tradeoffs.csv", trade_rows, trade_fields)
    make_figures(joined, selected, figures)

    summary = {
        "status": "ACTUAL_MOL2MOL_GNINA_AND_STORED_MODEL_PREDICTIONS_JOINED",
        "source_files": source_hashes,
        "code_sha256": sha(Path(__file__).read_bytes()),
        "rdkit_version": rdBase.rdkitVersion,
        "original_GNN_MLP_ADMET_predictions_recomputed": False,
        "GNINA_reexecuted_for_this_analysis": False,
        "counts": {
            "input_records": len(docked), "analogue_records": len(joined), "seed_controls": len(seeds),
            "analogue_isomeric_smiles": len({canonical(r["canonical_isomeric_smiles"]) for r in joined}),
            "analogue_connectivities": len({r["connectivity_smiles"] for r in joined}),
            "analogue_docking_success": sum(r["current_GNINA_status"] == "DOCK_SUCCESS" for r in joined),
            "seed_docking_success": len(seeds),
            "preparation_failed": sum(r["current_GNINA_status"] == "PREPARATION_FAILED" for r in joined),
            "docking_failed": sum(r["current_GNINA_status"] == "DOCK_FAILED" for r in joined),
            "total_actual_poses": len(poses),
            "analogue_actual_poses": sum(r["role"] == "MOL2MOL_ANALOGUE" for r in poses),
            "seed_actual_poses": sum(r["role"] == "SEED_CONTROL" for r in poses),
            "stored_ADMET_output_columns": len(admet_columns),
        },
        "same_run_rank1_comparison": directions(joined),
        "by_seed": {sid: directions([r for r in joined if r["seed_chembl_id"] == sid]) for sid in seeds},
        "prior_GNN_and_logS_both_higher": {"record_count": len(pre_both), "connectivity_count": len({r["connectivity_smiles"] for r in pre_both}), "ids": [r["generated_id"] for r in pre_both], "also_both_rank1_docking_directions_better_count": sum(bool(r["both_rank1_docking_directions_better"]) for r in pre_both)},
        "three_docking_direction_examples": trade_rows,
        "rank1_positive_affinity_records": [{k: r[k] for k in ["generated_id", "actual_GNINA_rank1_affinity_kcal_mol", "actual_GNINA_rank1_cnn_pose_score", "actual_GNINA_best_affinity_kcal_mol", "actual_GNINA_best_affinity_pose_rank"]} for r in joined if r["rank1_affinity_positive_review_flag"]],
        "rank1_vs_min_affinity_different_analogue_count": sum(bool(r["best_affinity_is_not_rank1"]) for r in joined),
        "failed_ids_retained": [r["generated_id"] for r in joined if r["current_GNINA_status"] != "DOCK_SUCCESS"],
        "interpretation": [
            "All deltas compare an analogue with its own seed docked in the same run; historical scores are reference only.",
            "Affinity more negative, CNN pose score higher and CNN affinity higher are separately reported numerical directions. No raw-score sum is used.",
            "Three analogues improve both chosen rank-1 docking directions but all three have lower GNN predicted pIC50 than their own seed.",
            "The former four records with higher GNN pIC50 and MLP logS do not improve both rank-1 docking directions.",
            "M2M_CHEMBL7312_0008 has positive rank-1 empirical affinity and is flagged for review, not replaced by its lower-affinity second pose.",
            "One preparation failed; it remains in the denominator and has no docking score. Readable output is computational completion, not a favorable molecular result.",
            "Single run/conformer, incompletely assigned stereochemistry and no comprehensive protonation/tautomer enumeration limit interpretation. No uncertainty or significance test was performed.",
            "Stored GNN, MLP and ADMET outputs are reused predictions, not new measurements. ADMET output columns are not 104 independently trained models.",
            "No newly generated molecule replaces the original two computational priorities as an experimentally validated superior candidate.",
        ],
    }
    readme = f'''# Mol2Mol 유사체 실제 GNINA 결과와 기존 예측 통합

## 실제 완료 범위

입력 {len(docked)}개는 새 유사체 {len(joined)}개와 출발 구조 대조 {len(seeds)}개다. 실제 도킹은 유사체 {summary['counts']['analogue_docking_success']}개와 대조 {len(seeds)}개가 성공했고, 총 {len(poses)}개 pose(유사체 {summary['counts']['analogue_actual_poses']}, 대조 {summary['counts']['seed_actual_poses']})를 원본 CSV/SDF에서 확인한다. `M2M_CHEMBL7312_0011`은 3D 준비 실패로 남긴다. 생성된20행을 성공한19행으로 바꿔 분모를 축소하지 않는다. 생성20행은 입체표기 기준20개/연결성18개이며, 성공19행은 연결성17개다.

## 같은 실행의 자기 출발 구조 대비 비교

주 분석은 파일의 rank1 값을 사용한다. 성공 유사체19개 중 rank1 affinity가 더 음수인 것은8행(7연결성), CNN pose score가 높은 것은3행이고, 두 방향을 함께 만족한 것은3행(3연결성)이다. 별도 CNN affinity가 높은 것은13행이다. 값의 방향을 세는 탐색적 비교이며 유의성·실측 활성·안전성 개선을 증명하지 않는다.

| 구조 | Δrank1 affinity, kcal/mol | ΔCNN pose | ΔGNN 예측 pIC50 | ΔMLP 예측 logS | 해석에 필요한 상충 결과 |
|---|---:|---:|---:|---:|---|
| M2M_CHEMBL7312_0001 | -0.44050 | +0.026057 | -0.889963 | +0.223543 | hERG positive score는 낮지만 DILI·AMES·ClinTox score는 높다. |
| M2M_CHEMBL266979_0002 | -0.09568 | +0.059673 | -0.042108 | -0.101209 | 네 독성 endpoint의 positive score가 모두 낮지만 활성·용해도 예측은 소폭 낮다. |
| M2M_CHEMBL7312_0010 | -1.53378 | +0.038316 | -1.003316 | -1.505414 | hERG score0.717175는 부모0.249326보다 높고 네 독성 score 모두 높다. |

도킹의 두 방향을 만족한3개는 전체 모델에서 우수한3개라는 뜻이 아니다. 기존 GNN·MLP 예측이 함께 높았던4행(0004,0006,0015,0016; 연결성3개)은 이번 rank1 도킹 두 방향을 함께 만족하지 않았다. 부모를 새 유사체로 자동 교체하거나 임상 약물 후보가 개선되었다고 결론짓지 않는다. 기존 seed의 이번 rank1 값은 과거 기록과 수치상 일치하지만, 주 비교는 새 실행값으로 계산한다.

## 반드시 보존할 예외

`M2M_CHEMBL7312_0008`은 rank1 affinity가 **+6.64231**이고 CNN pose0.487387이다. 같은 분자의 최소 affinity는 **pose2의 -7.57984**다. 최소 affinity 값을 rank1에 대신 넣으면 결과가 달라지므로 두 열을 분리한다. 양수 rank1은 원본의 실제 값이며 검토 표시를 남긴다. 도킹 프로세스 성공과 유리한 결합 예측을 구별한다.

0011의 준비 실패는 기록한 설정에서 원래 입체구조를 임베딩하지 못했다는 뜻이다. 입체표기를 바꾸지 않았고 화학적 존재 불가능성을 확정하지 않는다. 성공 분자도 미지정 입체중심이 남아 있으며 단일 준비 컨포머/단일 실행에 기반한다. 모든 양성자화·호변이성질체·입체이성질체를 열거하지 않았다.

## 표와 그림

- `integrated_20_analogue_scorecard.csv`: 20행, 원본 분자 ID/SMILES, GNN·MLP·104개 ADMET 출력, 같은 실행의 GNINA와 seed 차이. 실패 점수는 공란으로 남기고 원본에서 이어진 legacy status와 현재 상태를 구별한다.
- `seed_control_comparison.csv`: 새 실행의 부모2개 값과 과거 참고값을 별도 열로 보존한다.
- `three_docking_improved_tradeoffs.csv`: 두 rank1 도킹 방향을 만족한3개에 대한 다른 모델·독성 예측의 상충 결과다. 전체 지표 통합순위가 아니다.
- `figures/mol2mol_rank1_docking_deltas.png`: 20입력 행을 유지한 affinity·CNN pose의 두 독립 축 비교. 0011실패와0008양수 rank1을 숨기지 않는다.
- `figures/mol2mol_three_docking_improved_tradeoffs.png`: 3예시의 도킹·GNN·용해도·hERG·DILI 변화를 각자 척도로 표현한다. 가중합은 없다.
- `summary.json`: 원본 파일 해시, 실제 분모·pose 수, 비교 집합과 ID, 출력 해시.

## 재생

원본 복원·검산과 최신 current evidence 생성을 마친 뒤 다음을 실행한다.

```bash
python scripts/analyze_mol2mol_gnina_results.py
```

이 코드는 저장된 결과를 결합·계산·시각화하며 GNINA 또는 다른 모델을 새로 실행하지 않는다. 최초 CSV의 원본 값과 실패를 수정하지 않는다. 원본 경로·해시는 `summary.json`의 `source_files`를 따른다.
'''
    (out / "README.md").write_text(readme, encoding="utf-8")
    (out / "data_dictionary.md").write_text('''# 통합 표의 열 해석

- `current_GNINA_status`: 이번 실제 실행의 DOCK_SUCCESS 또는 PREPARATION_FAILED. `source_current_evidence_GNINA_status`는 결합할 때의 기존 근거 표 상태다. `legacy_source_*`는 보존한 과거 문자열이며 현재 결과를 대신하지 않는다.
- `actual_GNINA_rank1_*`: 원본 GNINA의 첫 pose 점수. affinity의 단위는 kcal/mol이며 CNN pose와 CNN affinity는 별개 모델 출력이다. CNN_VS는 원본 속성으로 보존하지만 이 분석에서 종합 점수로 사용하지 않는다.
- `actual_GNINA_best_affinity_*`: 1–5 실제 pose 중 최소 affinity와 그 pose 순번. rank1을 대체하지 않는다.
- `current_seed_*`: 동일 새 실행의 자기 출발 구조 점수.
- `delta_rank1_*_vs_current_seed`: 유사체 minus 자기 seed. affinity 음수 방향, CNN pose/CNN affinity 양수 방향을 각각 세고 통계적 우수성으로 해석하지 않는다.
- `both_rank1_docking_directions_better`: rank1 affinity 감소와 CNN pose 상승이 동시에 관찰되었는지의 단순 방향 flag. 실패 행은 공란이다.
- `rank1_affinity_positive_review_flag`: 양수 rank1 affinity를 숨기지 않고 따로 검토하기 위한 표기. 파일 파싱 실패와 구별한다.
- `GNN_predicted_pIC50_NOT_MEASURED`, `ESOL_MLP_predicted_logS_NOT_MEASURED`: 기존 모델 예측. 이번 분석에서 재추론한 값이나 실측 결과가 아니다.
- `ADMET_AI__*`: 기존 ADMET-AI 출력104열. 포함된 DrugBank percentile을 독립 예측 모델 개수로 세지 않는다. `*_predicted_positive_score` 비교는 AMES·hERG·DILI·ClinTox 네 endpoint에 한정한다. 이 네 값의 감소는 해당 모델 양성 score의 감소이며 임상 안전성의 입증이 아니다.
- 연결성 수는 비입체 canonical SMILES의 고유 개수다. 지정/미지정 입체표기가 다른 입력 행을 서로 다른 연결성으로 부풀리지 않는다.
''', encoding="utf-8")
    summary["output_files"] = {str(p.relative_to(out)): {"sha256": sha(p.read_bytes()), "size_bytes": p.stat().st_size} for p in sorted(out.rglob("*")) if p.is_file() and p.name != "summary.json"}
    (out / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": summary["status"], "counts": summary["counts"], "comparison": summary["same_run_rank1_comparison"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
