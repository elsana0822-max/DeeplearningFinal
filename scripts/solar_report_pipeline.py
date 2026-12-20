#!/usr/bin/env python3
"""Solar Pro4 본문 작성과 원본 기반 표/그림 조립을 분리한다. 실험 원본을 변경하지 않는다."""
import argparse, csv, json, hashlib, re, shutil, sys, tempfile, tomllib, platform, codecs, subprocess, os
from importlib.metadata import version
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
from docx import Document
from docx.shared import Pt, Inches, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
BASE="experiment/screening/independent_chembl/"
SEL=BASE+"gnina_pilot/final_selection/"
RES="experiment/results/"
NEW="experiment/report_evidence_2026-12-18/"
MOL=RES+"mol2mol_gnina_22/analysis/"
R4=RES+"reinvent4_"
IDS=["CHEMBL7312","CHEMBL266979"]
SLOTS=[
 ("target","1. 질병 및 타겟 단백질 선정","질병·MAPK·치료 내성·표적 선정·7P3V B/5I4 선택 및 연구 질문"),
 ("models","2. 가상 스크리닝 모델 선정 및 평가","RF/GNN/MLP/ADMET/GNINA/REINVENT4 입력·출력·선정 이유·보완 관계·실제 자원·성능 및 한계"),
 ("data","3. 개발 데이터 및 독립 스크리닝","strict 개발 데이터와 독립 표본의 차이, 수집·필터·표본 한계, 12/4/4 도킹 대상 선정"),
 ("docking","4.1 도킹 검증과 후보 선정","기준 재도킹·13→16→20 재시도 이력·7개 탐색 기준·민감도·20개 비교"),
 ("leads","4.2 최종 후보 물질의 구조 및 비교","두 후보 각각의 고리·작용기·연결·입체화학, 물성/ADMET 대 도킹 균형, 외삽 및 접촉 해석"),
 ("generation","5.1 분자 구조 탐색 범위 확장 방법","prior·train-only TL·Mol2Mol의 목적·설정·필터·연결성 및 평가 범위"),
 ("analogues","5.2 유사체 후속 평가","실패·동일 실행 자기 seed 비교·세 유사체 구조 변화와 지표 상충·rank1 예외·교집합"),
 ("conclusion","6. 결론 및 과학적 한계","선정 이유와 구조 확장 결과, 예측/실측 구분, 외삽·표본·입체화학·도킹·재현성 범위")]
# 반드시 실제 원본 PNG를 넣는다. 하나의 그림에 여러 패널이 있는 경우 그대로 사용한다.
FIGURES=[
 ("models",NEW+"figures/rf_gcn_measured_vs_predicted.png","RF와 GCN의 동일 test45 실측값-예측값 비교"),
 ("models",NEW+"figures/esol_test_scatter_original.png","ESOL test36 실측값-예측값 비교"),
 ("models",NEW+"figures/esol_test_mae_baseline.png","ESOL MLP와 학습 평균 기준 모델의 MAE"),
 ("data","experiment/figures/chembl_strict_filter_funnel.png","BRAF 개발 데이터 필터링(독립 스크리닝이 아님)"),
 ("data","report/figures/independent_screening_flow.png","독립 ChEMBL 스크리닝 흐름(초기 집계는 매니페스트 근거)"),
 ("docking",NEW+"figures/reference_redocking_3d_pocket.png","공결정 5I4와 실제 rank1 재도킹 포즈; 원래 좌표계"),
 ("docking",SEL+"gnina_two_score_comparison.png","20개 화합물의 실제 GNINA 두 점수 비교"),
 ("leads",SEL+"priority_2D_structures.png","최종 ChEMBL 후보 두 개의 실제 2D 구조"),
 ("leads",NEW+"figures/CHEMBL7312_3d_pocket.png","CHEMBL7312의 실제 rank1 포즈 및 공결정 5I4"),
 ("leads",NEW+"figures/CHEMBL266979_3d_pocket.png","CHEMBL266979의 실제 rank1 포즈 및 공결정 5I4"),
 ("generation","report/figures_split/reinvent4_eight_diverse_generated_2D_wide_4x2.png","사전학습 RNN 생성 구조 예시"),
 ("analogues",NEW+"figures/M2M_CHEMBL7312_0001_seed_comparison.png","CHEMBL7312와 유사체 0001의 구조 비교"),
 ("analogues",NEW+"figures/M2M_CHEMBL266979_0002_seed_comparison.png","CHEMBL266979와 유사체 0002의 구조 비교"),
 ("analogues",NEW+"figures/M2M_CHEMBL7312_0010_seed_comparison.png","CHEMBL7312와 유사체 0010의 구조 비교"),
 ("analogues",MOL+"figures/mol2mol_rank1_docking_deltas.png","자기 seed 대비 rank1 변화량: affinity 음수, CNN pose 양수가 개선 방향"),
 ("analogues",MOL+"figures/mol2mol_three_docking_improved_tradeoffs.png","도킹 두 지표 개선 유사체의 활성·용해도·독성 예측 상충")]
SOURCES=[
 "skill/screening-report/references/target_profile.md",
 "skill/screening-report/references/mandatory_sections.md",
 "docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md",
 "docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md",
 "docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md",
 "docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md",
 SEL+"structure_evidence/REPORT_INTERPRETATION.md",SEL+"structure_evidence/structure_details.json",
 MOL+"REPORT_INTERPRETATION.md",RES+"solubility_mlp/REPORT_INTERPRETATION.md",
 NEW+"README.md",NEW+"independent_structure_audit.json",NEW+"audit.json",
 NEW+"VERIFIED_REFERENCES.md",NEW+"three_analogue_comparisons.csv",
 "report/REPORT_REVISION_REVIEW_2026-12-13.md","report/REPORT_REVISION_REVIEW_2026-12-18.md",
 "skill/screening-report/SKILL.md","skill/screening-report/references/required_detail.md",
 "skill/screening-report/references/final_review.md"]
# 절별 필수 해석 근거. 과거 리뷰/상태 기록을 본문처럼 복사하지 않는다.
SLOT_SOURCES={
 "target":[SOURCES[0],NEW+"VERIFIED_REFERENCES.md"],
 "models":[SOURCES[2],RES+"REPORT_INTERPRETATION.md",RES+"solubility_mlp/REPORT_INTERPRETATION.md",NEW+"audit.json","experiment/source_codex37/REPORT_INTERPRETATION.md"],
 "data":[SOURCES[3],"docs/START_HERE_2026-12-02.md","docs/CODEX_STAGE1_REVIEW.md","experiment/screening/README.md",BASE+"library_manifest.json","experiment/source_codex37/audit_summary.json","experiment/source_codex37/filter_counts.csv","experiment/source_codex37/REPORT_INTERPRETATION.md","experiment/screening/independent_chembl/gnina_pilot/pilot_manifest.json"],
 "docking":[RES+"gnina_candidates_20/validated_retry_2026-12-05.json",SEL+"shortlist_manifest.json",SEL+"cutoff_sensitivity.csv"],
 "leads":[SEL+"structure_evidence/REPORT_INTERPRETATION.md",SEL+"structure_evidence/structure_details.json",NEW+"independent_structure_audit.json",SEL+"balanced_followup_shortlist.csv"],
 "generation":[SOURCES[4],R4+"lead_mol2mol/REPORT_INTERPRETATION.md",R4+"lead_mol2mol/current_evidence/audit.json",R4+"cpu/prior_provenance.json",R4+"lead_mol2mol/mol2mol_runtime.log",R4+"cpu/sampling.log",R4+"cpu/generation_qc_manifest.json",R4+"tl_cpu/generation_qc_manifest.json",R4+"lead_mol2mol/mol2mol_generation_manifest.json",R4+"lead_mol2mol/actual_mol2mol_sampling.toml",R4+"tl_cpu/actual_tl_config.toml",R4+"tl_cpu/REPORT_INTERPRETATION.md"],
 "analogues":[SOURCES[5],MOL+"REPORT_INTERPRETATION.md",MOL+"summary.json",NEW+"three_analogue_comparisons.csv",MOL+"integrated_20_analogue_scorecard.csv",RES+"mol2mol_gnina_22/final_original/candidate_results.csv",RES+"mol2mol_gnina_22/final_original/preparation/M2M_CHEMBL7312_0011.attempt001.json"],
 "conclusion":[NEW+"README.md",SOURCES[1],SOURCES[2],RES+"fresh_model_training_replay/REPORT_INTERPRETATION.md",RES+"fresh_model_training_replay/fresh_training_replay_manifest.json",NEW+"audit.json",SEL+"structure_evidence/REPORT_INTERPRETATION.md"]}
def require(x,msg):
    if not x: raise ValueError(msg)
def path(p): return ROOT/p
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return path(p).read_text(encoding="utf-8-sig")
def j(p): return json.loads(read(p))
def rows(p): return list(csv.DictReader(read(p).splitlines()))
def number(v,n=4): return f"{float(v):.{n}f}"
def make_fact_contract(lib,pilot,admet,c,cmp,s,aa,tl,mol,seeds,contacts):
    """Source-derived fact cards, not report prose. No prior report is read."""
    cards=[]
    def add(id,slot,source,values,meaning,anchors=()):
        cards.append({"id":id,"slot":slot,"source":source,"values":values,"meaning":meaning,
                      "anchors":[[label,pattern] for label,pattern in anchors]})
    def num(n):
        return r"(?<![\d.])"+re.escape(str(n))+r"(?!\d|\.\d)"
    def near(a,b,n=65):
        return rf"(?:(?:{a})[^!?\n]{{0,{n}}}(?:{b})|(?:{b})[^!?\n]{{0,{n}}}(?:{a}))"
    m=lib["source_metadata"]
    add("DATA_API","data",BASE+"library_manifest.json",
        {"molecule_API_total":m["total_molecules_reported"],"sampled":lib["counts"]["api_molecule_records"],"historical_BRAF_activity_rows":m["known_braf_source_activity_rows"]},
        "전체 API 분자 레코드 수와 BRAF 활성 측정 행은 다른 모집단. 고정 offset 표본은 전체 대표 표본이 아님.",
        [("API 분자 모집단",near(num(m["total_molecules_reported"]),r"분자|molecule")),("활성 행",near(num(m["known_braf_source_activity_rows"]),r"활성|activity"))])
    add("DATA_PRELIMINARY_AND_STRICT","data","experiment/source_codex37/REPORT_INTERPRETATION.md",
        {"relaxed_rows":3528,"relaxed_structures":2755,"retrospective_structures":3365,"retrospective_scaffolds":2616,"binding_assay":"B","confidence":9},
        "완화 V600E 예비 자료 3528행/2755구조, 기존 BRAF 측정 구조의 후향적 RDKit 시범군 3365구조/2616골격은 strict 개발469 및 독립1200과 다른 집합. strict 필터는 인간 binding assay(B), confidence 9, single protein, 정확한 등호 농도, 유효 단일 구조·중복 제외·structured V600E 근거 등으로 비교 불가능한 기록을 줄인다.",
        [("완화 예비 행",num(3528)),("완화 예비 구조",num(2755)),("기존 시범 구조",num(3365)),("기존 시범 골격",num(2616)),
         ("binding assay",r"binding\s*assay|결합\s*(?:assay|분석|시험)"),
         ("confidence 9",r"(?:confidence|신뢰도|신뢰\s*점수)\s*(?:score|점수)?\s*(?:=|:|가|는|은)?\s*9(?!\d)"),
         ("단일 단백질",r"single[- ]protein|단일\s*단백질"),
         ("정확한 등호",r"등호|equality|정확한\s*관계|\(=\)")])
    strata=pilot["strata"]
    gnn,esol,control=[strata[k] for k in ("TOP_PREDICTED_GNN_ACTIVITY_EXPLORATORY","TOP_PREDICTED_ESOL_LOGS_EXPLORATORY","RANDOM_SCAFFOLD_DIVERSE_CONTROL")]
    add("DATA_PILOT","data",[BASE+"gnina_pilot/pilot_manifest.json","src/select_gnina_pilot.py"],
        {"eligible":pilot["eligible_n"],"eligible_scaffolds":pilot["eligible_scaffolds"],"GNN":gnn,"additional_MLP":esol,"random_control":control,"distinct_pilot_scaffolds":pilot["pilot_scaffolds"],"seed":pilot["seed"],"max_similarity":pilot["similarity_threshold"],"similarity_reference":"candidate vs strict469 (max Morgan molecular similarity)","distinct_scaffold_per_pilot":1},
        "독립 라이브러리 1,200개는 Ro5 위반 수 우선, ID 문자열 순 정렬 및 골격당 최대 2개. 별도 도킹 적격 기준은 개발 strict469의 관찰 골격 제외, 후보 분자와 strict469 분자 간 최대 Morgan 유사도 상한 0.6, Ro5 위반 ≤1과 비어 있지 않은 골격. 이후 GNN 12 + 기존 선택과 다른 골격의 logS 상위 4 + 무작위 골격 다양성 대조 4; 최종 20개 서로 다른 골격. 12의 부분집합이 아님. 도킹·ADMET 점수로 선정하지 않았음.",
        [("적격 분모",num(pilot["eligible_n"])),("적격 골격",near(num(pilot["eligible_scaffolds"]),r"골격|scaffold")),("최종 서로 다른 골격",rf"(?:서로\s*다른|고유|비중복|상이한)[^!?\n]{{0,10}}{num(pilot['pilot_scaffolds'])}\s*(?:개|종)?[^!?\n]{{0,16}}(?:골격|scaffold)|(?:골격|scaffold)[^!?\n]{{0,35}}(?:서로\s*다른|고유|비중복|상이한)[^!?\n]{{0,10}}{num(pilot['pilot_scaffolds'])}|{num(pilot['pilot_scaffolds'])}\s*(?:개|종)[^!?\n]{{0,18}}(?:서로\s*다른|고유|비중복|상이한)[^!?\n]{{0,18}}(?:골격|scaffold)"),("개발 골격 제외",r"(?:개발|학습|strict\s*469|기존\s*BRAF)[^!?\n]{0,60}(?:골격|scaffold)[^!?\n]{0,40}(?:제외|비중복|겹치지|미관찰|관찰되지|새로운)|(?:골격|scaffold)[^!?\n]{0,45}(?:개발|학습|strict\s*469)[^!?\n]{0,40}(?:제외|비중복|겹치지|미관찰|관찰되지)"),("선정 유사도 상한",near(num(pilot["similarity_threshold"]),r"유사도|Tanimoto|Morgan")),("무작위 난수",near(num(pilot["seed"]),r"seed|시드|난수")),("GNN층",near(r"GNN|pIC50",num(gnn))),("별도 용해도층",near(r"MLP|logS|용해도",num(esol))),("무작위 층",near(r"무작위|random",num(control))),("비중복 골격",r"(?:서로\s*다른|중복\s*(?:없|제외)|별도|추가|미선택|겹치지|선택되지)[^。.!?\n]{0,80}(?:골격|scaffold|4\s*개)|(?:골격|scaffold)[^。.!?\n]{0,60}(?:중복\s*(?:없|제외)|서로\s*다른|20\s*종|20\s*개|겹치지)")])
    add("MODEL_ADMET","models",BASE+"predictions/admet_ai/admet_candidate_manifest.json",
        {"version":admet["admet_ai_version"],"columns":admet["admet_property_columns"],"percentiles":sum(k.endswith("_drugbank_approved_percentile") for k in admet["admet_property_names"])},
        "104 출력 열 중 52는 DrugBank 승인약 백분위. 양성 점수는 실측 독성이나 확정 안전성이 아님.",
        [("실행 버전",re.escape(admet["admet_ai_version"]))])
    add("MODEL_RESOURCE","models","docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md",{},
        "ADMET-AI 실제 추론은 GitHub Actions CPU 원격 실행; GCN 호스팅 CPU와 GNINA Colab GPU를 구별. Delaney ESOL 데이터셋과 본 프로젝트의 별도 MLP 학습을 구분.")
    add("DOCK_RANK","docking",RES+"gnina_candidates_20/validated_retry_2026-12-05.json",{},
        "rank1은 CNN pose 순위 1위의 포즈에서 계산된 affinity. 전체 pose의 최소 affinity와 항상 같지 않음. 20 분자와 100 포즈를 구별.")
    add("GEN_TL","generation",R4+"tl_cpu/generation_qc_manifest.json",
        {k:tl["transfer_learning_details"][k] for k in ("train_molecule_count","validation_molecule_count","holdout_test_count_excluded","epoch_count","batch_size","pIC50_train_min")},
        "held-out test는 가중치 학습과 validation에서 제외; 별도 TL 최종 평가 근거 없음. RNN 가중치 학습은 실제 실시.")
    add("GEN_MOL_SEED","generation",R4+"lead_mol2mol/mol2mol_generation_manifest.json",{"seed":mol["seed"]},
        "Mol2Mol 실제 난수 seed; 출발 분자(seed ligand)와 다른 개념.",
        [("난수 seed",near(r"난수|random.seed|seed|시드",num(mol["seed"])))])
    add("ANA_FLOW","analogues",MOL+"summary.json",
        {k:c[k] for k in ("input_records","analogue_records","seed_controls","analogue_docking_success","seed_docking_success","preparation_failed","total_actual_poses")},
        "입력 전체 22(유사체20+대조2), 성공21(유사체19+대조2), 실패1, 실제 포즈105.",
        [("입력 전체",near(r"입력|대상|시도",num(c["input_records"]))),("성공 전체",near(r"성공|완료|도킹",num(c["analogue_docking_success"]+c["seed_docking_success"]))),("포즈 총수",near(r"포즈|poses?",num(c["total_actual_poses"])))])
    keys=("rank1_affinity_more_negative","rank1_CNNpose_higher","both_rank1_affinity_and_CNNpose_directionally_better")
    vals={k:cmp[k]["record_count"] for k in keys}
    add("ANA_COMPARE","analogues",MOL+"summary.json",
        {**vals,"prediction_both":s["prior_GNN_and_logS_both_higher"]["record_count"],"intersection":s["prior_GNN_and_logS_both_higher"]["also_both_rank1_docking_directions_better_count"]},
        "성공 19행 내 affinity 8, CNN pose 3, 동시 3. 전체 생성20의 pIC50/logS 동시 개선4와 도킹 동시 개선3의 교집합 없음.",
        [("affinity 개선 건수",near(r"affinity|친화도",num(vals[keys[0]]))),("CNN pose 개선 건수",near(r"CNN\s*pose|포즈\s*점수",num(vals[keys[1]]))),("동시 개선 건수",near(r"동시|모두|둘\s*다|두\s*지표",num(vals[keys[2]])))])
    tox=["AMES","hERG","DILI","ClinTox"]
    a10=next(x for x in aa if x["generated_id"].endswith("_0010"))
    values={k:float(a10["delta_ADMET_AI__"+k+"_predicted_positive_score"]) for k in tox}
    require(all(v>0 for v in values.values()),"0010 toxicity direction changed: review fact contract")
    add("ANA_TOX0010","analogues",NEW+"three_analogue_comparisons.csv",values,
        "0010의 네 독성 양성 예측점수 모두 증가. hERG 하나만 설명해서는 전체 상충 관계가 드러나지 않음.",
        [("0010",r"0010"),("네 독성 범위",r"(?:네|4\s*개|4\s*가지|모든)\s*(?:가지\s*)?(?:독성|ADMET)|AMES[^。.!?\n]{0,100}hERG[^。.!?\n]{0,100}DILI[^。.!?\n]{0,100}ClinTox|(?=[^。.!?\n]*AMES)(?=[^。.!?\n]*hERG)(?=[^。.!?\n]*DILI)(?=[^。.!?\n]*ClinTox)")])
    add("LEAD_LOGS","leads",SEL+"balanced_followup_shortlist.csv",
        {id:float(seeds[id]["ESOL_MLP_predicted_logS"]) for id in IDS},
        "7312는 예측 logS가 더 높으며 균형 후보; 266979는 도킹·포즈 강점. 구조와 수치 관계를 과장하지 않음.",
        [("용해도 비교",r"logS|용해도")])
    add("LEAD_EXTRAPOLATION","leads",SEL+"balanced_followup_shortlist.csv",
        {id:{"pIC50":seeds[id]["GNN_predicted_pIC50"],"max_similarity":seeds[id]["max_Morgan_similarity_to_strict469"]} for id in IDS},
        "높은 예측 pIC50와 낮은 학습 구조 유사도를 연결하여 외삽 불확실성 해석. 실측 활성 증거 아님.",
        [("활성 예측",r"pIC50|활성\s*예측"),("학습 구조 유사도",r"유사도|Tanimoto|Morgan"),("외삽 한계",r"외삽|분포\s*밖|영역\s*밖|불확실|검증\s*필요")])
    add("LEAD_CONTACTS","leads",SEL+"gnina_top1_contact_geometry.csv",
        {id:{"contacts":contacts[id]["protein_residue_contacts_within_4A"],"shared_5I4":contacts[id]["shared_native_contact_residues"]} for id in IDS},
        "후보–단백질 4 Å 접촉 11/15와 5I4 접촉 집합의 공통 잔기 9/14. 기하학적 포즈 근거이지 결합력·수소결합 입증 아님.",
        [("접촉 근거",r"접촉|contact"),("공통 잔기",r"(?:공통|공유|겹치|교집합|shared)[^!?\n]{0,45}(?:접촉|잔기|residue)")])
    add("ANA_STRUCTURES","analogues",[NEW+"three_analogue_comparisons.csv",MOL+"REPORT_INTERPRETATION.md"],{x["generated_id"]:{"seed":x["seed_chembl_id"],"smiles":x["canonical_isomeric_smiles"]} for x in aa},
        "0001·0002·0010 각각의 원본 구조/seed, 작용기 및 지표 상충을 연결. 세 구조 그림 및 표13 대조. 추정한 결합기전·SAR 금지.")
    add("ANA_DIRECTION","analogues",NEW+"three_analogue_comparisons.csv",
        {x["generated_id"]:{k:float(x[k]) for k in ("delta_predicted_GNN_pIC50","delta_predicted_logS")} for x in aa},
        "세 도킹 동시 개선 유사체의 pIC50은 모두 감소; logS는 0001만 증가. 측정 개선으로 단정하지 않음.")
    return cards

def fact_contract_audit(prose,b):
    """Cards with anchors block on missing cues; anchorless cards remain semantic-review only."""
    results=[]
    for card in b.get("fact_contract",[]):
        paragraphs=prose.get(card["slot"],[])
        normalized=[re.sub(r"(?<=\d),(?=\d{3}(?!\d))","",p) for p in paragraphs]
        missing=[];locations={}
        for label,pat in card["anchors"]:
            hits=[i for i,p in enumerate(normalized,1) if re.search(pat,p,re.I)]
            locations[label]=hits
            if not hits:missing.append(label)
        results.append({k:card[k] for k in ("id","slot","source","values","meaning")}|
                       {"locations":locations,"missing":missing,"status":"MISSING_BODY_CUES" if missing else "REVIEW_MEANING"})
    return results

def make_bundle():
    files=set(SOURCES)
    def J(p): files.add(p); return j(p)
    def C(p): files.add(p); return rows(p)
    replay=J(RES+"fresh_model_training_replay/fresh_training_replay_manifest.json")
    require(replay["status"]=="SUCCESS_FRESH_CPU_RF_GNN_MLP_RETRAINING","실제 재학습 성공 기록 누락")
    replay_mae={k:{"original":replay["original_model_test_metrics"][k]["mae"],"retrained":replay["new_retraining_test_metrics"][k]["mae"]} for k in ("rf","gnn","esol_mlp")}
    rf=J(RES+"strict_v600e_rf/rf_baseline_metrics.json")
    g=J(RES+"gnn_strict_v600e/gnn_metrics.json")
    m=J(RES+"solubility_mlp/solubility_mlp_metrics.json")
    a=J("experiment/source_codex37/audit_summary.json")
    lib=J(BASE+"library_manifest.json")
    pilot=J(BASE+"gnina_pilot/pilot_manifest.json")
    files.add("src/select_gnina_pilot.py")
    files.add("colab/06_strict_gnn_vs_rf.ipynb")
    admet=J(BASE+"predictions/admet_ai/admet_candidate_manifest.json")
    dock=J(RES+"gnina_candidates_20/validated_retry_2026-12-05.json")
    short=J(SEL+"shortlist_manifest.json")
    seeds={x["molecule_chembl_id"]:x for x in C(SEL+"balanced_followup_shortlist.csv")}
    desc={x["molecule_chembl_id"]:x for x in C(SEL+"structure_evidence/structure_descriptors.csv")}
    contacts={x["molecule_chembl_id"]:x for x in C(SEL+"gnina_top1_contact_geometry.csv")}
    independent=J(NEW+"independent_structure_audit.json")
    require(set(seeds)==set(IDS)==set(desc)==set(short["balanced_followup_ids"]),"최종 후보 ID 불일치")
    for id in IDS:
        require(seeds[id]["canonical_smiles"]==desc[id]["source_smiles"]==independent[id]["smiles"],"SMILES 불일치 "+id)
        require(desc[id]["molecular_formula"]==independent[id]["formula"],"분자식 불일치 "+id)
    audit=J(NEW+"audit.json")
    require(audit["status"]=="PASS_DERIVED_EVIDENCE_NOT_NEW_EXPERIMENT" and all(audit["checks"].values()),"저장 독립 감사 실패")
    for name,v in audit["figures"].items():
        f=NEW+"figures/"+name;files.add(f)
        require(sha(path(f))==v["sha256"],"검증 그림 해시 불일치 "+f)
    # 원본 데이터/그림의 실제 존재 및 저장된 후보 CSV 해시를 확인한다.
    files.add(BASE+"candidate_library.csv")
    require(sha(path(BASE+"candidate_library.csv"))==lib["candidate_file_sha256"],"후보 라이브러리 해시 불일치")
    pilot_rows=C(BASE+"gnina_pilot/pilot_20_pre_docking_multimodel_scorecard.csv")
    counts=Counter(x["selection_reason"] for x in pilot_rows)
    require(sum(counts.values())==short["source_n"],"도킹 선정 분모 불일치")
    sensitivity=C(SEL+"cutoff_sensitivity.csv")
    prior=J(R4+"cpu/generation_qc_manifest.json")
    prior_removed=prior["removed_breakdown"]
    require(sum(prior_removed.values())==prior["raw_samples"]-prior["filtered_candidates"],"prior QC 제외 집계 불일치")
    tl=J(R4+"tl_cpu/generation_qc_manifest.json")
    tl_removed=tl["removed_breakdown"]
    require(sum(tl_removed.values())==tl["raw_samples"]-tl["filtered_candidates"],"TL QC 제외 집계 불일치")
    mol=J(R4+"lead_mol2mol/mol2mol_generation_manifest.json")
    pr=J(R4+"cpu/prior_provenance.json")
    tlconfig=R4+"tl_cpu/actual_tl_sampling_config.toml";files.add(tlconfig)
    requested=tomllib.loads(read(tlconfig))["parameters"]["num_smiles"]
    pm=J(R4+"cpu/generated_prediction_manifest.json")
    pa=J(R4+"cpu/generated_ADMET_manifest.json")
    tm=J(R4+"tl_cpu/generated_prediction_manifest.json")
    mp=J(R4+"lead_mol2mol/generated_prediction_manifest.json")
    ma=J(R4+"lead_mol2mol/generated_ADMET_manifest.json")
    s=J(MOL+"summary.json");c=s["counts"];cmp=s["same_run_rank1_comparison"]
    require(set(mol["original_seed_ids"])==set(IDS),"Mol2Mol 출발 구조 ID 불일치")
    analogue_rows=C(MOL+"integrated_20_analogue_scorecard.csv")
    analogue_ids={x["generated_id"] for x in analogue_rows}
    require(len(analogue_ids)==c["analogue_records"] and set(s["prior_GNN_and_logS_both_higher"]["ids"])<=analogue_ids,"Mol2Mol 생성 ID/분모 불일치")
    require(c["input_records"]==c["analogue_records"]+c["seed_controls"] and c["analogue_records"]==c["analogue_docking_success"]+c["preparation_failed"]+c["docking_failed"],"Mol2Mol 입력/성공/실패 분모 불일치")
    require({x["generated_id"] for x in analogue_rows if x["both_predictions_higher_than_own_seed"].lower()=="true"}==set(s["prior_GNN_and_logS_both_higher"]["ids"]),"GNN/logS 동시 개선 ID 원본 불일치")
    fail=J(RES+"mol2mol_gnina_22/final_original/preparation/M2M_CHEMBL7312_0011.attempt001.json")
    require(fail["compound_id"] in s["failed_ids_retained"] and len(fail["attempts"])==6 and all(x["embed_return_code"]==-1 for x in fail["attempts"]),"준비 실패 기록 불일치")
    actual_docks=C(RES+"mol2mol_gnina_22/final_original/candidate_results.csv")
    actual_analogue_docks=[x for x in actual_docks if x["role"]=="MOL2MOL_ANALOGUE" and x["status"]=="DOCK_SUCCESS"]
    controls={x["compound_id"]:x for x in actual_docks if x["role"]=="SEED_CONTROL" and x["status"]=="DOCK_SUCCESS"}
    require(set(controls)==set(IDS),"같은 실행의 seed 대조 누락")
    deltas=[{"id":x["compound_id"],"affinity":float(x["rank1_affinity_kcal_mol"])-float(controls[x["seed_chembl_id"]]["rank1_affinity_kcal_mol"]),"cnn_pose":float(x["rank1_cnn_pose_score"])-float(controls[x["seed_chembl_id"]]["rank1_cnn_pose_score"])} for x in actual_analogue_docks]
    rank1_extrema={"affinity":min(deltas,key=lambda x:x["affinity"]),"cnn_pose":max(deltas,key=lambda x:x["cnn_pose"]),"n":len(deltas)}
    stereo_counts={str(k):v for k,v in sorted(Counter(int(x["unassigned_stereocenter_count"]) for x in actual_analogue_docks).items())}
    require(len(actual_analogue_docks)==c["analogue_docking_success"] and sum(stereo_counts.values())==c["analogue_docking_success"],"성공 유사체 미지정 입체중심 분모 오류")
    analogue_seed_map={x["generated_id"]:x["seed_chembl_id"] for x in analogue_rows}
    current_counts=J(R4+"lead_mol2mol/current_evidence/audit.json")["counts"]
    require(prior["exclude_all_known_braf_and_current_1200_by_canonical_smiles"] and tl["exclude_all_known_braf_and_current_1200_by_canonical_smiles"],"prior/TL 기존 BRAF 중복 제외 범위 불일치")
    generation_qc={"similarity_excluded":mol["exclusion_counts"]["outside_lead_similarity_window"],"scaffold_excluded":mol["exclusion_counts"]["scaffold_quota"],"isomeric_total":current_counts["all_generation_unique_isomeric_smiles"],"connectivity_total":current_counts["all_generation_unique_connectivity"]}
    require(generation_qc["similarity_excluded"]+generation_qc["scaffold_excluded"]==mol["raw_model_rows"]-mol["filtered_analogues"],"Mol2Mol 제외 집계 불일치")
    pred_up=sum(float(x["delta_predicted_GNN_pIC50"])>0 for x in analogue_rows)
    logs_up=sum(float(x["delta_predicted_logS"])>0 for x in analogue_rows)
    require(pred_up==current_counts["higher_predicted_GNN_records"] and logs_up==current_counts["higher_predicted_logS_records"],"유사체 개별 예측 상승 행 검산 불일치")
    both_rows=[x for x in analogue_rows if x["both_predictions_higher_than_own_seed"].lower()=="true"]
    delta_ranges={k:[min(float(x[k]) for x in both_rows),max(float(x[k]) for x in both_rows)] for k in ["delta_predicted_GNN_pIC50","delta_predicted_logS"]}
    # 실제 원자·결합 기록에서 구간별 CH2 수를 확인한다. 새 화학 계산이 아니다.
    detail=J(SEL+"structure_evidence/structure_details.json")
    ester_lead=next(x for x in detail["structures"] if x["molecule_chembl_id"]==IDS[1])
    atoms={x["index"]:x for x in ester_lead["atoms"]}
    bonds={frozenset(x["atom_indices"]):x["type"] for x in ester_lead["bonds"]}
    chain=[16,17,18,19,20,21,22,23,25,26]
    require(all(bonds.get(frozenset((a1,a2)))==("DOUBLE" if (a1,a2)==(19,20) else "SINGLE") for a1,a2 in zip(chain,chain[1:])),"266979 에스터 측쇄 원자 경로 불일치")
    before=sum(atoms[i]["element"]=="C" and atoms[i]["hydrogen_count"]==2 for i in chain[1:3])
    after=sum(atoms[i]["element"]=="C" and atoms[i]["hydrogen_count"]==2 for i in chain[5:7])
    require(before==2 and after==2 and any(x["atom_indices"]==[19,20] and x["CIP_E_Z"]=="Z" for x in ester_lead["alkene_stereochemistry"]) and any(x["atom_indices"]==[8,9] and x["CIP_E_Z"]=="E" for x in ester_lead["alkene_stereochemistry"]),"266979 구간별 CH2/E-Z 불일치")
    # 숫자 단서는 누락 후보를 찾는 보조 장치일 뿐 의미·문장 형식의 합격 조건이 아니다.
    focused_review=[
        {"slot":"target","source":SOURCES[0],"facts":"BRAF V600E 양성 흑색종과 MAPK 신호(BRAF–MEK–ERK 전달)의 관계; 전체 BRAF 변이, V600 변이, V600E 변이는 집계 범위가 다르다. 질병 배경 NCI [11], 내성 [2]의 실제 주장을 인용하여 신규 구조 탐색의 필요성을 연결. 단백질 [12], 공결정 [1][13]. structure_chain_audit.csv: chain B의 272개 모델링 잔기 및 residue600 GLU, chain A의 258개 잔기 및 residue600 좌표 없음이 B 선택의 근거. 발생 빈도는 연구 범위 밖이며, 정량적 발생률 자료는 사용하지 않음.","anchors":["272","258"]},
        {"slot":"models","source":RES+"REPORT_INTERPRETATION.md","facts":f"RF·GCN BRAF train {rf['split_counts']['train']} / 별도 ESOL MLP train {m['metrics']['train']['n']}; RF의 평가값이 더 양호했고 GCN은 실제 활성 예측 순위화에 사용됨. Morgan fingerprint는 국소 원자·결합 환경을 부호화하며 직접 그래프 입력과 다름. pIC50는 활성, logS는 용해도 예측. 표본 크기와 scaffold 분리의 외삽 위험은 가능성으로 해석하며 성능 차이의 원인으로 검증된 것이 아님.","anchors":[str(rf["split_counts"]["train"]),str(m["metrics"]["train"]["n"])]},
        {"slot":"models","source":RES+"solubility_mlp/REPORT_INTERPRETATION.md","facts":f"RF·GCN·MLP·ADMET-AI는 예측, GNINA는 구조 기반 평가, REINVENT4는 분자 생성. ESOL 학습 세트 평균을 상수 예측값으로 사용한 기준 모델의 test MAE {number(m['metrics']['test']['train_mean_baseline_mae'])}; MLP test MAE {number(m['metrics']['test']['mae'])}. 테스트 평균 기준이 아니다.","anchors":[]},
        {"slot":"data","source":"experiment/source_codex37/REPORT_INTERPRETATION.md","facts":f"Strict {a['v600e_rows']}행은 {a['v600e_assays']}개 assay·{a['v600e_documents']}개 문헌에서 수집. 동일 assay·구조·변이 중앙값 {a['v600e_within_assay_groups']}그룹 → 구조별 assay 중앙값 범위로 3구조 제외 → 남은 assay 중앙값의 중앙값. binding assay(B)·confidence 9·정확한 농도/표적/변이 검증의 목적(비특이·중복·불확정 기록 배제)과 unknown origin 343행의 잔여 이질성. 입력은 assay 변이 주석을 검토한 실측 활성 및 분자 구조 데이터이며 유전체 데이터 학습이 아님.","anchors":[str(a["v600e_assays"]),str(a["v600e_documents"]),str(a["v600e_within_assay_groups"]),"343"]},
        {"slot":"data","source":"experiment/source_codex37/REPORT_INTERPRETATION.md","facts":"초기 완화 필터 3,528행/2,755구조는 예비 자료; 기존 BRAF 측정 화합물 시범 3,365구조/2,616골격과 독립 후보 1,200개의 목적은 다름. 독립 후보는 저장 BRAF 제외 스냅샷과 비중복이며 전 세계 미측정 여부는 미확인.","anchors":["3528","2755","3365"]},
        {"slot":"data","source":SOURCES[3],"facts":"3,000건은 API 요청·구조 처리·후속 GNN/MLP/ADMET/도킹 계산 규모를 제한하기 위한 최초 탐색 범위. 실제 수집 원격 CPU, 사용자 16GB는 자원 선택 배경이지 표본의 물리적 상한이 아님. 인용 대응: [9] Murcko, [10] Ro5, [14] BRAF parent ChEMBL ID, [16] 실제 수집 규모·실험 집계.","anchors":[]},
        {"slot":"docking","source":RES+"gnina_candidates_20/validated_retry_2026-12-05.json","facts":f"도킹 성공 이력 {dock['candidate_docking']['original']['success']} → {dock['candidate_docking']['retry_pilot']['total_success']} → {dock['candidate_docking']['final']['success']}; 임계값 엄격/기본/완화 비교에서 CHEMBL266979는 모두 유지되고 CHEMBL7312는 엄격 조건 탈락. 두 후보의 임계값 민감도가 같다고 일반화할 수 없다. 전체 100 poses와 화합물당 rank-1 하나(20 poses)는 별개.","anchors":[str(dock['candidate_docking']['retry_pilot']['total_success'])]},
        {"slot":"leads","source":SEL+"structure_evidence/REPORT_INTERPRETATION.md","facts":f"266979 말단 메틸 에스터 측쇄: 고리–Z 이중결합 사이 CH2 {before}개, Z 이중결합–에스터 카보닐 사이 CH2 {after}개, 고리–카보닐 전체 CH2 {before+after}개. 메틸 에스터가 있는 측쇄와 E 이중결합·삼차 알코올이 있는 다른 측쇄를 명확히 구분. CHEMBL266979의 affinity는 더 음수이고 CNN pose는 더 높다. QED는 7312 {number(seeds[IDS[0]]['ADMET_AI__QED'])} > 266979 {number(seeds[IDS[1]]['ADMET_AI__QED'])}; 네 독성 양성 예측점수는 7312가 모두 낮음. QED는 약물유사성이지 독성 분류점수가 아님. 정확한 구간·연결·입체화학 대조; 7312의 CH(OH)는 메틴기이며 CH2가 아님. 266979 카보닐 탄소 23번과 산소 24번은 C=O; 원자 번호 재전사는 불필요. 각 후보–단백질 접촉 잔기 집합을 5I4–단백질 접촉 집합과 비교.","anchors":[]},
        {"slot":"generation","source":R4+"cpu/generation_qc_manifest.json","facts":f"RNN prior 실제 {prior['raw_samples']} 출력 → {prior['filtered_candidates']} 통과, 제외 {sum(prior_removed.values())}: Ro5 위반 1개 초과 {prior_removed['Ro5_gt1']}, 빈 골격 {prior_removed['empty_scaffold']}, 골격 정원 초과 {prior_removed['scaffold_quota_exceeded']}, 유효하지 않거나 부적합한 구조 {prior_removed['invalid_or_unsuitable_structure']}. 별도 TL QC는 {tl['raw_samples']}→{tl['filtered_candidates']}, Ro5 위반 1개 초과 {tl_removed['Ro5_gt1']}, 빈 골격 {tl_removed['empty_scaffold']}. prior와 TL은 기존 BRAF 측정 스냅샷 전체(469 개발 구조만이 아님)와 독립 1,200개를 canonical SMILES로 제외; 이후 생성한 집합을 prior에 소급하지 않음. Mol2Mol만 이전 두 생성 집합과 중복 배제. prior/TL 제외 개수는 자동 표에 있으므로 필터 목적을 해석.","anchors":[]},
        {"slot":"generation","source":R4+"lead_mol2mol/REPORT_INTERPRETATION.md","facts":f"REINVENT4 {pr['upstream_release_tag']}, 공식 PubChem RNN prior(reinvent_pubchem.prior) 및 별도 공식 Mol2Mol prior({mol['prior']['filename']}, Zenodo {mol['prior']['zenodo_record_id']}); 각각의 해시 검증은 프로젝트 provenance/manifest 근거. GitHub 호스팅 CPU 활용; 비조건부 탐색·BRAF 분포 적응·선별 구조 중심 탐색의 역할 구분. Mol2Mol 유사도 범위 제외 {mol['exclusion_counts']['outside_lead_similarity_window']}행, 골격 정원 초과 {mol['exclusion_counts']['scaffold_quota']}행; 전체 생성 입체표기 {current_counts['all_generation_unique_isomeric_smiles']} / 연결성 {current_counts['all_generation_unique_connectivity']}. 세 생성 실험은 두 아키텍처 계열(prior/TL 동일 RNN, Mol2Mol Transformer)이다. 세 집합의 실제 후속 평가 범위를 구분.","anchors":[pr["upstream_release_tag"],str(mol["prior"]["zenodo_record_id"]),str(mol["exclusion_counts"]["outside_lead_similarity_window"]),str(mol["exclusion_counts"]["scaffold_quota"]),str(current_counts["all_generation_unique_connectivity"])]},
        {"slot":"analogues","source":MOL+"REPORT_INTERPRETATION.md","facts":f"전체 생성 {c['analogue_records']}행의 GNN pIC50 상승 {pred_up} / MLP logS 상승 {logs_up} / 동시 상승 {current_counts['both_higher_prediction_records']}; 성공 19행의 도킹 비교와 구분. 동시 상승 행의 실제 ΔpIC50 {delta_ranges['delta_predicted_GNN_pIC50'][0]:.6f}~{delta_ranges['delta_predicted_GNN_pIC50'][1]:.6f}, ΔlogS {delta_ranges['delta_predicted_logS'][0]:.6f}~{delta_ranges['delta_predicted_logS'][1]:.6f}; test MAE {g['metrics']['test']['MAE'] if 'MAE' in g['metrics']['test'] else g['metrics']['test']['mae']:.4f}는 평균 오차 규모이지 개별 유의성 기준이 아님. 교집합·세 사례의 구조와 지표 상충. 0001·0010은 아미노 알코올(아미노산 아님); 0001은 에터 연결 트리아졸 치환기. 0008 pose 2는 최소 affinity이지 종합 포즈 우수 판정이 아님.","anchors":[str(pred_up),str(logs_up)]},
        {"slot":"conclusion","source":RES+"fresh_model_training_replay/REPORT_INTERPRETATION.md","facts":"RF/GCN의 BRAF 활성 실측 학습 자료와 ESOL 용해도 실측 학습 자료를 구별; 독립 후보와 생성 유사체의 평가값은 예측/계산값이다. 두 선별 후보의 역할, 실제 재학습 MAE와 최신 검산, 구조 탐색 판단 및 공통 한계만 통합. 최신 독립 검산 111건은 저장 예측·구조·그림·문헌 파생 근거 검사이며 새 모델 실험이 아니다.","anchors":[]},
    ]
    tc=tomllib.loads(read(R4+"tl_cpu/actual_tl_config.toml"))["parameters"]
    require(bool(tc.get("validation_smiles_file")),"TL 실제 validation 입력 기록 누락")
    tables=[]
    def table(slot,title,header,data):
        tables.append({"slot":slot,"title":title,"rows":[header]+[[str(v) for v in row] for row in data]})
    def met(d,upper=False):
        ks=["MAE","RMSE","R2"] if upper else ["mae","rmse","r2"]
        return [d["n"]]+[number(d[k]) for k in ks]
    table("models","모델별 역할 및 평가 범위",["모델","입력","출력/평가 역할"],[
        ["RF","Morgan fingerprint","pIC50 회귀; 비교 기준"],
        ["GCN GNN","원자·결합 그래프","pIC50 예측; 활성 순위화"],
        ["ESOL MLP","RDKit 기술자 6개","logS 예측; 용해도 평가"],
        ["ADMET-AI","SMILES","ADME 및 독성 분류·물성 지표"],
        ["GNINA","수용체 PDB, 리간드 SDF","경험적 affinity, CNN pose score"],
        ["REINVENT4","사전학습 prior / train-only TL / seed SMILES","분자 생성; 후속 예측·도킹 범위는 생성 실험표 참조"]])
    table("models","실제 독립 테스트 성능",["모델(출력)","n","MAE","RMSE","R²"],[
        ["RF(pIC50)"]+met(rf["metrics"]["RF_test"],True),
        ["GCN(pIC50)"]+met(g["metrics"]["test"]),
        ["ESOL MLP(logS)"]+met(m["metrics"]["test"])])
    table("models","학습 구성 및 기준 모델",["항목","실제 기록"],[
        ["RF",rf["model"]],
        ["GCN",g["model"]+"; best epoch "+str(g["best_epoch"])],
        ["ESOL 원자료/QC",f"{m['esol_raw_rows']} / {m['esol_unique_qc_rows']}"],
        ["ESOL train/val/test"," / ".join(str(m["metrics"][k]["n"]) for k in ["train","validation","test"])],
        ["ESOL 입력",", ".join(m["feature_names"])],
        ["ESOL 구조 / best epoch",m["mlp_architecture"]+" / "+str(m["best_epoch"])],
        ["ESOL 학습 평균 예측 기준 test MAE",number(m["metrics"]["test"]["train_mean_baseline_mae"])],
        ["ADMET-AI","104개 출력 열(52개 DrugBank percentile 포함); 독립 모델 104개가 아님"]])
    lc=lib["counts"]
    mol_sampling=tomllib.loads(read(R4+"lead_mol2mol/actual_mol2mol_sampling.toml"))["parameters"]
    table("data","개발 데이터 및 독립 라이브러리 계보",["범위","단계","개수"],[
        ["개발","BRAF parent 활성 행",a["raw_activities"]],["개발","IC50 행",a["IC50_rows"]],
        ["개발","strict V600E 행 / assay / 문헌",f"{a['v600e_rows']} / {a['v600e_assays']} / {a['v600e_documents']}"],["개발","고유 구조",a["v600e_unique_rdkit_structures"]],
        ["개발","assay별 pIC50 중앙값 집계",a["v600e_preliminary_assay_level_groups"]],
        ["개발","최종 개발 구조 / 골격",f"{rf['processed_unique_structures']} / {rf['scaffold_count']}"],
        ["개발","train / validation / test"," / ".join(str(rf["split_counts"][k]) for k in ["train","validation","test"])],
        ["독립","당시 ChEMBL API 전체",lib["source_metadata"]["total_molecules_reported"]],
        ["독립","수집(원본 행 미보존, 매니페스트 집계)",lc["api_molecule_records"]],
        ["독립","비소분자 / 구조 문제 / BRAF 중복 / Ro5 / 빈 골격"," / ".join(str(lc[k]) for k in ["not_small_molecule","invalid_or_multicomponent_or_nonorganic","known_braf_tested_exclusion","ro5_gt_1","acyclic_without_murcko_scaffold"])],
        ["독립","적격(매니페스트 집계)",lc["eligible_after_structure_and_ro5"]],
        ["독립","최종 분자 / 골격",f"{lc['final_candidates']} / {lc['final_scaffolds']}"],
        ["도킹 전","GNN / MLP / 무작위 골격 다양성 대조"," / ".join(str(counts[k]) for k in ["TOP_PREDICTED_GNN_ACTIVITY_EXPLORATORY","TOP_PREDICTED_ESOL_LOGS_EXPLORATORY","RANDOM_SCAFFOLD_DIVERSE_CONTROL"])]])
    ds=dock["candidate_docking"]
    table("docking","실제 도킹과 재시도",["항목","결과"],[
        ["기준 5I4 rank1 RMSD (Å)",number(dock["native_5I4_redocking_top_pose_rmsd_A"],6)],
        ["초기 성공 / 준비 실패",f"{ds['original']['success']} / {ds['original']['ligand_preparation_failed']}"],
        ["중간 재시도 성공 누계",ds["retry_pilot"]["total_success"]],
        ["최종 성공 / 전체 / 전체 poses / rank1 poses",f"{ds['final']['success']} / {ds['final']['attempted']} / {ds['final']['poses']} / {ds['final']['success']}"],
        ["준비 조건","초기 MMFF/UFF 300회 → 재시도 ETKDGv3, MMFF 2000회"],
        ["GNINA 설정",f"v1.3.3; seed {dock['gnina']['seed']}; exhaustiveness {dock['gnina']['exhaustiveness']}; num_modes {dock['gnina']['num_modes']}; rescore"]])
    q=short["rules_are_exploratory_not_clinically_calibrated"]
    table("docking","탐색적 선정 7개 기준(임상 판정선 아님)",["평가 축","기본 기준"],[
        ["Affinity",f"≤ {q['vina_kcal_mol_le']} kcal/mol"],["CNN pose",f"≥ {q['cnn_pose_ge']}"],
        ["MLP logS",f"≥ {q['mlp_predicted_logS_ge']}"],
        ["AMES·hERG·DILI·ClinTox",f"각 < {q['admet_classifier_probability_lt']}"],
        ["구조 경고",f"PAINS={q['pains_count_eq']}, BRENK≤{q['brenk_count_le']}"],
        ["QED",f"≥ {q['qed_ge']}"],["Ro5 위반",f"≤ {q['ro5_violations_le']}"]])
    data=[]
    for k,label in [("strict","엄격"),("baseline","기본"),("relaxed","완화")]:
        hits=[x["molecule_chembl_id"] for x in sensitivity if x["passes_"+k].lower()=="true"]
        require(len(hits)==short["sensitivity_pass_counts"][k],"민감도 분모 불일치")
        qk=short["sensitivity_scenario_settings"][k]
        data.append([label,f"≤{qk['vina_kcal_mol_le']} / ≥{qk['cnn_pose_ge']} / ≥{qk['mlp_predicted_logS_ge']} / <{qk['admet_classifier_probability_lt']}",len(hits),", ".join(hits)])
    table("docking","임계값 민감도 (Affinity / CNN pose / logS / 독성 4종; 나머지 기준 동일)",["조건","변경 기준","통과 수","ID"],data)
    table("leads","최종 후보 ID 및 원본 SMILES",["ID","원본 SMILES"],[[id,seeds[id]["canonical_smiles"]] for id in IDS])
    data=[]
    for label,k in [("분자식","molecular_formula"),("회전 가능 결합","rotatable_bonds_RDKit_Strict"),("지정 입체중심","assigned_tetrahedral_centers"),("미지정 입체중심","unassigned_tetrahedral_centers")]:
        data.append([label]+[desc[id][k] for id in IDS])
    for label,k,digits in [("분자량 (Da)","mw",3),("LogP","logp",3),("HBD","hbd",0),("HBA","hba",0),("Ro5 위반","ro5_violations",0),("GNN 예측 pIC50","GNN_predicted_pIC50",4),("MLP 예측 logS","ESOL_MLP_predicted_logS",4),("rank1 affinity (kcal/mol)","gnina_rank1_affinity_kcal_mol",5),("rank1 CNN pose","gnina_rank1_cnn_pose_score",4),("CNNaffinity","gnina_rank1_cnn_affinity",4),("AMES","ADMET_AI__AMES",4),("hERG","ADMET_AI__hERG",4),("DILI","ADMET_AI__DILI",4),("ClinTox","ADMET_AI__ClinTox",4),("QED","ADMET_AI__QED",4),("PAINS","ADMET_AI__PAINS_alert",0),("BRENK","ADMET_AI__BRENK_alert",0),("최고 Morgan 유사도","max_Morgan_similarity_to_strict469",4)]:
        data.append([label]+[number(seeds[id][k],digits) for id in IDS])
    for label,k in [("4 Å 접촉 잔기","protein_residue_contacts_within_4A"),("5I4 공통 접촉 잔기","shared_native_contact_residues")]:
        data.append([label]+[contacts[id][k] for id in IDS])
    table("leads","후보 구조 기술자·예측 및 계산 지표",["지표"]+IDS,data)
    table("generation","세 생성 실험(요청/실제 출력/필터 후 구분)",["실험","요청","출력","필터 후","골격","평가 범위"],[
        ["Prior",pr["requested_samples"],prior["raw_samples"],prior["filtered_candidates"],prior["scaffolds"],"GNN/MLP/ADMET 완료; GNINA 미실시"],
        ["BRAF TL",requested,tl["raw_samples"],tl["filtered_candidates"],tl["scaffolds"],"GNN/MLP 완료; ADMET/GNINA 미실시"],
        ["Mol2Mol",mol["requested_per_seed"]*len(IDS),mol["raw_model_rows"],mol["filtered_analogues"],mol["distinct_scaffolds"],"GNN/MLP/ADMET 완료; 유사체 19+대조 2 도킹 성공"]])
    tlinfo=tl["transfer_learning_details"]
    table("generation","전이학습 및 Mol2Mol 생성 설정",["항목","실제 기록"],[
        ["Prior QC 제외 (Ro5 / 빈 골격 / 골격 정원 / 부적합)", " / ".join(str(prior_removed[k]) for k in ["Ro5_gt1","empty_scaffold","scaffold_quota_exceeded","invalid_or_unsuitable_structure"])],
        ["TL QC 제외 (Ro5 / 빈 골격)", f"{tl_removed['Ro5_gt1']} / {tl_removed['empty_scaffold']}"],
        ["BRAF TL 가중치 학습 / 검증용 / 학습·검증 제외 test",f"{tlinfo['train_molecule_count']} / {tlinfo['validation_molecule_count']} / {tlinfo['holdout_test_count_excluded']}"],
        ["TL train pIC50 하한 / epochs / batch",f"{tlinfo['pIC50_train_min']} / {tlinfo['epoch_count']} / {tlinfo['batch_size']}"],
        ["Mol2Mol 출발 구조별 요청 / 필터 후",f"{mol['requested_per_seed']} / "+", ".join(f"{k}: {v}" for k,v in mol["by_seed"].items())],
        ["Mol2Mol 필터", "유효 단일 구조, Ro5 위반 ≤1, 비어 있지 않은 골격, 자기 seed Morgan 유사도 0.35 이상 1 미만, 골격당 ≤2, 기존 프로젝트 구조 중복 제외"],
        ["Mol2Mol 입체표기 / 연결성",f"{c['analogue_isomeric_smiles']} / {c['analogue_connectivities']}"]])
    table("analogues","후속 도킹과 같은 실행의 자기 seed 비교",["항목","실제 결과"],[
        ["전체 입력 / 유사체 / 대조",f"{c['input_records']} / {c['analogue_records']} / {c['seed_controls']}"],
        ["유사체 성공 / 대조 성공 / 준비 실패",f"{c['analogue_docking_success']} / {c['seed_docking_success']} / {c['preparation_failed']}"],
        ["실제 poses (유사체 / 대조 / 합)",f"{c['analogue_actual_poses']} / {c['seed_actual_poses']} / {c['total_actual_poses']}"],
        ["준비 실패 ID",", ".join(s["failed_ids_retained"])],
        ["비교 성공 행 / 연결성",f"{cmp['evaluated_records']} / {cmp['evaluated_connectivities']}"],
        ["affinity 개선 / CNN pose 개선 / 동시", " / ".join(str(cmp[k]["record_count"]) for k in ["rank1_affinity_more_negative","rank1_CNNpose_higher","both_rank1_affinity_and_CNNpose_directionally_better"])],
        ["GNN·logS 동시 개선 / 도킹 동시 개선과 교집합",f"{s['prior_GNN_and_logS_both_higher']['record_count']} / {s['prior_GNN_and_logS_both_higher']['also_both_rank1_docking_directions_better_count']}"],
        ["GNN·logS 동시 개선 ID",", ".join(s["prior_GNN_and_logS_both_higher"]["ids"])],
        *[[x["generated_id"]+" rank1 / 최소 affinity (pose)",f"{x['actual_GNINA_rank1_affinity_kcal_mol']:+.5f} / {x['actual_GNINA_best_affinity_kcal_mol']:.5f} ({x['actual_GNINA_best_affinity_pose_rank']})"] for x in s["rank1_positive_affinity_records"]]])
    aa=C(NEW+"three_analogue_comparisons.csv")
    table("analogues","유사체 세 개의 실제 변화량(유사체 − 자기 seed)",["ID"]+[x["generated_id"] for x in aa],[
        [label]+[number(x[k],4) for x in aa] for label,k in [
        ("Δ affinity (음수 개선)","delta_rank1_affinity_kcal_mol_vs_current_seed"),("Δ CNN pose (양수 개선)","delta_rank1_CNNpose_vs_current_seed"),("Δ pIC50","delta_predicted_GNN_pIC50"),("Δ logS","delta_predicted_logS")]+[("Δ "+k,"delta_ADMET_AI__"+k+"_predicted_positive_score") for k in ["AMES","hERG","DILI","ClinTox"]]])
    # 검증 파일의 서지를 그대로 읽어 쓴다. 과거 초안에서 가져오지 않는다.
    refs=[]
    for l in read(NEW+"VERIFIED_REFERENCES.md").splitlines():
        parts=[v.strip() for v in l.strip("|").split("|")]
        if l.startswith("|") and len(parts)==3 and "DOI:" in parts[1]: refs.append(parts[1])
    require(len(refs)==10,"검증 서지 10개 누락")
    refs += ["National Cancer Institute. Melanoma Treatment (PDQ). https://www.cancer.gov/types/skin/hp/melanoma-treatment-pdq",
        "UniProtKB P15056. https://www.uniprot.org/uniprotkb/P15056/entry",
        "RCSB PDB 7P3V. https://www.rcsb.org/structure/7P3V",
        "ChEMBL CHEMBL5145. https://www.ebi.ac.uk/chembl/",
        "RDKit. https://www.rdkit.org/",
        "프로젝트 실험 원본 및 분석 코드. https://github.com/elsana0822-max/DeeplearningFinal"]
    figures=[]
    for slot,p,caption in FIGURES:
        files.add(p)
        with Image.open(path(p)) as im: im.verify()
        figures.append({"slot":slot,"path":p,"caption":caption,"sha256":sha(path(p))})
    for pp in SLOT_SOURCES.values():files.update(pp)
    files.update(["scripts/solar_report_pipeline.py","requirements-report.txt"])
    # 독립 감사에 기록된 실제 해시가 있는 현재 입력 파일은 다시 대조한다.
    for pp,meta in audit["source_hashes"].items():
        if pp in files and path(pp).is_file() and isinstance(meta,dict) and "sha256" in meta:
            require(sha(path(pp))==meta["sha256"],"독립 감사 이후 입력 변경: "+pp)
    result_links={
        "pilot_scaffolds":pilot["eligible_scaffolds"],"final_scaffolds":lc["final_scaffolds"],
        "lead_metrics":{id:{key:float(seeds[id][col]) for key,col in (("QED","ADMET_AI__QED"),("logS","ESOL_MLP_predicted_logS"),("AMES","ADMET_AI__AMES"),("hERG","ADMET_AI__hERG"),("DILI","ADMET_AI__DILI"),("ClinTox","ADMET_AI__ClinTox"))} for id in IDS},
        "affinity_example":dock["top_pose_by_docking_affinity"][0],
        "rank1_counts":{key:{k:cmp[key][k] for k in ("record_count","connectivity_count")} for key in ("rank1_affinity_more_negative","rank1_CNNaffinity_higher")},
        "seed_scores":{id:{key:float(controls[id][key]) for key in ("rank1_affinity_kcal_mol","rank1_cnn_pose_score")} for id in IDS},
    }
    # Curated connectivity interpretation is tied to exact original SMILES, not model-generated chemical names.
    reviewed_structures={
        "M2M_CHEMBL7312_0001":("CC(COCc1nc[nH]n1)NCC(O)COC(=O)C1CCCC1","cyclopentanecarboxylate 및 아미노 알코올 연결 유지; tert-butyl N-치환기를 메틸기 있는 에터 연결 트리아졸 측쇄로 변경"),
        "M2M_CHEMBL266979_0002":(r"CCCCC(C)(O)C/C=C/[C@H]1[C@H](O)CC(=O)[C@@H]1C/C=C\CCCC(=O)O","cyclopentanone 및 하이드록실기 유지; 말단 메틸 에스터가 카복실산으로 변화, Z 이중결합이 고리 방향으로 한 위치 이동"),
        "M2M_CHEMBL7312_0010":("CC(C)(C)NCC(O)COC(=O)C1CC=CC(c2ccco2)=CC1","tert-butyl 아미노 알코올 에스터 측쇄 유지; cyclopentane 대신 C=C 두 개의 비방향족 7원자 탄소환, 별도 퓨란이 단일결합으로 연결"),
    }
    require(seeds[IDS[0]]["canonical_smiles"]=="CC(C)(C)NCC(O)COC(=O)C1CCCC1" and seeds[IDS[1]]["canonical_smiles"]==r"CCCCC(C)(O)C/C=C/[C@H]1[C@H](O)CC(=O)[C@@H]1CC/C=C\CCC(=O)OC","검토된 seed 구조 변경: 구조 해석 재검토 필요")
    integrated_by_id={x["generated_id"]:x for x in analogue_rows}
    actual_by_id={x["compound_id"]:x for x in actual_analogue_docks}
    require(set(reviewed_structures)==set(cmp["both_rank1_affinity_and_CNNpose_directionally_better"]["ids"]),"구조 검토 유사체 목록 불일치")
    require(all(aid in actual_by_id and raw==actual_by_id[aid]["canonical_smiles"]==integrated_by_id[aid]["canonical_isomeric_smiles"] and actual_by_id[aid]["seed_chembl_id"]==analogue_seed_map[aid] for aid,(raw,meaning) in reviewed_structures.items()),"유사체 검토 원본 연결 불일치")
    require(mp["molecules"]==ma["molecules"]==c["analogue_records"] and ma["missing_total"]==0,"Mol2Mol 후속 예측 분모 불일치")
    result_links["science"]={
        "model_data":{"BRAF":{"models":["RF","GCN"],"development":rf["processed_unique_structures"],"train":rf["split_counts"]["train"],"test":rf["split_counts"]["test"]},"ESOL":{"models":["MLP"],"development":m["esol_unique_qc_rows"],"train":m["metrics"]["train"]["n"],"test":m["metrics"]["test"]["n"]}},
        "pilot_ids":sorted({x["molecule_chembl_id"] for x in pilot_rows}),
        "pilot_selection":{"max_morgan_to_strict469":pilot["similarity_threshold"],"distinct_scaffolds":pilot["pilot_scaffolds"],"seed":pilot["seed"]},
        "contact_counts":{aid:[int(contacts[aid]["protein_residue_contacts_within_4A"]),int(contacts[aid]["shared_native_contact_residues"])] for aid in IDS},
        "analogue_structures":{aid:{"seed":analogue_seed_map[aid],"meaning":meaning} for aid,(raw,meaning) in reviewed_structures.items()},
        "mol2mol_predictions":mp["molecules"],
    }
    fact_contract=make_fact_contract(lib,pilot,admet,c,cmp,s,aa,tl,mol,seeds,contacts)
    fact_contract.extend([
        {"id":"TARGET_STRUCTURE","slot":"target","source":SOURCES[0],"values":{"UniProt":"P15056","PDB":"7P3V","chain":"B","ligand":"5I4"},"meaning":"질병·돌연변이·치료 내성·공결정 구조의 선정 근거 및 연구 질문. [2], [11]–[14], [16]의 실제 주장과 출처 대조.","anchors":[]},
        {"id":"MODEL_TEST","slot":"models","source":[RES+"strict_v600e_rf/rf_baseline_metrics.json",RES+"gnn_strict_v600e/gnn_metrics.json",RES+"solubility_mlp/solubility_mlp_metrics.json","colab/06_strict_gnn_vs_rf.ipynb"],"values":{"test_MAE":{k:v["original"] for k,v in replay_mae.items()}},"meaning":"RF/GCN BRAF 활성 자료와 ESOL 용해도 자료를 구분하고 실제 성능 및 모델 사용 이유·외삽 한계 설명. GCN 원자 특징 7개(원자번호, 차수, 형식전하, 혼성화, 방향족성, 고리 여부, 총 수소 수)와 edge_index 입력; 별도 결합 특징 벡터 없음. Delaney [5]는 ESOL 자료, 별도 MLP는 [16].","anchors":[]},
        {"id":"DOCK_STAGES","slot":"docking","source":RES+"gnina_candidates_20/validated_retry_2026-12-05.json","values":ds,"meaning":"초기 성공과 준비 실패, 중간 누적 성공과 잔여 실패, 최종 성공 및 pose 수를 단계별로 연결. 중간 추가 성공은 중간 누계−초기 성공이며 초기 실패 전원이 중간에 성공한 것은 아님.","anchors":[]},
        {"id":"LEAD_STRUCTURES","slot":"leads","source":[SEL+"structure_evidence/structure_details.json",NEW+"independent_structure_audit.json"],"values":{id:{"formula":desc[id]["molecular_formula"],"source_smiles":seeds[id]["canonical_smiles"]} for id in IDS},"meaning":"두 후보 각각의 고리·작용기·측쇄 결합 순서·입체화학을 검증 구조로 설명. SMILES는 표 8에 자동 삽입되므로 본문 재전사 불필요.","anchors":[]},
        {"id":"GEN_QC","slot":"generation","source":[R4+"cpu/generation_qc_manifest.json",R4+"tl_cpu/generation_qc_manifest.json",R4+"lead_mol2mol/mol2mol_generation_manifest.json"],"values":{"prior":prior["filtered_candidates"],"TL":tl["filtered_candidates"],"Mol2Mol":mol["filtered_analogues"],"sampling_seed_by_stage":{"prior":prior["seed"],"TL":tl["seed"],"Mol2Mol":mol["seed"]},**generation_qc},"meaning":"각 생성 방식·실제 가중치 학습 범위, 필터·중복 제거·평가 범위와 전체 입체표기/연결성 집계 구분.","anchors":[]},
        {"id":"CONCLUSION_REPLAY","slot":"conclusion","source":[RES+"fresh_model_training_replay/fresh_training_replay_manifest.json",NEW+"audit.json"],"values":{"replay_MAE":replay_mae,"audit_total":len(audit["checks"]),"audit_passed":sum(v is True for v in audit["checks"].values())},"meaning":"실제 CPU 재학습과 111건 저장 파생 근거 독립 검산의 전부 통과 결과를 구분. 선정과 구조 확장의 의미·한계 설명을 유지하고 세부 수치의 반복을 피함.","anchors":[]},
    ])
    fact_contract.extend([
        {"id":"LIBRARY_SCAFFOLD_ROLES","slot":"data","source":[BASE+"library_manifest.json",BASE+"gnina_pilot/pilot_manifest.json"],"values":{"eligible":lc["eligible_after_structure_and_ro5"],"final":[lc["final_candidates"],lc["final_scaffolds"]],"pilot_eligible":[pilot["eligible_n"],pilot["eligible_scaffolds"]]},"meaning":"2,541 적격 단계의 골격 수는 미확인. 912는 최종 라이브러리, 910은 도킹 전 적격 집합. strict 필터 적용 이유를 설명.","anchors":[]},
        {"id":"AFFINITY_COUNTEREXAMPLE","slot":"docking","source":RES+"gnina_candidates_20/validated_retry_2026-12-05.json","values":result_links["affinity_example"],"meaning":"최저 rank1 affinity 후보도 CNN pose가 낮아 단일 점수 선택이 부적절. ID와 점수 두 개를 짧게 연결.","anchors":[]},
        {"id":"SAME_RUN_COMPARISON","slot":"analogues","source":[MOL+"summary.json",RES+"mol2mol_gnina_22/final_original/candidate_results.csv"],"values":{"rank1_counts":result_links["rank1_counts"],"seed_scores":result_links["seed_scores"]},"meaning":"동일 실행 대조군의 affinity/CNN pose 쌍과 개선 행/연결성 분모를 각각 설명. CNNaffinity와 CNN pose는 다른 출력.","anchors":[]},
    ])
    sc=result_links["science"]
    fact_contract.extend([
        {"id":"MODEL_DATA_ROLES","slot":"conclusion","source":[RES+"strict_v600e_rf/rf_baseline_metrics.json",RES+"gnn_strict_v600e/gnn_metrics.json",RES+"solubility_mlp/solubility_mlp_metrics.json"],"values":sc["model_data"],"meaning":"RF/GCN은 BRAF 자료, MLP는 별도 ESOL 자료. 결론에 상세 split 반복 없이 학습 자료 차이와 두 test 표본의 한계만 연결.","anchors":[]},
        {"id":"ANALOGUE_STRUCTURE_CHANGES","slot":"analogues","source":[MOL+"REPORT_INTERPRETATION.md",MOL+"integrated_20_analogue_scorecard.csv",RES+"mol2mol_gnina_22/final_original/candidate_results.csv"],"values":sc["analogue_structures"],"meaning":"각 ID의 실제 원본 구조에서 유지 골격·작용기·변경 위치와 지표 상충을 담당 문단에 한 번 연결. 구조 해석을 표/그림으로 대체하지 않음.","anchors":[]},
        {"id":"CONTACT_AND_PREDICTION_SCOPE","slot":"leads","source":[SEL+"gnina_top1_contact_geometry.csv",R4+"lead_mol2mol/generated_prediction_manifest.json",R4+"lead_mol2mol/generated_ADMET_manifest.json"],"values":{"candidate_contact_4A_and_shared_5I4":sc["contact_counts"],"mol2mol_predicted_records":sc["mol2mol_predictions"]},"meaning":"후보별 접촉 잔기 및 5I4 공통 잔기 비교. Mol2Mol 전체 생성물의 GNN/MLP/ADMET 예측 범위는 5절에 한 번 해석.","anchors":[]},
    ])
    return {"fact_contract":fact_contract,"result_links":result_links,"status":"SOURCE_PACKET_READY_NOT_FINAL_REPORT","slots":[{"key":k,"heading":h,"requirements":q,"sources":SLOT_SOURCES[k]} for k,h,q in SLOTS],"sources":{p:sha(path(p)) for p in sorted(files)},"tables":tables,"figures":figures,"references":refs,"candidate_smiles":{id:seeds[id]["canonical_smiles"] for id in IDS},"analogue_ids":sorted(analogue_ids),"replay_mae":replay_mae,"generation_qc":generation_qc,"focused_review":focused_review,"analogue_prediction_ranges":delta_ranges,"analogue_preparation":{"failed_id":fail["compound_id"],"embed_attempts":len(fail["attempts"]),"stereo_counts":stereo_counts},"analogue_seed_map":analogue_seed_map,"method_evidence":{"docking_stages":ds,"pilot_eligible":pilot["eligible_n"],"gnn_test_mae":g["metrics"]["test"].get("MAE",g["metrics"]["test"].get("mae")),"library_stages":{"collected":lc["api_molecule_records"],"eligible":lc["eligible_after_structure_and_ro5"],"final":lc["final_candidates"]},"admet_scope":{"development":rf["processed_unique_structures"],"independent":lc["final_candidates"]},"rank1_extrema":rank1_extrema,"filter_counts":{k:lc[k] for k in ("not_small_molecule","invalid_or_multicomponent_or_nonorganic","known_braf_tested_exclusion","ro5_gt_1","acyclic_without_murcko_scaffold")},"reinvent_version":pr["upstream_release_tag"],"mol_sampling":{k:mol_sampling[k] for k in ("sample_strategy","temperature","randomize_smiles")}},"core_coverage":{"assays":a["v600e_assays"],"documents":a["v600e_documents"],"prediction_up":pred_up,"solubility_up":logs_up,"prior_seed":prior["seed"],"tl_seed":tl["seed"],"mol2mol_seed":mol["seed"],"audit_total":len(audit["checks"]),"audit_passed":sum(v is True for v in audit["checks"].values())},"source_identifiers":{"rnn_prior":"reinvent_pubchem.prior","mol2mol_prior":mol["prior"]["filename"],"uniprot":"P15056"}}
def dump(p,obj):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def load_prepared_bundle(work):
    """Recompute the official bundle and compare it with its JSON round-trip."""
    b=make_bundle()
    stored=json.loads((work/"evidence.json").read_text(encoding="utf-8"))
    require(isinstance(stored,dict),"EVIDENCE_INVALID: evidence.json must contain an object")
    changed=sorted(k for k in b.keys()|stored.keys() if k not in b or k not in stored or b[k]!=stored[k])
    require(not changed,"EVIDENCE_CHANGED: 근거 갱신됨: "+", ".join(changed)+"; 원본 보존 후 새 prepare 및 본문 검토 필요")
    return b

def load_prose(p):
    """Accept JSON written by Python, PowerShell UTF-8/BOM or UTF-16/BOM."""
    require(p.is_file(),"새 본문 파일 없음: "+str(p))
    raw=p.read_bytes()
    encoding="utf-16" if raw.startswith((codecs.BOM_UTF16_LE,codecs.BOM_UTF16_BE)) else "utf-8-sig"
    try:
        obj=json.loads(raw.decode(encoding))
    except (UnicodeError,json.JSONDecodeError) as exc:
        raise ValueError("본문 JSON 인코딩/문법 오류 (UTF-8 권장): "+str(exc)) from exc
    require(isinstance(obj,dict) and set(obj)=={k for k,h,q in SLOTS},"본문 JSON 절 키가 일치하지 않음")
    for k,v in obj.items():
        require(isinstance(v,list) and v and all(isinstance(x,str) and x.strip() for x in v),"본문은 빈 값 없는 문자열 문단 배열이어야 함: "+k)
    return obj
def prepare(work):
    require(not (work/"solar_text.json").exists(),"기존 본문 발견: 작업 폴더를 별도 보존하고 빈 작업 폴더에서 prepare를 실행한다.")
    b=make_bundle();work.mkdir(parents=True,exist_ok=True)
    dump(work/"evidence.json",b)
    dump(work/"runtime.json",{"python":platform.python_version(),"system":platform.system(),"python_docx":version("python-docx"),"pillow":version("Pillow"),"status":"PREPARE_ONLY_NOT_REPORT"})
    text=["# 보고서 작성용 원본 근거 색인 (작성용 자료, 제출 본문 아님)","글자 수는 감사용 정보이며 압축 목표가 아니다. 실제 제출 형식 페이지 초과 시에만 최대 두 번 중복을 정리하고 필수 연구 내용은 유지한다. 렌더링 실패 시 검증 DOCX를 보존하고 종료한다. 근거 문서 전체를 본문으로 전사하지 말고 각 사실을 담당 절에서 한 번 설명한다.","절 제목·표·그림·서지는 자동 삽입한다. 본문 JSON에는 번호 없는 문단만 작성한다. 각 절의 표·그림은 핵심 결과를 해석하되 모든 값을 재나열하지 않는다. 각 절에서 지정한 참고문헌 번호를 해당 주장 뒤에 각각 [번호] 형식으로 연결한다. [11] NCI의 흑색종 치료, [15] RDKit, [16] 프로젝트 자체 수치·실험. 번호 사용 여부뿐 아니라 주장과 서지의 의미 일치가 필요하다. 본문 JSON은 숫자 대괄호 [1] [13]을 유지한다. DOCX 조립에서 본문 인용 번호만 자동 위첨자 처리한다(서지 목록은 일반 글자). 같은 근거의 연속 주장은 묶되 필요한 인용은 보존한다. 자료가 있는 각 절의 핵심 그림과 표는 각각 한 번 이상 기존 해석 문장에 전역 번호를 연결한다(별도 반복 문장 금지)."]
    for slot in b["slots"]:
        k=slot["key"];text+=["\n## "+slot["heading"],"작성·검토 지침(본문에 인용하지 않음): "+slot["requirements"],f"본문 권장 분량: 약 {SECTION_TARGETS[k]}자(절별 강제 상한 아님)."]
        text+=["필수 번호 인용: "+", ".join(f"[{i}]" for i in sorted(REQUIRED_CITATIONS.get(k,set()))),"필수 원본·해석 근거:",*["- "+p for p in slot["sources"]]]
        for card in b["fact_contract"]:
            if card["slot"]==k:
                text.append(f"- 사실 카드 {card['id']} — 원본값: "+json.dumps(card["values"],ensure_ascii=False)+". 근거: "+str(card["source"])+" | 작성·검토 요점(본문 복사 금지): "+card["meaning"])
        if k=="target":
            text+=["\n필수 생물학적 근거: 기존 BRAF 억제 치료의 획득 내성 보고(Nazarian [2])와 다른 구조 탐색의 필요성을 연결. 내성 극복을 입증한 것이 아니다."]
        if k=="models":
            scope=b["method_evidence"]["admet_scope"]
            text += [f"\nADMET-AI 실제 추론 대상: BRAF 개발 {scope['development']}개 및 독립 스크리닝 {scope['independent']}개(104열 중 52 DrugBank percentile). RF/GCN 입력은 구조 표현, 실측 pIC50는 지도학습 목표값, V600E assay 주석은 자료 선별 조건. ESOL MLP 입력은 기술자, 실측 logS는 목표값. [16]"]
            text+=["\n모델 원저: RF [3], GCN [4], ESOL [5], ADMET-AI [6], GNINA [7], REINVENT4 [8]. 실제 프로젝트 실행·수치 [16]. ESOL 기반 logS의 BRAF 후보 적용은 분포 이동/외삽으로 개별 오차가 검증되지 않음."]
        if k=="data":
            fc=b["method_evidence"]["filter_counts"]; stages=b["method_evidence"]["library_stages"]
            text+=[f"\n독립 계보: 수집 {stages['collected']:,}건 → 아래 다섯 제외 항목 합계 {sum(fc.values())}건 제외 → 적격 {stages['eligible']:,}건 → 정렬·골격 정원·상한 적용 → 최종 {stages['final']:,}개. 제외 항목별 대응: 비소분자 {fc['not_small_molecule']}, 구조 문제 {fc['invalid_or_multicomponent_or_nonorganic']}, 기존 BRAF 중복 {fc['known_braf_tested_exclusion']}, Ro5 위반 2개 이상 {fc['ro5_gt_1']}, 빈 골격 {fc['acyclic_without_murcko_scaffold']}. 25,898 → IC50 11,017 → strict 499는 개발 자료의 별도 단계. 독립 적격 2,541에서 Ro5 위반 수·ChEMBL ID 문자열 순 정렬 및 골격당 최대 2개/전체 최대 1,200개로 선택; 세부 제외 사유 분해 불가. 수치는 표 4에 보존하고 본문은 선정 방법과 의미 위주."]
            core=b["core_coverage"]
            text+=[f"\n필수 데이터 출처 해석: strict 499행의 {core['assays']}개 고유 assay 및 {core['documents']}개 고유 문헌은 측정 조건 이질성의 근거. 표 4 및 [16]."]
        if k=="generation":
            m=b["method_evidence"]; ms=m["mol_sampling"]
            text+=[f"\n실제 실행 설정: REINVENT4 {m['reinvent_version']}, Mol2Mol {ms['sample_strategy']} 다항분포 샘플링, temperature {ms['temperature']}, randomize_smiles={ms['randomize_smiles']}. [8] 원저, [16] 프로젝트 기록."]
            core=b["core_coverage"]
            text+=[f"\n실제 난수 seed: prior {core['prior_seed']}, Mol2Mol {core['mol2mol_seed']}; TL 설정은 표 11 및 실제 config. 152는 입체표기 합계, 150은 연결성 중복 제거 결과. 두 공식 prior는 각각 별도의 파일·무결성 검증 기록을 갖는다. (해시 원문은 원본 기록.)"]
            q=b["generation_qc"]
            text+=["\n필수 원본 집계 (본문 한 번, [16]): Mol2Mol 유사도 범위 이탈 "+str(q["similarity_excluded"])+"행 / 골격 정원 초과 "+str(q["scaffold_excluded"])+"행. 전체 세 생성 집합 입체표기 "+str(q["isomeric_total"])+"개 / 연결성 "+str(q["connectivity_total"])+"개. prior/TL은 기존 BRAF 측정 스냅샷 전체와 독립 1,200개를 제외; TL은 실제 RNN 가중치 학습을 수행, Mol2Mol은 사전학습 Transformer 샘플링. 각 가중치의 출처·해시 검증 기록은 구분."]
        if k=="analogues":
            ex=b["method_evidence"]["rank1_extrema"]
            mae=b["method_evidence"]["gnn_test_mae"]
            text+=[f"\n동일 실행 비교 결과 및 해석 [16]: 동일 실행 성공 {ex['n']}행의 최대 affinity 개선은 {ex['affinity']['id']} ({ex['affinity']['affinity']:+.5f} kcal/mol), 최대 CNN pose 상승은 {ex['cnn_pose']['id']} ({ex['cnn_pose']['cnn_pose']:+.5f})로 서로 다른 유사체이다. pIC50 동시 상승 행의 작은 변화폭은 GNN held-out test MAE {mae:.4f} (평균 절대오차 참고 규모)와 비교하면 실측 활성 개선을 입증하지 않는다. MAE는 개별 오차 한계나 신뢰구간·유의성 기준이 아니다. 0008의 최소값은 계산 affinity 점수이며 실측 결합 에너지가 아니다."]
            core=b["core_coverage"]
            text+=[f"\n필수 예측 비교 (전체 생성 20행): GNN pIC50 상승 {core['prediction_up']}행, MLP logS 상승 {core['solubility_up']}행, 동시 상승 4행. 성공 도킹 19행을 다른 분모로 설명. 전체 성공 {b['method_evidence']['rank1_extrema']['n']}행에서 최대 affinity 개선 {b['method_evidence']['rank1_extrema']['affinity']['id']} 및 최대 CNN pose 상승 {b['method_evidence']['rank1_extrema']['cnn_pose']['id']}를 구분."]
            prep=b["analogue_preparation"]; seeds=b["analogue_seed_map"]
            text+=["\n필수 후속 비교 원본: "+", ".join(f"{id} → {seed}" for id,seed in seeds.items() if id.endswith(("_0001","_0002","_0010")))+". "+prep["failed_id"]+f"의 ETKDGv3 임베딩 {prep['embed_attempts']}회 실패. 성공 유사체의 미지정 입체중심 분포: "+", ".join(f"{k}개 {v}행" for k,v in prep["stereo_counts"].items())+". 각 출발 구조와 실패·분포는 본문에 한 번, 중복 없이 설명한다."]
            text+=["\n동시 예측 상승 4행의 실제 범위 (본문 한 번, [16]): "+", ".join(f"{label}: {b['analogue_prediction_ranges'][key][0]:.6f}~{b['analogue_prediction_ranges'][key][1]:.6f}" for key,label in [("delta_predicted_GNN_pIC50","ΔpIC50"),("delta_predicted_logS","ΔlogS")])+". 0015/0016은 동일 연결성·동일 예측값. 0010의 네 독성 양성 점수는 모두 증가(표의 변화량 근거)."]
        if k=="conclusion":
            text+=["\n별도 CPU 재학습은 실제 가중치 재학습 성공 기록이다. 아래 전후 test MAE와, 저장 원본·파생 자료에 대한 111건 독립 검산(재학습 아님)은 별개. 재학습 manifest의 기존 → 재학습 test MAE (합리적 반올림 허용):"]
            for label,values in b["replay_mae"].items():
                text.append(f"- {label}: {values['original']:.10f} → {values['retrained']:.10f}; 절대 차이 {abs(values['original']-values['retrained']):.10g}")
        for item in b["focused_review"]:
            if item["slot"]==k:text+=["\n핵심 사실 대조(본문 작성 후 의미 검토): "+item["facts"],"근거: "+item["source"]]
        for p in slot["sources"]:
            if p.endswith("/REPORT_INTERPRETATION.md"):
                text+=["\n해석 근거(아래 자료의 사실을 검토하여 자신의 문장으로 작성):",read(p)]
        for n,t in enumerate(b["tables"],1):
            if t["slot"]==k:text += [f"\n표 {n}. "+t["title"],*[" | ".join(row) for row in t["rows"]]]
        for n,f in enumerate(b["figures"],1):
            if f["slot"]==k:text += [f"그림 {n}. "+f["caption"]+" — "+f["path"]]
    text+=["\n## 공통 검토 근거(필수 네 항목 및 이전 오류 점검)",*["- "+p for p in [SOURCES[1],"skill/screening-report/references/required_detail.md","skill/screening-report/references/final_review.md","report/REPORT_REVISION_REVIEW_2026-12-13.md","report/REPORT_REVISION_REVIEW_2026-12-18.md"]],"\n## 인용 서지",*[f"[{i}] {x}" for i,x in enumerate(b["references"],1)]]
    (work/"evidence.md").write_text("\n".join(text)+"\n",encoding="utf-8")
    dump(work/"solar_text.template.json",{k:[] for k,h,q in SLOTS})
    return b
# 실제 보고서 CLI는 최신 main의 동일한 clean checkout에 출처를 고정한다.
# selftest는 오프라인/CI에서도 동작하는 별도 조립 시험이며 실제 보고서 출처를 주장하지 않는다.
def git_run(*args):
    try:
        return subprocess.run(["git","-C",str(ROOT),*args],check=True,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=60).stdout.strip()
    except (OSError,subprocess.SubprocessError) as exc:
        raise ValueError("GIT_SOURCE_CHECK_FAILED: git HEAD/origin/main 확인 실패. 실제 Git 오류 및 새 clone을 확인: "+str(exc)) from exc

def source_state(b):
    paths=sorted(b["sources"])
    git_run("ls-files","--error-unmatch","--",*paths)
    git_run("diff","--quiet","HEAD","--",*paths)
    return {"head_sha":git_run("rev-parse","HEAD"),"pipeline_sha256":sha(Path(__file__)),
            "skill_sha256":sha(ROOT/"skill/screening-report/SKILL.md"),
            "word_page_gate_sha256":sha(ROOT/"scripts/word_page_gate.ps1"),
            "source_hash_count":len(paths),"evidence_sha256":hashlib.sha256(json.dumps(b,sort_keys=True,ensure_ascii=False).encode("utf-8")).hexdigest()}

def check_latest_main(state, remote):
    require(re.fullmatch(r"[0-9a-f]{40}",remote) is not None and state["head_sha"]==remote,
            "STALE_CHECKOUT: 현재 HEAD가 최신 origin/main과 다름. 기존 폴더를 보존하고 최신 main을 새 clone한 뒤 prepare를 실행한다.")

def validate_run_source(work,b):
    p=work/"run_source.json"
    require(p.is_file(),"RUN_SOURCE_MISSING: 최신 main에서 prepare를 먼저 실행한다.")
    record=json.loads(p.read_text(encoding="utf-8"))
    state=source_state(b)
    check_latest_main(state,record.get("verified_main_sha",""))
    require(all(record.get(k)==v for k,v in state.items()),"SOURCE_CHANGED: HEAD/조립 코드/Skill/근거가 prepare 이후 변경됨. 새 실행으로 준비한다.")
    return record

def setfont(style,size):
    style.font.name="Malgun Gothic";style.font.size=Pt(size)
    style.element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"),"Malgun Gothic")
# 본문 인용·명백한 오타·장황한 해시를 검사한다. 의미 검토는 Solar가 별도 수행한다.
REQUIRED_CITATIONS={"target":{1,2,11,12,13,16},"models":{3,4,5,6,7,8,16},"data":{9,10,14,15,16},"docking":{7,16},"leads":{16},"generation":{8,16},"analogues":{16},"conclusion":{16}}
def wrong_0010_furan(text):
    # 명칭 등장 자체, 한국어/영어 혼용, 정상적인 부정 표현은 차단하지 않는다.
    term=r"(?:benzofuran|벤조\s*[퓨푸]란)"
    for sentence in re.split(r"(?<=[.!?。])\s+",text):
        if "0010" not in sentence:
            continue
        if re.search(rf"{term}\s*(?:(?:구조|고리)\s*)?(?:이다|입니다|를\s*(?:포함한다|형성한다)|으로\s*구성된다)",sentence,re.I):
            return True
        if re.search(r"\b(?:is|has|contains)\s+(?:a\s+)?(?:fused\s+)?benzofuran\b",sentence,re.I):
            return True
    return False

def wrong_266979_sidechain(text):
    # 실제로 관찰된 전체 구간의 메틸렌 수 오기만 차단한다.
    if "266979" not in text:
        return False
    carbonyl=r"(?:(?:메틸|methyl)\s*)?(?:에스터|에스테르|ester)\s*(?:카보닐|카르보닐|carbonyl)"
    two=r"(?:두|2)\s*(?:개(?:의)?\s*)?(?:메틸렌(?:기)?|methylene(?:\s+groups?)?|CH[₂2])"
    pattern=rf"고리\s*(?:와|과|에서)\s*{carbonyl}\s*(?:사이(?:에|에는)?|까지)\s*(?:정확히\s*|총\s*|오직\s*|단\s*)?{two}\s*(?:이|가)?\s*(?:개재한다|존재한다|있다)(?=[.。;]|$)"
    return bool(re.search(pattern,text,re.I))

# 실제 본문 글자 수(공백 포함, 제목/자동 표·그림·서지 제외). 표가 이미 제공하는 수치를 반복하지 않는다.
BODY_TARGET=15500
BODY_REVIEW_THRESHOLD=16500
SECTION_TARGETS={"target":1000,"models":2400,"data":2000,"docking":1450,"leads":1900,"generation":2150,"analogues":3000,"conclusion":1600}
def prose_budget(prose):
    counts={k:sum(len(p) for p in vs) for k,vs in prose.items()}
    total=sum(counts.values())
    return {"total_chars":total,"target_chars":BODY_TARGET,"review_threshold_chars":BODY_REVIEW_THRESHOLD,"status":"REVIEW_REPETITION_AND_COVERAGE_NOT_AUTOMATIC_FAILURE" if total>BODY_REVIEW_THRESHOLD else "WITHIN_GUIDANCE","sections":{k:{"chars":v,"target":SECTION_TARGETS[k]} for k,v in counts.items()}}

def repeated_sentence_candidates(prose):
    # 긴 동일 문장만 위치를 보여준다. 유사한 과학적 진술은 의미 검토로 남긴다.
    seen={}; repeated=[]
    for k,vs in prose.items():
        for i,p in enumerate(vs,1):
            for sentence in re.split(r"(?<=[.!?。])\s+|\n+",p):
                key=re.sub(r"\s+|\[\d+\]","",sentence)
                if len(key)<40:continue
                loc={"slot":k,"paragraph":i}
                if key in seen:repeated.append({"first":seen[key],"repeat":loc,"sentence":sentence})
                else:seen[key]=loc
    return repeated

def explicit_instruction_leak(text):
    # Actual editorial statements in the 23-page report. Normal research past-tense/limitations remain valid.
    if re.search(r"evidence(?:\.md)?(?:의|\s*에\s*있는)[^.!?。\n]{0,70}한\s*문장에\s*기재한다|두\s*방향을\s*하나의\s*비교\s*문장으로\s*묶어[^.!?。\n]{0,45}해석하면\s*안\s*된다|자료\s*역할\s*구분은\s*방법[·ㆍ/–—-]결과[·ㆍ/–—-]결론\s*모두에서\s*유지한다",text,re.I):
        return True
    if re.search(r"세부\s*제외\s*사유를[^.!?。\n]{0,45}분해하지\s*않는다|두\s*방향을\s*하나로\s*묶어[^.!?。\n]{0,45}해석해서는\s*안\s*된다|모든\s*절에서[^.!?。\n]{0,40}일관되게\s*유지되어야\s*한다|보고서\s*본문에서[^.!?。\n]{0,45}언급하되|해시\s*문자열\s*전체는[^.!?。\n]{0,35}저장소에\s*둔다|그림만으로\s*대체하지\s*않는다|(?:이\s*)?해석은\s*압축\s*후에도\s*유지한다|(?:best[- ]?affinity|rank[- ]?1)\s*값으로\s*바꾸어\s*보고하지\s*않는다|(?:표|그림)\s*\d+[^.!?。\n]{0,65}자동\s*삽입된\s*원본\s*자료|(?:실패와\s*예외|예외와\s*실패)[^.!?。\n]{0,30}그대로\s*보고하며|모든\s*이중결합이\s*없다는\s*서술은\s*부정확하다",text,re.I):
        return True
    if re.search(r"각\s*모델은[^!?\n]{0,100}입력[^!?\n]{0,100}선정\s*이유[^!?\n]{0,100}설명한다|각\s*집합의[^!?\n]{0,70}데이터\s*절에서\s*구별한다|(?:각\s*유사체마다|세\s*유사체의)[^!?\n]{0,100}한\s*문단에[^!?\n]{0,100}(?:설명|묶어)|(?:처음|최초)\s*472[^!?\n]{0,80}188[^!?\n]{0,35}혼합하지\s*않는다|도킹[^!?\n]{0,60}analogues\s*절에서\s*상세히\s*설명한다",text,re.I):
        return True
    if re.search(r"각\s*절에서[^!?\n]{0,65}(?:구별|구분)하여\s*설명한다|(?:표|그림)\s*\d+에\s*자동\s*삽입되며|실패\s*행과\s*점수\s*공란을\s*그대로\s*유지하며|prior\s*QC의\s*배제\s*대상으로\s*소급하지\s*않는다",text,re.I):
        return True
    if re.search(r"(?:실제\s*버전|실행\s*버전)[^!?\n]{0,55}(?:manifest|매니페스트)에서\s*확인한다|보고서\s*전반에서[^!?\n]{0,55}유지한다|자동\s*표\s*\d+에\s*보존|입증된\s*사실로\s*쓰지\s*않는다",text,re.I):
        return True
    if re.search(r"낮은\s*성능을\s*가리지\s*않|재계산(?:하였|했)다고\s*서술하지\s*않|각\s*집합의\s*목적[^.!?。]{0,55}본문에서\s*간단히\s*구별|각각의\s*구조\s*변화와\s*지표\s*상충[^.!?。]{0,65}연결하여\s*설명한다|각각에\s*대해\s*구체적으로\s*서술하며",text,re.I):
        return True
    if re.search(r"초기\s*실패\s*기록은\s*삭제하지\s*않는다|도킹\s*전[^.!?。\n]{0,55}도킹\s*후[^.!?。\n]{0,25}기준을\s*구분한다|(?:세\s*도킹\s*동시\s*개선\s*유사체|최종\s*우선\s*검토\s*후보)[^.!?。\n]{0,100}(?:확인해\s*설명한다|함께\s*설명한다)|하나의\s*문장으로\s*묶어[^.!?。\n]{0,45}해석하면\s*안\s*된다|수동\s*수정\s*셀[^.!?。\n]{0,75}서술은\s*하지\s*않는다|(?:역할|세부\s*성능\s*수치)[^.!?。\n]{0,40}\d+절에\s*맡긴다",text,re.I):
        return True
    if re.search(r"3IDP를\s*(?:wild[- ]?type|야생형|WT)\s*대조\s*구조로\s*부르지\s*않는다|계산\s*자원\s*선택[^.!?。\n]{0,45}분리해\s*설명한다|세\s*도킹\s*동시\s*개선\s*유사체[^.!?。\n]{0,55}구조\s*변화와\s*지표\s*상충을\s*각각\s*설명한다|hERG\s*하나만\s*설명해서는[^.!?。\n]{0,40}드러나지\s*않는다|pose\s*2[^.!?。\n]{0,100}rank[- ]?1\s*값을\s*바꾸지\s*않는다",text,re.I):
        return True
    # 작성 행위의 목적어가 명확한 경우만 차단한다. 정상 부정/한계와 구분.
    if re.search(r"메틴[^.!?。\n]{0,70}메틸렌으로\s*기술하지\s*않|CH\s*\(OH\)[^.!?。\n]{0,70}메틸렌으로\s*기술하지\s*않|해시\s*문자열[^.!?。\n]{0,50}보고서\s*본문이\s*아닌[^.!?。\n]{0,40}보존한다|(?:도킹|학습|실행)(?:을?\s*)?수행했다고\s*쓰지\s*않|본문에서[^.!?。\n]{0,100}대체하지\s*않는다|후보별[^.!?。\n]{0,80}(?:leads|analogues|generation)\s*절에서\s*다룬다",text,re.I):
        return True
    # 실제 편집 행위의 노출만 검출. '대조하며/대조했다', 검증된 범위의 부정 등은 단독으로 차단하지 않는다.
    if re.search(r"데이터\s*절에[^.!?。\n]{0,90}간결하게\s*포함한다|(?:표|그림)\s*\d+[^.!?。\n]{0,50}자동\s*삽입된다|실제\s*해시(?:\s*문자열)?\s*전체[^.!?。\n]{0,40}(?:저장소|감사)\s*기록에\s*둔다|(?:manifest|매니페스트)[^.!?。\n]{0,80}자동\s*추출된\s*값과\s*대조하여\s*보존|종합하여\s*결론을\s*맺으며|두\s*공식\s*prior[^.!?。\n]{0,100}출처와\s*함께\s*보고하며",text,re.I):
        return True
    # 명시적인 편집/과제 지시만 차단; 방법의 실제 수행 및 과학적 부정은 정상.
    if re.search(r"각\s*모델의\s*입력과\s*출력[^.!?。\n]{0,90}함께\s*설명한다|세\s*유사체의\s*구조\s*변화와\s*지표\s*상충을\s*각각\s*설명한다|(?:실제\s*)?해시\s*(?:무결성\s*)?검증\s*사실[^.!?。\n]{0,30}기록에\s*둔다|결론에서도[^.!?。\n]{0,180}차이를\s*유지한다|교수(?:님)?이\s*지정한\s*(?:값|수)|교수(?:님)?\s*지정값",text,re.I):
        return True
    # 연구의 부정적 결과나 과학적 한계 서술이 아닌 명시적 작성 행위만 검사한다.
    if re.search(r"실제\s*해시\s*문자열[^.!?。\n]{0,50}감사\s*기록에\s*둔다|수행했다고\s*기술하지\s*않는다|도킹\s*전[^.!?。\n]{0,55}도킹\s*후[^.!?。\n]{0,40}구분하여\s*기술한다|최종\s*보고서의\s*자동\s*표\s*\d+개[^.!?。\n]{0,100}(?:페이지|쪽|검사\s*기록|판정)|질병[·ㆍ]\s*타겟\s*선정\s*근거는[^.!?。\n]{0,100}에\s*연결하고",text,re.I):
        return True
    if re.search(r"3IDP를\s*(?:야생형|WT)\s*대조\s*구조로\s*부르지\s*않는다|사전등록된\s*기준이라고\s*쓰지\s*않는다|(?:7P3V|chain\s*B|5I4)[^.!?。\n]{0,70}사용한\s*근거를\s*명시하며",text,re.I):
        return True
    if re.search(r"\[\d+\]\s*에\s*연결한다|확인되지\s*않은\s*(?:치환기\s*(?:이름|명칭)|결합\s*위치)[^.!?。\n]{0,60}추정하지\s*않는다|rank[- ]?1\s*값으로[^.!?。\n]{0,25}바꾸어\s*보고하지\s*않는다",text,re.I):
        return True
    if re.search(r"(?:한\s*문장으로|각\s*문단에)[^.!?。\n]{0,35}(?:구분|구별|기술|설명)(?:하여\s*설명)?한다|(?:연구방법|재현성\s*한계|본문|보고서)[^.!?。\n]{0,35}명시되어야\s*한다|(?:초기\s*)?실패\s*기록[^.!?。\n]{0,45}(?:삭제하지\s*않고|보존하여)[^.!?。\n]{0,25}보고서에\s*남긴다|(?:수치|값)의?\s*(?:전체\s*)?재나열보다[^.!?。\n]{0,60}(?:해석|설명)|(?:각\s*유사체마다|각\s*집합의)[^.!?。\n]{0,80}(?:기술하되|구분하여\s*설명한다)|(?:도킹\s*성공|전체\s*생성)[^.!?。\n]{0,90}분모를\s*구분해야\s*한다|하나의\s*문장으로[^.!?。\n]{0,50}해석해서는\s*안",text,re.I):
        return True
    if re.search(r"(?:보고서에서|본문에서)[^.!?。\n]{0,35}(?:구별|구분)한다|(?:실패|예외)[^.!?。\n]{0,100}(?:보존(?:하여|해)\s*보고한다|없애지\s*않고[^.!?。\n]{0,30}보존한다)|(?:결합기전|구조활성관계|신규성)[^.!?。\n]{0,50}만들어\s*넣지\s*않",text,re.I):
        return True
    if re.search(r"(?:사실(?:을|은|도)\s*숨기지\s*않|(?:데이터|모델|도킹|결과|구조|생성|결론)\s*절(?:에서|에서는)[^.!?。\n]{0,85}(?:구별|구분)하여\s*서술한다|(?:인용은|인용을)[^.!?。\n]{0,40}(?:해당\s*)?서지에\s*연결한다|(?:역할|사실|점)을\s*구분하여\s*서술한다|(?:^|[.!?。]\s*|,\s*)둘을\s*혼동하지\s*않는다)",text,re.I):
        return True

    if re.search(r"(?:(?:원자\s*번호|색인)[^.!?。\n]{0,60}본문에\s*(?:나열|기재)하지\s*않|(?:본문|결론)(?:에|에서|에도|에서도)[^.!?。\n]{0,45}(?:반복한다|반복하며|나열하지\s*않|바꿔\s*쓰지\s*않)|결론에서도\s*반복하며|(?:검증|도킹|학습|개선)(?:하였|했)다고\s*쓰지\s*않|약효\s*개선으로\s*바꿔\s*쓰지\s*않|(?:보고서|본문)[^.!?。\n]{0,50}(?:11\s*pt|20\s*쪽\s*이내)[^.!?。\n]{0,60}(?:목표|작성|제공)|(?:prepare[,·\s]+build[,·\s]+verify)[^.!?。\n]{0,50}(?:별개로\s*보고|작성|제공)|(?:발생률\s*백분율|발생률[^.!?。\n]{0,10}정량)[^.!?。\n]{0,100}(?:선정\s*사유|작성)[^.!?。\n]{0,50}포함하지\s*않았|(?:초기\s*실패\s*기록|예외)[^.!?。\n]{0,50}(?:생략하지\s*않고|결과에서\s*지우지\s*않)|예비\s*자료와\s*시범군[^.!?。\n]{0,60}구분하여\s*서술한다|(?:rank[- ]?1\s*값|best-affinity\s*값)[^.!?。\n]{0,85}별도\s*열로\s*유지해야|(?:작용기\s*(?:이름|명칭)|치환(?:기\s*명칭|\s*위치)|결합\s*위치)[^.!?。\n]{0,60}추측(?:해\s*붙이지|하지)\s*않는다|(?:생성\s*수|도킹\s*성공\s*수)[^.!?。\n]{0,65}혼동하지\s*않는다|이번\s*실행의\s*prepare[·,\s]+build[·,\s]+verify[^.!?。\n]{0,75}구분된다)",text,re.I):
        return True
    return bool(re.search(r"(?:각\s*모델을\s*단순히\s*나열하지\s*않고[^.!?。\n]{0,120}설명한다|(?:그림|표|결과|실패\s*기록|재준비\s*조건)[^.!?。\n]{0,40}그대로\s*보존한다|(?:골격|scaffold)\s*(?:\d+개?)?\s*(?:를|을)?\s*섞지\s*않는다|(?:도킹|학습|실행)했다고\s*쓰지\s*않|이\s*두\s*값을\s*혼동하지\s*않는다)|보고서에\s*자동\s*삽입|보고서에\s*명시한다|학습했다고\s*(?:서술|단정)하지\s*않|(?:예외|결과)를\s*숨기지\s*않|(?:숨기지\s*않아야\s*할|숨기지\s*말아야\s*할)\s*예외|(?:값|수치)을\s*만들어\s*넣지\s*않|(?:구조|실험|후보|구간|집합|분모|평가\s*범위)(?:을|를)\s*혼동하지\s*않|(?:서술|설명|기재|언급|표현)하(?:지\s*않(?:는다|습니다)|면\s*잘못(?:이다|입니다))|(?:아키텍처|모델\s*수|실험\s*수)[^.!?。\n]{0,30}부풀리지\s*않|매니페스트[^.!?。\n]{0,100}때에만\s*보고|(?:본문|결론)(?:에|에서|에도|에서도)[^.!?。\n]{0,45}(?:언급|서술|명시|유지)한다|구조\s*감사\s*기록을\s*인용한다|작성\s*지시문|프롬프트\s*지침",text,re.I))

# Topic ownership candidates locate duplicated DETAIL, not every legitimate reference to a result.
TOPIC_OWNERS=[
    ("RF/GCN 시험 성능 상세","models",r"0[.]831[0-9]*|0[.]840[0-9]*|0[.]3447|0[.]2468","결론은 RF 비교의 핵심 의미만, analogues의 MAE 해석·재학습 수치 등 고유 근거는 유지"),
    ("BRAF 분할 수치","data",r"(?=.*(?<!\d)403(?!\d))(?=.*(?<!\d)21(?!\d))(?=.*(?<!\d)45(?!\d))","모델 절에는 동일 분할 평가 역할, data에는 상세 계보·분할"),
    ("ESOL 분할 수치","models",r"(?=.*(?:1,?020))(?=.*(?<!\d)60(?!\d))(?=.*(?<!\d)36(?!\d))","ESOL 별도 학습이라는 사실은 필요 위치에 유지"),
    ("후보별 물성·독성 점수 반복","leads",r"(?=.*(?:0[.]7179|0[.]3981|0[.]0709|0[.]3312|0[.]2493|0[.]3816|2[.]2065|4[.]2647))(?=.*(?:QED|AMES|hERG|logS|ADMET))","표 9의 수치 전체 재나열 대신 후보별 선정 이유와 비교 방향; 결론에 두 후보 역할"),
    ("생성 모델 설정 상세","generation",r"(?=.*(?:RNN|LSTM))(?=.*(?:Transformer|트랜스포머|Mol2Mol))","models·conclusion에는 역할과 연구 결론만; generation의 세 실험 설정 유지"),
    ("공결정 설명 반복","target",r"(?=.*7P3V)(?=.*5I4)(?=.*(?:2[.]37|포켓|재도킹))","target의 공결정 선정 근거와 docking의 실제 평가 역할을 구별하고 같은 절의 구조·포켓 설명 반복은 통합"),
    ("공결정 사슬 선택 상세","target",r"(?=.*(?:272|258))(?=.*(?:chain\s*[AB]|사슬))","사슬·변이 선택 근거는 target; docking은 이미 선택한 수용체·포켓 사용만"),
    ("기준 리간드 재도킹 상세","docking",r"0[.]40759[0-9]*","실제 RMSD·설정은 docking에서 제시; target/models에는 필요성과 역할만, 결론은 검증 의미만"),
    ("GNINA 상세 실행 설정","docking",r"(?=.*exhaustiveness)(?=.*num_modes)","실제 설정 수치는 docking, models는 입력·출력·역할"),
    ("0008 rank1 예외","analogues",r"(?=.*0008)(?=.*rank[- ]?1)(?=.*(?:pose\s*2|포즈\s*2|6[.]64231))","기존 20개 선정과 후속 유사체 평가를 혼합하지 말고 0008 예외는 analogues에만 설명"),
    ("후속 도킹 건수","analogues",r"(?=.*(?:19\s*개|19\s*행))(?=.*(?:105\s*개|105\s*pose|대조\s*2|2\s*개.*대조))","generation에는 평가 범위 요약, analogues에는 실패·분모·포즈 수와 해석"),
    ("실측과 예측의 공통 한계","conclusion",r"(?=.*(?:실측|실험적|생물학적))(?=.*(?:예측|도킹|계산))(?=.*(?:아니|않|못|검증))","모델별 고유 주의는 유지하고 동일 공통 한계 반복은 통합"),
]
def explicit_instruction_locations(prose):
    """한 문단 전체가 아닌 실제 걸린 문장을 표시하여 불필요한 어미 수정 반복을 줄인다."""
    results=[]
    for slot,vs in prose.items():
        for i,v in enumerate(vs,1):
            matches=[x.strip() for x in re.split(r"(?<=[.!?。])\s+|\n+",v) if explicit_instruction_leak(x)]
            if matches:results.append({"slot":slot,"paragraph":i,"text":" ".join(matches),"matched_sentences":matches})
            elif explicit_instruction_leak(v):results.append({"slot":slot,"paragraph":i,"text":v})
    return results

def topic_repetition_candidates(prose):
    results=[]
    for topic,owner,pattern,action in TOPIC_OWNERS:
        loc=[]
        for slot,vs in prose.items():
            for i,v in enumerate(vs,1):
                if re.search(pattern,v,re.I|re.S):
                    loc.append({"slot":slot,"paragraph":i})
        if len(loc)>1 and (len({x["slot"] for x in loc})>1 or len(loc)>2 or topic=="공결정 설명 반복"):
            results.append({"topic":topic,"owner":owner,"locations":loc,"action":action,"status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
    # 같은 절의 실험 수치 묶음까지 탐지(한 문단 안의 문장별 반복 포함).
    for slot,topic,pattern,action in [
        ("models","동일 테스트 성능 상세 반복",r"(?=.*0[.]8318)(?=.*0[.]8405)","RF/GCN의 비교 수치를 한 번만 해석하고 표 2 참조. ESOL 고유 한계는 유지."),
        ("data","도킹 전 12/4/4 선정 반복",r"(?=.*12\s*개)(?=.*4\s*개)(?=.*(?:GNN|pIC50))(?=.*(?:logS|MLP))","적격 분모·골격·유사도·seed와 세 층, 무작위 대조를 한 문단에 한 번 설명."),
        ("docking","GNINA 설정 재나열",r"(?=.*exhaustiveness)(?=.*num_modes)","설정은 표 5와 방법 설명 한 번, 실패·재시도와 rank1 해석 유지."),
        ("data","편의 표본 규모 설명 반복",r"(?=.*3,?000)(?=.*(?:편의\s*표본|최초\s*계산\s*규모|물리적\s*상한))","표본 선택·제한 이유는 data에서 통합; 자원 설명은 models에서 짧게."),
    ]:
        loc=[]
        for i,v in enumerate(prose.get(slot,[]),1):
            sentences=re.split(r"(?<=[.!?。])\s+|\n+",v)
            hits=[j for j,x in enumerate(sentences,1) if re.search(pattern,x,re.I|re.S)]
            if hits or re.search(pattern,v,re.I|re.S):loc.append({"slot":slot,"paragraph":i,"sentences":hits})
        if len(loc)>1 or any(len(x["sentences"])>1 for x in loc):
            results.append({"topic":topic,"owner":slot,"locations":loc,"action":action,"status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
    dock_text=" ".join(prose.get("docking",[]))
    gen_text=" ".join(prose.get("generation",[]))
    for i,v in enumerate(prose.get("conclusion",[]),1):
        if re.search(r"0\.40759|100\s*(?:개\s*)?poses",v,re.I) and re.search(r"0\.40759|100\s*(?:개\s*)?poses",dock_text,re.I):
            results.append({"topic":"결론 도킹 검증 수치 반복","owner":"docking","locations":[{"slot":"conclusion","paragraph":i}],"action":"도킹 절의 RMSD·포즈 수 상세를 반복하지 말고 후보 선정의 의미만 남긴다.","status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
        if all(re.search(rf"(?<!\d){n}(?!\d)",v) and re.search(rf"(?<!\d){n}(?!\d)",gen_text) for n in (74,58,20,152,150)):
            results.append({"topic":"결론 생성 집계 반복","owner":"generation","locations":[{"slot":"conclusion","paragraph":i}],"action":"생성별 건수는 5.1절에 유지; 결론에는 구조 확장 및 지표 상충의 종합 판단만.","status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
    # 자동 후보 비교표의 상세 값을 한 문단에서 거의 재전사한 경우도 검토 신호이다.
    metrics=[r"pIC50",r"logS",r"\baffinity\b",r"CNN\s*pose",r"CNNaffinity",r"AMES",r"hERG",r"DILI",r"ClinTox",r"QED",r"PAINS",r"BRENK",r"LogP",r"HBD|수소결합주개",r"HBA|수소결합받개",r"Morgan"]
    dense=[{"slot":"leads","paragraph":i} for i,v in enumerate(prose.get("leads",[]),1) if sum(bool(re.search(m,v,re.I)) for m in metrics)>=7 and len(re.findall(r"(?<![\w])[-+]?\d+(?:[.]\d+)?",v))>=7]
    if dense:
        results.append({"topic":"후보 비교표 상세 수치 재나열","owner":"leads","locations":dense,"action":"표 9의 전체 수치는 보존하고 본문은 후보별 핵심 비교 방향과 선정 판단에 필요한 수치만 남긴다. 정확한 구조·선정 설명은 삭제하지 않는다.","status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
    for i,v in enumerate(prose.get("conclusion",[]),1):
        if sum(bool(re.search(p,v,re.I)) for p in [r"\bRF\b|Random Forest",r"GCN|GNN",r"MLP|ESOL",r"ADMET",r"GNINA",r"REINVENT"])>=5 and (len(re.findall(r"\d+[.]\d+",v))>=3 or sum(bool(re.search(p,v,re.I)) for p in [r"fingerprint|지문",r"그래프",r"역할|기준\s*모델",r"104\s*개|percentile",r"RMSD|0[.]40759",r"Transformer|LSTM"])>=4):
            results.append({"topic":"결론 모델별 성능 재나열","owner":"models","locations":[{"slot":"conclusion","paragraph":i}],"action":"각 모델 성능은 models와 표 2에 유지하고 결론에는 통합 판단과 실제 재학습 비교를 남긴다.","status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
    # 이전 22쪽 보고서에서 실제 반복된 역할/구조/독성 설명 위치. 자동 실패나 강제 길이 제한 아님.
    for i,v in enumerate(prose.get("conclusion",[]),1):
        roles=sum(bool(re.search(p,v,re.I)) for p in [r"\bRF\b|Random Forest",r"GCN|GNN",r"MLP|ESOL",r"ADMET",r"GNINA",r"REINVENT"])
        if roles>=5 and re.search(r"fingerprint|기술자|encoder|회귀|그래프|모델별\s*입력",v,re.I):
            results.append({"topic":"결론 모델별 입력·역할 재소개","owner":"models","locations":[{"slot":"conclusion","paragraph":i}],"action":"모델별 입력·역할은 2절에 유지. 결론의 이 문단은 종합 판단 또는 실제 재학습에 필요한 문장만 남긴다.","status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
        if len(set(re.findall(r"(?<!\d)(0001|0002|0010)(?!\d)",v)))>=2 and re.search(r"측쇄|치환|고리|ester|에스터|triazole|퓨란|furan",v,re.I):
            results.append({"topic":"결론 개별 유사체 구조 재소개","owner":"analogues","locations":[{"slot":"conclusion","paragraph":i}],"action":"세 구조 변화와 개별 지표는 5.2절에 보존. 결론은 도킹·예측 지표 상충의 종합 의미만 남긴다.","status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
    for id_ in ("0001","0002","0010"):
        loc=[{"slot":"analogues","paragraph":i} for i,v in enumerate(prose.get("analogues",[]),1) if id_ in v and len(re.findall(r"AMES|hERG|DILI|ClinTox|독성",v,re.I))>=2]
        if len(loc)>1:
            results.append({"topic":"유사체 "+id_+" 독성 비교 반복","owner":"analogues","locations":loc,"action":"해당 유사체 구조 변화와 지표 방향을 한 문단에 통합하고 중복 수치·방향 설명만 제거한다.","status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
    # 동일 절 안의 세부 구조나 후속 평가 재서술은 의미 검토 후보만 제공.
    for slot,topic,pattern,action in [
        ("analogues","유사체 0001 구조 반복",r"(?=.*0001)(?=.*트리아졸|.*triazole)","0001 구조 변화 및 지표 해석은 한 곳에 통합. 고유 지표·구조 설명 유지."),
        ("analogues","유사체 0010 구조 반복",r"(?=.*0010)(?=.*퓨란|.*furan)","0010 고리와 퓨란 연결 및 지표 상충을 한 곳에 설명. 정확한 비융합 구조 설명 유지."),
        ("generation","생성별 후속 평가 반복",r"(?=.*(?:74|58|20)\s*개)(?=.*(?:GNN|MLP))(?=.*(?:ADMET|GNINA))","각 집합의 후속 평가 범위는 표와 한 곳의 해석으로 통합. 미실시 범위는 유지."),
    ]:
        loc=[{"slot":slot,"paragraph":i} for i,v in enumerate(prose.get(slot,[]),1) if re.search(pattern,v,re.I|re.S)]
        if len(loc)>1:
            results.append({"topic":topic,"owner":slot,"locations":loc,"action":action,"status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
    summaries=[{"slot":slot,"paragraph":i,"characters":len(v)} for slot,vs in prose.items() if slot!="conclusion" for i,v in enumerate(vs,1) if re.match(r"\s*(?:요약하면|정리하면|종합하면)[,，:]?",v)]
    if summaries:
        results.append({"topic":"중간 절 별도 요약 문단","owner":"각 담당 절","locations":summaries,"action":"이미 설명한 문장만 제거하고 고유 사실·해석은 해당 절의 기존 문단에 통합. 결론의 연구 질문 답변은 유지.","status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
    # 자동 표에 이미 원본 SMILES가 있으므로 정확한 문자열도 중복 후보로만 표시.
    for i,v in enumerate(prose.get("leads",[]),1):
        if re.search(r"SMILES\s*(?:는|은|:|=)",v,re.I):
            results.append({"topic":"원본 SMILES 중복 전사","owner":"leads","locations":[{"slot":"leads","paragraph":i}],"action":"전체 SMILES는 표 8에 보존하고 본문은 구조 특징과 선정 해석만 설명한다.","status":"REVIEW_OVERLAP_NOT_AUTOMATIC_FAILURE"})
    return results

def statement_mismatches(prose):
    # 확인된 직접 비교/인용 오류만 검출. 다른 형태나 경계적 문장은 의미 검토에 맡긴다.
    rules=[
        ("leads",r"QED\s*0[.]3981\s*(?:로|은|는|가)?\s*CHEMBL7312보다\s*(?:더\s*)?높(?:다|으며|았다)","QED 방향: 266979가 더 낮고 독성 양성 예측점수는 더 높다."),
        ("generation",r"사전학습\s*RNN\s*생성\s*74개[,·\s]+BRAF\s*전이\s*학습\s*생성\s*58개와의\s*중복을\s*제외한\s*결과\s*74개","prior QC에 이후 생성한 두 집합을 소급 적용한 오류."),
        ("generation",r"RNN\s*prior는[^.!?。\n]{0,100}공식\s*원저[^.!?。\n]{0,65}SHA256[^.!?。\n]{0,100}Mol2Mol\s*prior\s*파일로\s*확인","RNN/Mol2Mol 가중치 및 해시 검증 출처 구분 오류."),
        ("data",r"2,?921,?148\s*개(?:였으나|이다|로|이며)?\s*\[9\]|(?:Lipinski\s*)?Ro5(?:\s*위반\s*수)?\s*\[14\]|Murcko\s*scaffold(?:\s*존재)?\s*\[10\]","인용 대상 확인: 프로젝트 집계 [16], Ro5 [10], Murcko [9]."),
    ]
    rules.extend([
        ("models",r"(?:RF\s*[·ㆍ/및과와\s]+(?:GCN|GNN)의\s*입력(?:값)?은)[^.!?。\n]{0,100}(?:구조\s*표현|fingerprint|그래프)[^.!?。\n]{0,80}실측\s*pIC50(?:이며|이다|이고|을\s*포함)","RF 입력은 Morgan fingerprint, GCN 입력은 분자 그래프; 실측 pIC50는 지도학습 목표값이며 변이 주석은 데이터 선별 조건이다."),
        ("data",r"도킹\s*대상\s*선정(?:은|이)[^.!?。\n]{0,50}GNN\s*[·ㆍ/,및과와\s]+MLP\s*[·ㆍ/,및과와\s]+ADMET\s*[·ㆍ/,및과와\s]+도킹\s*점수[^.!?。\n]{0,20}(?:이루어지지\s*않|사용하지\s*않)","도킹 전 20개는 GNN 활성 상위 12, MLP 용해도 상위 4, 무작위 골격 다양성 대조 4. ADMET/도킹 점수는 그 사전 선택에 쓰지 않았다."),
        ("conclusion",r"REINVENT4의\s*7\s*개\s*탐색적\s*선정\s*기준","7개 탐색적 기준은 도킹 후 다중 지표로 최종 후보를 선정하는 프로젝트 기준이지 REINVENT4 생성 규칙이 아니다."),
    ])
    rules.extend([
        ("target",r"BRAF\s*V600E\s*변이(?:는|가|의)?[^.!?。\n]{0,60}(?:전체\s*)?흑색종(?:의|에서|환자(?:의|에서)?)[^.!?。\n]{0,30}(?:약\s*)?(?:절반|50\s*%)(?:에서|에|를|가|이다|이며)", "전체 BRAF 변이와 V600E 변이의 빈도를 혼동하지 않는다. 본 연구에서 정량 발생률은 근거 범위 밖이다."),
        ("target",r"BRAF\s*(?:저해\s*)?활성(?:을|은|를)?\s*예측(?:하거나|하지)[^.!?。\n]{0,25}(?:않으며|않는다|않았다)", "GNN은 BRAF pIC50를 실제로 예측했다. 실측 활성·약효를 입증하지 않았다는 한계와 구분한다."),
        ("data",r"(?:Lipinski\s*(?:Rule\s*of\s*(?:Five|5))?\s*|Ro5\s*)위반\s*2\s*개\s*초과", "독립 라이브러리에서 Ro5 위반 2개 이상 243개 제외(허용 최대 1개)."),
        ("analogues",r"동시\s*(?:유리한|개선된|향상된)\s*두\s*지표(?:에서|의)[^.!?。\n]{0,65}CNN\s*affinity[^.!?。\n]{0,30}13\s*(?:개|행)", "CNNaffinity 상승 13행/12연결성은 성공 유사체 전체 19행 기준, affinity와 CNN pose 동시 개선은 3행."),
    ])
    rules.extend([
        ("leads",r"(?<!\d)(?:CHEMBL)?(7312|266979)\s*(?:가|이|은|는)\s*(?:CHEMBL)?\1\s*보다\s*(?:더\s*)?(?:높|낮)", "같은 후보를 자기 자신과 높고 낮게 비교할 수 없다. CHEMBL7312와 CHEMBL266979의 원본 지표 방향 대조."),
        ("analogues",r"(?:Δ\s*결합\s*에너지|(?:rank[- ]?1|최소)\s*결합\s*에너지(?:가|는|은)?\s*[+−-]?\d|결합\s*에너지\s*[+−-]\d)", "GNINA rank1/최저 affinity 및 변화량은 경험적 도킹 점수이며 실측 결합 에너지가 아니다."),
    ])
    for slot in ("generation","analogues","conclusion"):
        rules.append((slot,r"19\s*개\s*유사체\s*(?:와|및|과|\+)\s*(?:동일\s*실행(?:의)?\s*)?대조\s*2\s*개[^.!?。\n]{0,55}(?:GNINA(?:로|에)?\s*)?(?:실제\s*)?도킹(?:에\s*투입|하여|했다|하였다)[^.!?。\n]{0,40}(?:21\s*개\s*성공|준비\s*실패)", "Mol2Mol 입력은 유사체 20개+대조 2개=22개, 성공은 19+2=21, 준비 실패 1. 성공 수를 입력으로 표현하지 않는다."))
    rules.extend([
        ("models",r"양성\s*(?:예측)?점수[^.!?。\n]{0,100}감소는\s*흡수\s*(?:쪽\s*)?방향","ADMET-AI 양성 클래스의 의미는 endpoint별로 다르다. 독성 양성 점수 감소를 흡수 방향으로 해석하지 않는다."),
        ("conclusion",r"GNN\s*(?:예측\s*)?pIC50\s*동시\s*상승\s*4\s*행","동시 상승 4행은 GNN 예측 pIC50와 MLP 예측 logS가 함께 상승한 행이다. 두 지표를 모두 명시한다."),
    ])
    rules.extend([
        ("models",r"별도(?:의)?\s*생성\s*모델\s*학습(?:이나|과| 및)\s*강화\s*학습[^.!?。\n]{0,25}(?:수행|실시)하지(?:는)?\s*않","RNN TL의 실제 가중치 학습을 부정하지 않는다. 별도 Transformer 학습·강화학습은 미실시."),
        ("models",r"(?:노트북|16\s*GB)[^.!?。\n]{0,55}(?:환경)?에서는?\s*(?:실행되지\s*않는다|실행할\s*수\s*없다)","실제 GNINA 실행은 호스팅 GPU; 로컬 미실행과 실행 불가능은 다르다."),
        ("generation",r"(?:기존|전체)\s*BRAF\s*(?:strict\s*|개발\s*)?469\s*개\s*(?:및|와|과)[^.!?。\n]{0,50}(?:중복\s*제외|중복을\s*제외)","prior/TL은 기존 BRAF 측정 스냅샷 전체와 독립 1200개를 제외. Mol2Mol의 469 기준과 구분."),
        ("data",r"(?:모든|전\s*세계(?:에서)?)\s*[^.!?。\n]{0,35}BRAF[^.!?。\n]{0,30}(?:측정된\s*적이\s*없|미측정임을\s*확인)","기존 BRAF 제외 스냅샷과의 비중복은 전 세계 미측정의 증명이 아니다."),
    ])
    rules.extend([
        ("data",r"BRAF\s*parent\s*화합물\s*CHEMBL5145","CHEMBL5145는 화합물이 아닌 BRAF parent 표적 ID."),
        ("data",r"(?:Murcko\s*)?scaffold\s*다양성\s*상위\s*4\s*개|골격\s*다양성\s*상위\s*4\s*개","4개는 골격 다양성을 고려한 무작위 대조군(pilot_manifest), 상위 점수군이 아님."),
        ("analogues",r"19\s*개\s*연결성\s*기준|연결성\s*기준\s*19\s*개","성공 19행은 17개 연결성; 전체 20행은 18개 연결성."),
        ("docking",r"(?:화합물|후보|분자)당\s*rank[- ]?1\s*(?:포즈|poses?)?\s*(?:는\s*)?20\s*개","화합물당 rank1 1개, 합계 20개."),
        ("analogues",r"(?:affinity|친화도)\s*(?:와|과|및|·)\s*CNN\s*pose(?:\s*(?:score|점수))?\s*(?:가|는|이)?\s*(?:모두\s*|함께\s*|동시에\s*)?(?:가장\s*크게|최대(?:로)?)\s*(?:개선|상승|증가)(?![^.!?。\n]{0,15}(?:아니|않|못))","affinity 최대 개선 0010과 CNN pose 최대 상승 0002는 서로 다르다(성공 19행)."),
        ("analogues",r"실제\s*최소\s*(?:결합\s*)?에너지(?:의\s*차이|를\s*(?:보여|반영|의미)|이다|이며|로\s*나타)","0008 pose2의 최저 affinity는 GNINA 계산 점수이지 실측 결합 에너지가 아니다."),
        ("generation",r"held[- ]?out\s*test\s*45[^.!?。\n]{0,55}(?:로|에서)\s*(?:전이\s*학습|TL)[^.!?。\n]{0,45}(?:최종\s*)?평가(?:를\s*)?(?:수행|실시|완료)","TL의 held-out test45는 가중치 학습과 validation에서 제외된 집합이다. 별도 TL 최종평가 수행 근거 없음."),
        ("conclusion",r"높은\s*QED와\s*낮은\s*ADMET\s*예측\s*점수","낮은 방향이 유리한 것은 네 독성 양성 예측점수이며 ADMET 전체가 아님."),
    ])
    for slot in ("models","conclusion"):
        rules.append((slot,r"469\s*개(?:의)?\s*BRAF[^.!?。\n]{0,40}(?:구조|자료|데이터)(?:에서|로|를\s*이용해|를\s*사용해)[^.!?。\n]{0,60}(?:RF|Random\s*Forest)\s*[·ㆍ/,및과와\s]+(?:GCN|GNN)\s*[·ㆍ/,및과와\s]+(?:ESOL\s*)?MLP(?:를|까지|도)\s*(?:학습|훈련|재학습)","BRAF 469개 개발 구조는 RF/GCN용; ESOL MLP는 별도 용해도 자료 1116개에서 학습/평가."))
    rules.extend([
        ("data",r"독립\s*스크리닝\s*대상(?:의|은)\s*(?:parent\s*)?표적\s*ID는\s*CHEMBL5145","CHEMBL5145는 BRAF 활성 개발 자료의 parent 표적 ID; 독립 라이브러리 1200개에는 그 표적 활성값을 부여하지 않았다."),
        ("analogues",r"(?:모든|세)\s*(?:사례|유사체)(?:에서|의)?\s*활성[·ㆍ/및과와\s]*용해도\s*예측\s*방향이\s*도킹\s*방향과\s*일치하지\s*않","0001의 logS는 상승; 세 유사체의 pIC50는 감소. 도킹 개선이 모든 다른 지표의 일관된 개선을 뜻하지 않음."),
    ])
    rules.extend([
        ("leads",r"(?:별도(?:의)?\s*케톤|메틸\s*에스터|에터\s*작용기)[^.!?。\n]{0,60}(?<!탄소–탄소\s)(?<!탄소-탄소\s)(?<!C=C\s)이중결합도\s*없다","CHEMBL7312에는 C=C가 없지만 에스터 C=O가 있음. 모든 이중결합이 없다는 표현은 틀림."),
        ("analogues",r"(?:각각|모두)\s*다른\s*(?:출발\s*구조|seed)(?:에서|로부터)\s*유래","0001과 0010은 CHEMBL7312, 0002는 CHEMBL266979에서 생성됨. 세 유사체의 seed는 2종."),
        ("generation",r"연결성\s*기준\s*150\s*개[^.!?。\n]{0,45}(?:은|는|로)\s*[^.!?。\n]{0,35}(?:74|단순\s*합)[^.!?。\n]{0,40}일치","152만 세 입체표기 집계 합과 일치; 연결성 150은 별도 중복 집계."),
    ])
    rules.extend([
        ("conclusion",r"최신\s*독립\s*검산(?:은|에서)[^.!?。\n]{0,90}Solar\s*작성\s*전\s*검사[^.!?。\n]{0,90}111\s*(?:개|건)[^.!?。\n]{0,30}통과","111건은 저장된 파생 근거 검산. 별도 pre-Solar 검사와 혼합하지 않음."),
        ("generation",r"연결성\s*기준\s*150\s*개(?:이다|였다|로\s*집계되었다)\s*[.。]\s*이는(?![^.!?。\n]{0,55}입체표기)[^.!?。\n]{0,100}(?:74\s*(?:개)?\s*\+|단순\s*합)[^.!?。\n]{0,80}(?:합|일치)","152만 입체표기 집계의 합. 150은 연결성 기준 중복 제거 후 집계; 지시어의 대상을 명시."),
    ])
    rules.extend([
        ("models",r"원자\s*특징(?:과|및|·)\s*결합\s*특징(?:으로\s*구성(?:된다|되며|되어|되었)|을\s*입력으로\s*사용(?:한다|하며|했다|하였다)|\s*벡터를\s*입력)|(?:결합\s*(?:종류|차수|특징)\s*벡터|edge_attr)[^!?\n]{0,40}(?:입력으로\s*사용|직접\s*입력|입력하였다)","실제 GCN notebook은 7개 원자 특징과 edge_index 연결만 사용; 별도 결합 특징 벡터 없음."),
        ("models",r"임상\s*검증(?:이나|과|및)\s*생성물의\s*(?:신규\s*)?도킹(?:을|은)?\s*수행하지\s*않|(?:모든|세)\s*생성\s*(?:실험|집합|결과|물)[^!?\n]{0,50}(?:신규\s*도킹|GNINA\s*도킹)[^!?\n]{0,20}(?:미실시|수행하지\s*않|실시하지\s*않)","prior/TL은 GNINA 미실시지만 Mol2Mol 22 입력에서 21 성공. 전체 생성물 미도킹이 아님."),
        ("generation",r"성공(?:하는|한)\s*19\s*개\s*유사체[^!?\n]{0,60}(?:대조\s*2\s*개|2\s*개[^!?\n]{0,12}대조)[^!?\n]{0,30}(?:도킹에\s*투입|입력)","Mol2Mol 도킹 입력은 20 유사체+2 대조; 19는 성공 유사체 수."),
        ("analogues",r"(?:서로\s*)?(?:통계적으로\s*)?독립적(?:인|으로)\s*(?:신호|지표|나타날)[^!?\n]{0,30}(?:보여|입증|증명|확인)","교집합 0은 동시 개선 불일치이며 통계적 독립성을 검증한 것이 아님."),
        ("conclusion",r"(?:서로\s*)?(?:통계적으로\s*)?독립적(?:인|으로)\s*(?:신호|지표|나타날)[^!?\n]{0,30}(?:보여|입증|증명|확인)","교집합 0만으로 통계적 독립을 단정하지 않는다."),
    ])
    for slot in ("models","generation"):
        rules.append((slot,r"서로\s*다른\s*목적과\s*아키텍처를\s*가진\s*(?:세|3개)\s*생성\s*실험|(?:세|3개)\s*생성\s*실험[^.!?。\n]{0,55}(?:이들은\s*)?목적과\s*아키텍처가\s*서로\s*다르다","prior/TL 동일 RNN, Mol2Mol Transformer: 세 실험, 두 아키텍처 계열."))
    for slot in ("data","conclusion"):
        rules.append((slot,r"(?:GNN|pIC50)[^!?\n]{0,40}12\s*개[^!?\n]{0,25}(?:그\s*중|중에서|내에서)[^!?\n]{0,50}(?:logS|MLP|용해도)[^!?\n]{0,25}4\s*개","12개 GNN 군과 추가 4개 용해도 군은 분리된 선정층."))
        rules.append((slot,r"2,?921,?148\s*(?:개|건|행)?\s*(?:의\s*)?(?:활성\s*(?:레코드|데이터|행|기록)|activity\s*records?)","API 전체 수는 분자 레코드이지 활성 레코드가 아님."))
    for slot in ("docking","analogues","conclusion"):
        rules.append((slot,r"rank[- ]?1\s*(?:affinity|친화도)(?:는|란|가|은)?\s*(?:각\s*분자별\s*)?(?:최소|최저|가장\s*낮은)\s*(?:경험적\s*)?(?:affinity|친화도|결합\s*에너지)[^!?\n]{0,35}(?:점수|이다|이며|의미)(?![^!?\n]{0,20}(?:아니|않))","rank1은 CNN pose 순위의 affinity, 최소 affinity일 필요 없음."))
    rules.append(("analogues",r"(?:전체|총)\s*21\s*(?:개|건|행)(?:의)?\s*(?:입력|도킹\s*입력)|(?:전체|총)\s*(?:도킹\s*)?입력(?:은|이|으로)?\s*21\s*(?:개|건|행)","입력 22, 성공 21."))
    findings=[]
    for slot,pattern,fact in rules:
        for i,v in enumerate(prose.get(slot,[]),1):
            if slot=="generation" and "prior/TL은 기존" in fact and re.search(r"Mol2Mol|조건부\s*생성",v,re.I):
                # Mol2Mol 실제 QC의 469 기준은 정상. 혼합 문단은 별도 의미 검토에 남긴다.
                continue
            if re.search(pattern,v,re.I):
                findings.append({"slot":slot,"paragraph":i,"facts":fact})
    for slot,vs in prose.items():
        for i,v in enumerate(vs,1):
            for sentence in re.split(r"(?<=[.!?。])\s+|\n+",v):
                if slot=="target" and re.search(r"272|258",sentence) and "[12]" in sentence and not re.search(r"\[(?:13|16)\]",sentence):
                    findings.append({"slot":slot,"paragraph":i,"facts":"사슬 잔기 수의 출처는 PDB [13] 및 프로젝트 구조 감사 [16]; UniProt [12] 단독 인용은 부적절."})
                if slot=="data" and re.search(r"3,?528|2,?755",sentence) and "[10]" in sentence and "[16]" not in sentence:
                    findings.append({"slot":slot,"paragraph":i,"facts":"초기 완화 자료 집계의 출처 [16]; Lipinski [10]은 Ro5의 근거."})
    # 구조 입력과 실측 활성 목표값을 명시적으로 동일한 입력이라고 서술한 경우.
    for slot in ("data","models","conclusion"):
        for i,v in enumerate(prose.get(slot,[]),1):
            for sentence in re.split(r"(?<=[.!?。])\s+|\n+",v):
                if re.search(r"(?:모델\s*입력(?:값)?은|입력\s*특징은)[^.!?。\n]{0,150}(?:구조|그래프|fingerprint)[^.!?。\n]{0,60}(?:와|과|및)[^.!?。\n]{0,80}실측\s*(?:활성값|pIC50)(?:이다|이다\s|을\s*포함)",sentence,re.I):
                    findings.append({"slot":slot,"paragraph":i,"facts":"RF/GCN 입력은 분자 구조 표현이고 실측 pIC50는 지도학습 목표값, 변이 주석은 선별 조건이다."})
    for i,v in enumerate(prose.get("leads",[]),1):
        # Scope to the named molecule or an unambiguous continuation of its paragraph.
        chunks=re.split(r"(?=CHEMBL(?:7312|266979)(?!\d))",v,flags=re.I)
        for chunk in chunks:
            if not re.match(r"CHEMBL7312(?!\d)",chunk,re.I):continue
            if re.search(r"(?<!메틸\s)(?<!methyl\s)(?:에스터|ester)\s*(?:(?:나|이나|와|과|및|또는|[,·])\s*(?:아마이드|아미드|amide|케톤|ketone|에터|ether)\s*){0,4}(?:를|을|은|는|가|이)?\s*(?:포함하지\s*않|존재하지\s*않|없다)",chunk,re.I):
                findings.append({"slot":"leads","paragraph":i,"facts":"CHEMBL7312에는 카복실산 에스터가 존재한다. 메틸 에스터·케톤·별도 에터 없음과 혼동하지 않는다."})
    return findings

def linked_fact_issues(prose,b):
    """원본 수치와 인접한 명시적 항목/문헌 연결만 차단. 표 수치 재전사는 요구하지 않는다."""
    issues=[]
    fc=b.get("method_evidence",{}).get("filter_counts",{})
    labels={"not_small_molecule":r"비소분자|비[\s-]*소분자","invalid_or_multicomponent_or_nonorganic":r"구조\s*문제|유효하지\s*않은\s*구조|복합\s*구조","known_braf_tested_exclusion":r"(?:기존\s*)?BRAF\s*(?:측정\s*(?:구조|화합물)\s*)?중복","ro5_gt_1":r"Ro5\s*위반(?:\s*2개\s*이상|\s*1개\s*초과)?","acyclic_without_murcko_scaffold":r"빈\s*(?:Murcko\s*)?골격"}
    for i,v in enumerate(prose.get("data",[]),1):
        for key,label in labels.items():
            if key not in fc:continue
            for m in re.finditer(r"(?:"+label+r")\s*(?:[:=：]|는|은|이|가)?\s*(\d{1,3})\s*(?:개|건|행)(?!\d|\s*(?:이상|초과|이하|미만))",v,re.I):
                if int(m[1])!=fc[key]:
                    issues.append({"slot":"data","paragraph":i,"facts":f"제외 항목 원본 대응 오류: {m.group()} → {fc[key]} (library_manifest.json). 표 4의 값을 재전사하지 않고 필터 목적을 설명해도 된다."})
        stages=b.get("method_evidence",{}).get("library_stages",{})
        if stages:
            eligible=f"{stages['eligible']:,}".replace(", ",",")
            pat=re.escape(eligible).replace(",",",?")
            # 실제 제외 사유가 적격에서 다시 차감된 경우만 오류. 정렬에 의한 1200 선택은 정상.
            for sentence in re.split(r"(?<=[.!?。])\s+|\n+",v):
                if re.search(r"(?:적격\s*)?"+pat+r"\s*(?:개|건|행)(?:의\s*(?:분자|구조))?\s*(?:에서|중)[^.!?。\n]{0,150}(?:비소분자|BRAF\s*중복|구조\s*문제|빈\s*골격|Ro5\s*위반\s*2개\s*이상)[^.!?。\n]{0,150}(?:제외|탈락|제거)",sentence,re.I):
                    issues.append({"slot":"data","paragraph":i,"facts":f"제외 순서 오류: 최초 {stages['collected']}에서 다섯 제외 사유 {sum(fc.values())}건을 차감하여 적격 {stages['eligible']}를 얻고, 이후 정렬/골격 정원/상한으로 {stages['final']} 선택.","action":"2,541개가 제외 전이 아니라 제외 후임을 고친다(표 4 및 library_manifest.json)."})
        if re.search(r"binding\s*assay[^.!?。\n]{0,450}(?:조건|기준|필터)[^.!?。\n]{0,35}적용(?:하여|해)\s*IC50\s*11,?017\s*행",v,re.I):
            issues.append({"slot":"data","paragraph":i,"facts":"IC50 11,017행은 endpoint 선별 직후. binding/confidence/구조/변이 필터는 이후 strict 499행을 확보한 단계."})
    for slot in ("models","generation","docking"):
        for i,v in enumerate(prose.get(slot,[]),1):
            for sentence in re.split(r"(?<=[.!?。])\s+|\n+",v):
                refs={int(n) for n in re.findall(r"\[(\d+)\]",sentence)}
                if not refs:continue
                model_patterns=[(r"ADMET-AI",6),(r"GNINA",7),(r"REINVENT4|Loeffler",8)]
                mentioned={num for pat,num in model_patterns if re.search(pat,sentence,re.I)}
                if len(mentioned)!=1:continue
                expected=next(iter(mentioned))
                # 방법 원저/모델 정의 문맥에 한정. 실험 결과에 [16]만 붙는 것은 정상.
                if not re.search(r"발표|프레임워크|도구|플랫폼|모델이다|버전|원저|v\d",sentence,re.I):continue
                wrong=refs&({6,7,8,9}-{expected})
                # [9] Murcko는 실제 골격 관련 주장에서는 올바른 출처다.
                if re.search(r"Murcko|골격|scaffold",sentence,re.I):wrong.discard(9)
                if wrong:issues.append({"slot":slot,"paragraph":i,"facts":f"모델 원저 연결 오류: [{expected}]가 해당 모델 원저이며 {sorted(wrong)}는 다른 방법/모델의 출처. 실험 기록은 [16]."})
    for i,v in enumerate(prose.get("analogues",[]),1):
        if re.search(r"7\s*원소\s*탄산\s*고리|비방향족\s*7\s*원자\s*탄산\s*고리",v):
            issues.append({"slot":"analogues","paragraph":i,"facts":"0010은 비방향족 7원자 탄소 고리(탄소환)이며 탄산고리가 아님. 독립 퓨란 연결 구조는 유지."})
    ex=b.get("method_evidence",{}).get("rank1_extrema")
    if ex:
        for i,v in enumerate(prose.get("analogues",[]),1):
            for sentence in re.split(r"(?<=[.!?。])\s+|\n+",v):
                # A single ID, explicit local superlative and no negation/comparison ambiguity.
                ids=set(re.findall(r"M2M_CHEMBL\d+_\d+",sentence,re.I))
                if len(ids)!=1:continue
                if re.search(r"아니|않|못|제외|다른|반면",sentence):continue
                for key,metric in (("affinity",r"affinity|친화도"),("cnn_pose",r"CNN\s*pose|CNN\s*포즈")):
                    if re.search(r"(?:"+metric+r")[^.!?。\n]{0,24}(?:가장\s*큰|가장\s*크게|최대|최고)[^.!?。\n]{0,16}(?:개선|상승|증가)",sentence,re.I) and next(iter(ids)).upper()!=ex[key]["id"].upper():
                        issues.append({"slot":"analogues","paragraph":i,"facts":f"최대 {key} 개선의 실제 ID는 {ex[key]['id']} (동일 실행 성공 {ex['n']}행)."})
    return issues

def method_coverage_issues(prose,b):
    m=b.get("method_evidence")
    if not m:return []
    issues=[]
    data=" ".join(prose.get("data",[])); models=" ".join(prose.get("models",[])); gen=" ".join(prose.get("generation",[]))
    if not (re.search(r"정렬|오름차순|순서",data) and re.search(r"Ro5|Lipinski",data,re.I) and re.search(r"ChEMBL\s*(?:ID|식별자|번호)",data,re.I) and re.search(r"(?:골격|scaffold)(?:당|별|마다)[^.!?。\n]{0,30}(?:2\s*개|두\s*개|2\s*분자)",data,re.I)):
        issues.append({"slot":"data","facts":"독립 2,541→1,200 선정 규칙: Ro5 위반 수 및 ChEMBL ID 문자열 정렬, 골격별 최대 2개. 표의 수치 전부 반복 불필요."})
    if not any(re.search(r"ESOL|용해도|logS",v,re.I) and re.search(r"분포\s*(?:이동|차이|변화)|영역\s*(?:밖|외|차이)|외삽|domain\s*shift|out.of.domain",v,re.I) for v in prose.get("models",[])):
        issues.append({"slot":"models","facts":"ESOL 용해도 자료에서 BRAF 후보에 적용할 때의 분포 이동/외삽 한계 및 개별 오차 미검증."})
    if not re.search(r"(?<![\d.])"+re.escape(m["reinvent_version"].lstrip("v"))+r"(?![\d.])",gen,re.I):
        issues.append({"slot":"generation","facts":"REINVENT4 실제 버전 "+m["reinvent_version"]+" 누락."})
    ms=m["mol_sampling"]
    if not (re.search(r"다항\s*분포|multinomial",gen,re.I) and re.search(r"(?:온도|temperature)\s*(?:는|=|:)?\s*1(?:[.]0)?(?![\d.])",gen,re.I) and re.search(r"SMILES[^.!?。\n]{0,30}(?:무작위|랜덤|randomiz)|(?:무작위|랜덤|randomiz)[^.!?。\n]{0,30}SMILES|randomize_smiles",gen,re.I)):
        issues.append({"slot":"generation","facts":f"Mol2Mol 실제 설정: {ms['sample_strategy']} 다항분포, temperature {ms['temperature']}, 입력 SMILES 무작위화 {ms['randomize_smiles']} (actual_mol2mol_sampling.toml)."})
    return issues

def source_scope_coverage_issues(prose,b):
    issues=[]
    m=b.get("method_evidence",{})
    scope=m.get("admet_scope")
    if scope:
        n1=str(scope["development"]); n2=str(scope["independent"])
        # 숫자는 ADMET 문장/문단에서 두 집합과 연결되어야 함. 천 단위 쉼표 허용.
        if not any(re.search(r"ADMET",v,re.I) and re.search(r"(?<!\d)"+n1+r"(?!\d)",v) and re.search(r"(?<!\d)"+n2[:-3]+r",?"+n2[-3:]+r"(?!\d)",v) and re.search(r"개발|학습\s*자료|strict|BRAF",v,re.I) and re.search(r"독립|라이브러리|스크리닝",v,re.I) for v in prose.get("models",[])):
            issues.append({"slot":"models","facts":f"ADMET-AI의 실제 개발 {n1}개와 독립 {n2}개 추론 범위 누락. 두 데이터 집합을 모델 정의와 함께 간략히 기재."})
    core=b.get("core_coverage",{})
    host_gap=r"(?:(?!REINVENT|GNINA|GCN|GNN|Mol2Mol)[^!?\n]){0,100}"
    if scope and not any(re.search(r"ADMET"+host_gap+r"GitHub"+host_gap+r"CPU|GitHub"+host_gap+r"CPU"+host_gap+r"ADMET",v,re.I) for v in prose.get("models",[])):
        issues.append({"slot":"models","facts":"ADMET-AI 실제 추론 환경 GitHub Actions 호스팅 CPU를 GCN/Colab 및 GNINA GPU와 구분."})
    stages={"prior":core.get("prior_seed"),"tl":core.get("tl_seed"),"mol":core.get("mol2mol_seed")}
    stages={k:v for k,v in stages.items() if v is not None}
    seen={k:set() for k in stages}
    seed_pattern=r"(?:(?<![A-Za-z])seed(?![A-Za-z])|난수\s*(?:시드|seed)?|시드)\s*(?:는|은|을|=|:)?\s*(\d+)(?!\d|\.\d)|(?<![\d.])(\d+)\s*(?:의\s*)?(?:난수\s*)?(?:seed|시드)\b"
    for paragraph in prose.get("generation",[]):
        previous=set()
        for sentence in re.split(r"(?<=[.!?。])\s+|[;；]\s*|\n+",paragraph):
            mol=bool(re.search(r"Mol2Mol",sentence,re.I))
            tl=bool(re.search(r"전이\s*학습|(?<![A-Za-z])TL(?![A-Za-z])|train[- ]only|에폭|epochs?|batch|배치",sentence,re.I))
            prior=bool(re.search(r"(?<![A-Za-z])prior(?![A-Za-z])|사전\s*학습\s*(?:RNN|생성)|비조건부\s*(?:샘플링|생성)",sentence,re.I))
            # A prior weight mentioned in TL or Mol2Mol is not a prior sampling event.
            named=({"mol"} if mol else set())|({"tl"} if tl else set())
            if prior and not named:named.add("prior")
            common=bool(re.search(r"공통|모두|각각|동일(?:한\s*난수|한\s*seed|하게)|같은\s*(?:난수|seed|시드)",sentence,re.I))
            explicit_prior_sampling=bool(re.search(r"prior\s*(?:의\s*)?(?:샘플링|sampling|비조건부\s*생성)|비조건부\s*(?:RNN\s*)?(?:샘플링|생성)|prior\s*(?:와|과|및|·|,)",sentence,re.I))
            if common and re.search(r"(?:세|3\s*개)\s*(?:생성\s*)?실험",sentence):
                named=set(stages)
            elif common and (tl or mol) and explicit_prior_sampling:
                named.add("prior")
            elif len(named)>1 and not common:
                # Multiple stages without an explicit common RNG statement need separate attribution.
                named=set()
            if named:previous=named
            elif not (prior or tl or mol):named=previous
            for match in re.finditer(seed_pattern,sentence,re.I):
                value=int(match.group(1) or match.group(2))
                for stage in named&set(stages):seen[stage].add(value)
    for stage,value in stages.items():
        if seen[stage]!={value}:
            issues.append({"slot":"generation","facts":f"{stage} 실제 난수 seed {value}: 단계별 명시 누락 또는 원본과 다른 수치 {sorted(seen[stage])}. 같은 문장에 실험명과 난수 설정을 연결하거나 세 실험의 공통값임을 명시."})
    if core.get("audit_total") and not any("[16]" in v and re.search(r"검산|재\s*학습",v) for v in prose.get("conclusion",[])):
        issues.append({"slot":"conclusion","facts":"실제 재학습 및 독립 검산 결과의 프로젝트 원본 [16]을 해당 근거 문단에 연결."})
    return issues

def core_coverage_issues(prose,b):
    """핵심 사실의 명시적 누락을 확인한다. 표현의 다양성은 허용하고 의미는 별도 검토."""
    core=b.get("core_coverage")
    if not core:return []
    issues=[]
    target=" ".join(prose.get("target",[]))
    if not re.search(r"(?:획득|치료|약물|억제제|표적)[^.!?。]{0,65}내성|내성[^.!?。]{0,50}(?:획득|발생|문제|한계|RTK|NRAS|N-RAS)",target,re.I):
        issues.append({"slot":"target","facts":"기존 BRAF 표적 치료의 내성 연구 [2] 및 새 구조 탐색 필요성 누락. 내성 극복 입증 아님."})
    def near_count(slot,number,label):
        # 문장 내 숫자와 해당 지표를 가까이 연결; 숫자 앞뒤 모두 허용.
        pat=r"(?<![\d.])"+str(number)+r"\s*(?:개|건|행|종)?(?![\d.])"
        return any(any(abs(n.start()-m.start())<=45 for n in re.finditer(pat,v) for m in re.finditer(label,v,re.I)) for v in prose.get(slot,[]))
    for key,label in (("assays",r"assay|측정\s*(?:시험|실험)|시험\s*종류"),("documents",r"문헌|논문|documents?")):
        if not near_count("data",core[key],label):
            issues.append({"slot":"data","facts":f"strict 자료의 {key} {core[key]}개와 측정 조건 이질성의 관계를 표 4와 함께 설명."})
    for key,label in (("prediction_up",r"pIC50|활성\s*예측"),("solubility_up",r"logS|용해도\s*예측")):
        if not near_count("analogues",core[key],label):
            issues.append({"slot":"analogues","facts":f"전체 생성 20행 중 {key} {core[key]}행의 자기 seed 대비 상승 개수 누락. 동시 상승 4행과 도킹 성공19행 구분."})
    return issues

def protected_interpretation_issues(prose,b):
    """압축 시 사라지기 쉬운 핵심 해석만 검사. 문장 형식과 글자 수는 자유."""
    issues=[]
    methods=b.get("method_evidence",{})
    paragraphs=prose.get("analogues",[])
    ex=methods.get("rank1_extrema")
    if ex:
        # 문장/절의 연결을 평가할 단서. 두 최대값을 한 문장 또는 각각 서술할 수 있다.
        # 전체 ID와 보고서 내 명확한 축약 ID를 허용한다.
        for key,metric in (("affinity",r"affinity|친화도"),("cnn_pose",r"CNN\s*pose|CNN\s*포즈")):
            expected=ex[key]["id"]
            short=expected.rsplit("_",1)[-1]
            label=r"(?<!\d)"+re.escape(short)+r"(?!\d)"
            maximum=r"가장|최대|최고|최(?:저|대)값|제일"
            if not any(re.search(label,v) and re.search(metric,v,re.I) and re.search(maximum,v) for v in paragraphs):
                issues.append({"slot":"analogues","facts":f"전체 성공 {ex['n']}행의 {key} 최대 개선 ID {expected} 누락. 두 지표의 최대 개선 유사체는 각각 다름; 개별 사례 또는 통합 문장으로 설명."})
    if ex:
        for i,v in enumerate(paragraphs,1):
            if re.search(r"(?:세|3\s*개)\s*(?:유사체|사례|화합물)\s*중",v) and re.search(r"(?:가장|최대|최고|제일)",v) and re.search(r"affinity|CNN\s*pose|친화도",v,re.I):
                if not re.search(rf"(?<!\d){ex['n']}\s*(?:개|행)",v):
                    issues.append({"slot":"analogues","paragraph":i,"facts":f"최대 개선은 세 사례가 아니라 전체 도킹 성공 {ex['n']}행에 대해 검산된 결과. 해당 분모와 연결."})
    mae=methods.get("gnn_test_mae")
    if mae is not None:
        # Adjacent paragraphs permit range and interpretation to be separated.
        windows=[" ".join(paragraphs[i:i+2]) for i in range(len(paragraphs))]
        def valid(v):
            if not re.search(r"MAE|평균\s*절대\s*오차",v,re.I):return False
            nums=re.findall(r"(?<![\d.])0[.]\d{2,}(?!\d)",v)
            if not any(abs(float(t)-mae)<=0.5*10**(-len(t.split(".")[1]))+1e-12 for t in nums):return False
            if not re.search(r"pIC50|활성",v,re.I):return False
            # Scientific meaning, not exact phrase: small difference vs average error plus non-proof.
            relative=re.search(r"소폭|작은|작다|작은\s*폭|훨씬\s*작|[못미]치|비교|대비|보다\s*(?:작|낮|적)|오차\s*(?:규모|수준|범위)",v,re.I)
            caution=re.search(r"(?:실측|실제|실험적|유의성|신뢰구간|개별)[^.!?。\n]{0,80}(?:아니|않|없|못|미확인|별개|제한)|(?:단정|입증|증명|확정|보장|검증)[^.!?。\n]{0,25}(?:않|못|없)|한계|불확실",v,re.I)
            return bool(relative and caution)
        if not any(valid(v) for v in windows):
            issues.append({"slot":"analogues","facts":f"동시 상승 ΔpIC50 범위의 해석 누락: GNN test MAE {mae:.4f}는 평균 절대오차의 참고 규모이며 소폭 상승은 실제 활성 개선의 증거가 아님. MAE는 개별 오차 또는 유의성 판정 기준이 아니다. 해당 범위와 연결해 간결히 설명."})
    return issues

def restored_result_coverage(prose,b):
    """Targeted source-linked omissions, not exact sentence matching."""
    r=b.get("result_links",{})
    if not r: return []
    issues=[]
    def fail(slot,facts): issues.append({"slot":slot,"facts":facts})
    def approx(text,val):
        return any(abs(float(t)-val)<=0.5*10**(-len(t.split(".")[1]))+1e-12 for t in re.findall(r"(?<![\d.])[+\-−]?\d+\.\d{2,}(?!\d)",text.replace("−","-")))
    ex=r["affinity_example"]
    if not any(ex["id"] in v and approx(v,ex["affinity_kcal_mol"]) and approx(v,ex["cnn_pose_score"]) for v in prose.get("docking",[])):
        fail("docking",f"단일 점수 선정의 반례 {ex['id']}: affinity {ex['affinity_kcal_mol']:.5f}, CNN pose {ex['cnn_pose_score']:.4f}.")
    text=" ".join(prose.get("analogues",[]))
    metric=r"(?<!CNN)(?<!CNN\s)\baffinity\b|CNN\s*affinity|CNN\s*pose|친화도"
    for key,pattern in (("rank1_affinity_more_negative",r"(?<!CNN)(?<!CNN\s)\baffinity\b|친화도"),("rank1_CNNaffinity_higher",r"CNN\s*affinity")):
        counts=r["rank1_counts"][key]
        # Only local metric context; numbers elsewhere in the paragraph cannot substitute.
        chunks=[re.split(metric,text[m.end():m.end()+90],maxsplit=1,flags=re.I)[0].split(". ")[0] for m in re.finditer(pattern,text,re.I)]
        if not any(re.search(rf"(?<!\d){counts['record_count']}\s*(?:행|개|건)",v) and re.search(rf"(?<!\d){counts['connectivity_count']}\s*(?:개|종|건)|(?:연결성|connectivit)[^.!?]{{0,15}}(?<!\d){counts['connectivity_count']}(?!\d)",v,re.I) for v in chunks):
            fail("analogues",f"{key}: {counts['record_count']}행/{counts['connectivity_count']}개 연결성 원본 집계 누락.")
    # Each control's actual score pair is tied to its ID within the paragraph.
    for id,values in r["seed_scores"].items():
        chunks=[re.split(r"CHEMBL\d+",v[m.end():m.end()+160],maxsplit=1)[0] for v in prose.get("analogues",[]) for m in re.finditer(id,v) if not v[max(0,m.start()-4):m.start()]=="M2M_"]
        if not any(all(approx(v,x) for x in values.values()) for v in chunks):
            fail("analogues",f"동일 실행 자기 seed 대조 {id}: affinity {values['rank1_affinity_kcal_mol']:.5f}, CNN pose {values['rank1_cnn_pose_score']:.4f}.")
    if not any(re.search(r"BRAF",v,re.I) and re.search(r"RF|GCN|GNN",v,re.I) and re.search(r"ESOL",v,re.I) and re.search(r"별도|독립|구별|다른|용해도",v) for v in prose.get("conclusion",[])):
        fail("conclusion","RF/GCN의 BRAF 활성 학습과 별도 ESOL MLP 용해도 학습 차이를 간결히 명시.")
    return issues

def detail_coverage_issues(prose,b):
    ids=b.get("source_identifiers",{})
    issues=core_coverage_issues(prose,b)+method_coverage_issues(prose,b)+source_scope_coverage_issues(prose,b)+protected_interpretation_issues(prose,b)
    for slot,key in (("target","uniprot"),("generation","rnn_prior"),("generation","mol2mol_prior")):
        value=ids.get(key)
        if value and value.lower() not in " ".join(prose.get(slot,[])).lower():
            issues.append({"slot":slot,"facts":"필수 원본 식별자 누락: "+value})
    if ids:
        # Shared prior/TL QC statements accepted; do not require a particular sentence form.
        scopes=[v for v in prose.get("generation",[]) if re.search(r"전이\s*학습|(?<![A-Za-z])TL(?![A-Za-z])",v,re.I) and re.search(r"BRAF",v,re.I) and re.search(r"1,?200",v) and re.search(r"스냅샷|측정|기존\s*BRAF",v,re.I) and re.search(r"중복|제외",v)]
        if not scopes:
            issues.append({"slot":"generation","facts":"TL의 기존 BRAF 측정 스냅샷 전체 및 독립 1,200개 중복 제외 범위 누락."})
    if ids:
        generation=" ".join(prose.get("generation",[]))
        if not re.search(r"(?:해시|SHA[- ]?256|체크섬|checksum)",generation,re.I) or not re.search(r"검증|확인|대조|일치",generation):
            issues.append({"slot":"generation","facts":"두 공식 prior 가중치의 별도 원본 무결성(해시) 검증 근거 누락. 전체 해시 문자열은 불필요."})
    ranges=b.get("analogue_prediction_ranges",{})
    analogue_text=" ".join(prose.get("analogues",[]))
    if ranges:
        # 원본의 범위 양 끝; 정상 반올림을 허용하고 과학적 의미는 별도 검토.
        tokens=re.findall(r"(?<![\d.])0\.\d{2,}(?!\d)",analogue_text)
        for key,values in ranges.items():
            missing=[value for value in values if not any(abs(float(t)-value)<=0.5*10**(-len(t.split(".")[1]))+1e-12 for t in tokens)]
            if missing:
                issues.append({"slot":"analogues","facts":f"동시 예측 상승 4행의 {key} 실제 범위 누락: {values[0]:.6f}~{values[1]:.6f} (합리적 반올림 허용)."})
        if not (re.search(r"(?<!\d)0015(?!\d)",analogue_text) and re.search(r"(?<!\d)0016(?!\d)",analogue_text) and re.search(r"연결성|connectivity",analogue_text,re.I) and re.search(r"동일|같은|같다|일치",analogue_text)):
            issues.append({"slot":"analogues","facts":"0015/0016의 동일 연결성·동일 예측값 관계 누락. 두 행을 별개 연결성으로 세지 않는다."})
    prep=b.get("analogue_preparation",{})
    if prep:
        if not any(re.search(r"0011",v) and re.search(r"ETKDGv3|임베딩|embedding",v,re.I) and re.search(r"6\s*(?:회|번|차례)|여섯\s*(?:회|번|차례)",v) and re.search(r"실패|failed",v,re.I) for v in prose.get("analogues",[])):
            issues.append({"slot":"analogues","facts":f"{prep['failed_id']}의 {prep['embed_attempts']}회 ETKDGv3 임베딩 실패 및 미도킹/점수 공란 근거 누락."})
        stereo=prep["stereo_counts"]
        candidates=[v for v in prose.get("analogues",[]) if re.search(r"미지정\s*(?:사면체\s*)?입체\s*중심|미지정\s*중심|unassigned\s*stereo",v,re.I)]
        if not any(all(re.search(r"(?<!\d)"+re.escape(k)+r"\s*개(?:인)?[^.!?。\n]{0,20}?(?<!\d)"+str(n)+r"\s*(?:행|개)",v) for k,n in stereo.items()) or re.search(r"\s*/\s*".join(re.escape(k) for k in stereo)+r"[^.!?。\n]{0,50}"+r"\s*/\s*".join(str(n) for n in stereo.values()),v) for v in candidates):
            issues.append({"slot":"analogues","facts":"도킹 성공 19행의 미지정 입체중심 개수별 실제 행 분포: "+", ".join(f"{k}개 {v}행" for k,v in stereo.items())+". 전체 입체·양성자화·호변이 검증을 의미하지 않음."})
    return issues+restored_result_coverage(prose,b)+science_coverage_issues(prose,b)

def exhibit_coverage_issues(prose,b):
    """핵심 자료 참조를 삭제해서 번호 검사를 우회하지 않도록 각 관련 절의 최소 참조를 검사."""
    issues=[]
    for key in ("models","data","docking","leads","generation","analogues"):
        joined=" ".join(prose.get(key,[]))
        for kind,collection in (("표","tables"),("그림","figures")):
            local={i for i,item in enumerate(b.get(collection,[]),1) if item["slot"]==key}
            numbers={int(n) for m in re.finditer(r"(그림|표)\s*(\d+(?:\s*[,·、와과~–—-]\s*\d+)*)",joined) if m[1]==kind for n in re.findall(r"\d+",m[2])}
            if local and not local&numbers:
                issues.append({"slot":key,"facts":f"이 절의 핵심 {kind} 본문 참조 누락 (선택 가능한 번호 {sorted(local)}). 이미 있는 해석 문장에 해당 번호를 연결; 별도 설명 반복 불필요."})
    return issues

def redundant_catalog_issues(prose):
    """담당 절에 이미 있는 상세 카탈로그의 결론 재소개만 좁게 차단한다."""
    issues=[]
    inputs=[r"fingerprint|지문",r"그래프",r"기술자|descriptor"]
    models=" ".join(prose.get("models",[]))
    analogues=" ".join(prose.get("analogues",[]))
    ids=("0001","0002","0010")
    # 실제 담당 절에도 같은 세부 숫자 묶음이 있을 때만 차단; 비교 요약이나 재학습 수치 자체는 허용.
    def has_counts(v,ns):
        return all(re.search(r"(?<![\d.])"+re.escape(str(n)).replace("1020","1,?020")+r"(?!\d|\.\d)",v) for n in ns)
    data=" ".join(prose.get("data",[]))
    generation=" ".join(prose.get("generation",[]))
    for i,v in enumerate(prose.get("conclusion",[]),1):
        if has_counts(v,[403,21,45,1020,60,36]) and has_counts(data+" "+models,[403,21,45,1020,60,36]) and re.search(r"RF|GCN",v,re.I) and re.search(r"ESOL|MLP",v,re.I):
            issues.append({"slot":"conclusion","paragraph":i,"facts":"두 학습/검증/test 분할의 상세 수치가 담당 절에 이미 존재. 학습 자료 차이 및 실제 재학습 결과만 남긴다."})
        if has_counts(v,[96,91,74,80,77,58,20]) and has_counts(generation,[96,91,74,80,77,58,20]) and re.search(r"prior",v,re.I) and re.search(r"Mol2Mol",v,re.I):
            issues.append({"slot":"conclusion","paragraph":i,"facts":"세 생성 실험 요청·출력·필터 후 숫자 전체가 5.1절에 이미 존재. 결론에는 탐색 확장 의미와 핵심 결과만 유지."})
        if sum(bool(re.search(x,v,re.I) and re.search(x,models,re.I)) for x in inputs)>=2 and all(re.search(x,v,re.I) for x in (r"\bRF\b|Random Forest",r"GCN|GNN",r"MLP|ESOL",r"ADMET",r"GNINA",r"REINVENT")):
            issues.append({"slot":"conclusion","paragraph":i,"facts":"2절에 이미 설명된 여섯 모델의 입력·역할 상세 재소개. 종합 판단·재학습은 유지하며 해당 반복 문장만 압축."})
        if all(id_ in v and id_ in analogues for id_ in ids) and sum(bool(re.search(x,v,re.I) and re.search(x,analogues,re.I)) for x in (r"측쇄|치환",r"triazole|트리아졸",r"ester|에스터",r"furan|퓨란"))>=3:
            issues.append({"slot":"conclusion","paragraph":i,"facts":"5.2절에 이미 설명된 세 유사체의 개별 구조 변화 재소개. 구조 설명은 5.2절에 유지하며 결론은 상충의 종합 의미만 남김."})
    if prose_budget(prose)["total_chars"]>BODY_REVIEW_THRESHOLD:
        docking=" ".join(prose.get("docking",[]))
        for i,v in enumerate(prose.get("conclusion",[]),1):
            if has_counts(v,[74,58,20,152,150]) and has_counts(generation,[74,58,20,152,150]) and re.search(r"prior|RNN|Mol2Mol",v,re.I):
                issues.append({"slot":"conclusion","paragraph":i,"facts":"5.1절의 생성별 건수·입체표기/연결성 총계가 그대로 반복됨. 담당 절과 표 유지, 결론에는 구조 확장 의미 및 결과 해석만 남긴다."})
            if has_counts(v,[13,7,16,20,100]) and has_counts(docking,[13,7,16,20,100]) and re.search(r"실패|재시도",v) and re.search(r"포즈|poses",v,re.I):
                issues.append({"slot":"conclusion","paragraph":i,"facts":"4.1절의 재시도·포즈 수 전체 재나열. 두 후보의 선정 판단과 고유 결론은 보존."})
        for i,v in enumerate(prose.get("models",[]),1):
            if has_counts(v,[74,58,20,293,32]) and has_counts(generation,[74,58,20,293,32]) and re.search(r"RNN|Mol2Mol",v,re.I):
                issues.append({"slot":"models","paragraph":i,"facts":"5.1절의 REINVENT4 실험별 생성 수·전이학습 설정이 반복됨. 모델 선정 이유와 두 아키텍처 구분은 2절에 유지, 상세 실험은 5.1절."})
    return issues

def exhibit_numbers(text,kind):
    numbers=set()
    for m in re.finditer(kind+r"\s*(\d+(?:\s*[,·、와과~–—-]\s*\d+)*)",text):
        ns=[int(x) for x in re.findall(r"\d+",m[1])]
        if len(ns)==2 and re.search(r"[~–—-]",m[1]) and 0<=ns[1]-ns[0]<=100:
            ns=list(range(ns[0],ns[1]+1))
        numbers.update(ns)
    return numbers

def citation_style_review(prose):
    """인용 과다/형식은 의미 검토 후보이며 자동 실패가 아니다."""
    issues=[]
    for slot,vs in prose.items():
        for i,v in enumerate(vs,1):
            counts=Counter(re.findall(r"\[(\d+)\]",v))
            if any(n>1 for n in counts.values()) or re.search(r"\[\d+\]\[\d+\]",v):
                issues.append({"slot":slot,"paragraph":i,"facts":"같은 출처 반복 인용 및 붙어 있는 인용 표시 확인. 한 근거로 묶을 수 있는 인접 주장은 한 번만 인용하고 [1] [13]처럼 띄운다. 서로 다른 주장에 필요한 출처는 유지."})
    for i,v in enumerate(prose.get("models",[]),1):
        if re.search(r"(?:\[[3-8]\]\s*){4,}",v):
            issues.append({"slot":"models","paragraph":i,"facts":"모델 원저를 한꺼번에 인용하지 말고 RF[3], GCN[4], ESOL[5], ADMET-AI[6], GNINA[7], REINVENT4[8] 설명에 각각 배치. 실제 프로젝트 수치는 [16]."})
    for i,v in enumerate(prose.get("models",[]),1):
        if "[5]" in v and re.search(r"MLP|다층\s*퍼셉트론",v,re.I):
            issues.append({"slot":"models","paragraph":i,"facts":"Delaney [5]는 ESOL 자료·원래 용해도 연구 출처; 이번 별도 MLP 구성과 실험 수치는 [16]에 연결."})
    for i,v in enumerate(prose.get("target",[]),1):
        if re.search(r"(?<!\d)272(?!\d)",v) and re.search(r"(?<!\d)258(?!\d)",v) and not all(ref in v for ref in ("[13]","[16]")):
            issues.append({"slot":"target","paragraph":i,"facts":"7P3V 사슬 비교의 PDB 구조 출처 [13] 및 프로젝트 실제 사슬 분석 [16]을 해당 주장에 연결."})
    for i,v in enumerate(prose.get("models",[]),1):
        if re.search(r"GCN|GNN",v,re.I) and re.search(r"원자\s*특징|atom\s*feature",v,re.I) and not re.search(r"원자\s*번호|atomic\s*number",v,re.I):
            issues.append({"slot":"models","paragraph":i,"facts":"원본 노트북의 7 원자 특징(원자번호·차수·형식전하·혼성화·방향족성·고리 여부·총 수소 수) 및 edge_index 입력을 간결하게 제시했는지 확인."})
    for i,v in enumerate(prose.get("generation",[]),1):
        if re.search(r"연결성",v) and re.search(r"단순(?:한)?\s*합",v):
            issues.append({"slot":"generation","paragraph":i,"facts":"152는 세 집합의 입체표기 고유 구조 수 합, 150은 전체 연결성 중복 제거 결과. 두 숫자 모두 단순합이라고 설명하지 않는다."})
    if prose.get("models") and 3 not in exhibit_numbers(" ".join(prose["models"]),"표"):
        issues.append({"slot":"models","facts":"표 3의 학습 구성·기준 모델은 기존 성능/방법 문장에 참조. 수치 반복 불필요."})
    for i,v in enumerate(prose.get("target",[]),1):
        for sentence in re.split(r"(?<=[.!?。])\s+",v):
            if re.search(r"Schneider",sentence,re.I) and "[1]" not in sentence:
                issues.append({"slot":"target","paragraph":i,"facts":"Schneider 원저 [1]을 해당 연구 주장에 연결; PDB 구조 자체 [13]과 구분."})
    for i,v in enumerate(prose.get("conclusion",[]),1):
        if re.search(r"(?:\[\d+\]\s*){5,}",v):
            issues.append({"slot":"conclusion","paragraph":i,"facts":"결론의 문헌 일괄 나열 대신 실제 종합 판단의 출처만 연결."})
    if prose.get("models"):
        for n in (1,2):
            if n not in exhibit_numbers(" ".join(prose["models"]),"그림"):
                issues.append({"slot":"models","facts":f"그림 {n}의 실측-예측 산점도를 해당 모델의 기존 해석에 연결."})
    for i,v in enumerate(prose.get("analogues",[]),1):
        if len(set(re.findall(r"그림\s*(1[2-6])(?!\d)",v)))>=4 and re.search(r"입력|준비\s*실패|poses|성공",v,re.I) and not re.search(r"트리아졸|퓨란|카복실산|구조\s*변화",v,re.I):
            issues.append({"slot":"analogues","paragraph":i,"facts":"그림 12–16을 도킹 건수/실패에 일괄 인용하지 말고 개별 구조(12–14), 도킹 변화(15), 지표 상충(16)을 해당 설명에 연결. 분모/실패는 표 12."})
    for i,v in enumerate(prose.get("generation",[]),1):
        if re.search(r"그림\s*11(?!\d)",v) and re.search(r"Mol2Mol|전체\s*세\s*생성",v,re.I) and not re.search(r"사전학습\s*RNN\s*구조\s*예시|prior\s*구조\s*예시",v,re.I):
            issues.append({"slot":"generation","paragraph":i,"facts":"그림 11은 prior 구조 예시. Mol2Mol 조건부 생성·전체 생성 집계는 표 10·11 및 [16]."})
    for i,v in enumerate(prose.get("target",[]),1):
        if re.search(r"272|258",v) and "[13]" not in v:
            issues.append({"slot":"target","paragraph":i,"facts":"사슬 좌표는 구조 [13], 실제 사슬 잔기 수는 프로젝트 분석 [16]."})
    for i,v in enumerate(prose.get("conclusion",[]),1):
        if re.search(r"MAE",v,re.I) and re.search(r"0\.\d{9,}",v):
            issues.append({"slot":"conclusion","paragraph":i,"facts":"재학습 전후 MAE는 4–6자리 반올림으로 간결하게 표시하고 작은 ESOL 차이는 수치상 거의 일치한다고 설명. 원값은 보존."})
    for i,v in enumerate(prose.get("conclusion",[]),1):
        if (re.search(r"0[.]40759|105\s*(?:개\s*)?(?:포즈|poses)|\b111\s*개",v,re.I) or re.search(r"CHEMBL\d+",v) and re.search(r"QED|접촉\s*잔기",v)) and "[16]" not in v:
            issues.append({"slot":"conclusion","paragraph":i,"facts":"프로젝트 고유 결과·재학습·검산 등 실제 수치에는 원본 [16]을 해당 주장에 연결. 상세 반복을 삭제했다면 필요한 인용만 남긴다."})
    for i,v in enumerate(prose.get("analogues",[]),1):
        if {15,16}<=exhibit_numbers(v,"그림") and re.search(r"동시\s*상승|0015|0016",v):
            issues.append({"slot":"analogues","paragraph":i,"facts":"그림 15는 도킹 변화량, 그림 16은 도킹 동시 개선 세 유사체의 예측 상충. 전체 GNN/logS 동시 상승 4행과 교집합은 표 12 및 [16]에 연결."})
    for i,v in enumerate(prose.get("models",[]),1):
        if len(exhibit_numbers(v,"그림"))>=3 and re.search(r"(?:산출물|핵심\s*자료|핵심\s*표와\s*그림)",v):
            issues.append({"slot":"models","paragraph":i,"facts":"그림 번호 일괄 소개 대신 RF/GCN 실측-예측 비교(그림 1), ESOL 산점도·기준 MAE(그림 2·3)를 해당 해석에 연결."})
    return issues

def local_analogue_figure_issues(prose,b):
    """한 문장에 여러 그림이 나와도 각 그림의 설명을 해당 번호로 연결한다."""
    figures=b.get("figures",[])
    by_path=lambda needle:{i for i,f in enumerate(figures,1) if needle in f["path"]}
    delta=by_path("mol2mol_rank1_docking_deltas")
    tradeoff=by_path("mol2mol_three_docking_improved_tradeoffs")
    structure=by_path("_seed_comparison")
    if not (delta and tradeoff and structure):return []
    issues=[]
    for i,v in enumerate(prose.get("analogues",[]),1):
        for sentence in re.split(r"(?<=[.!?。])\s+|\n+",v):
            for match in re.finditer(r"그림\s*(\d+)\s*(?:은|는|의)\s*([^.!?。]*?)(?=그림\s*\d+|[.!?。]|$)",sentence):
                n=int(match[1]); clause=match[2]
                expected=set()
                if re.search(r"동시\s*상승|동시\s*개선",clause) and re.search(r"예측|pIC50|logS",clause,re.I) and not re.search(r"affinity|CNN\s*pose",clause,re.I):
                    issues.append({"slot":"analogues","paragraph":i,"facts":"GNN/logS 예측 동시 상승은 표 12 및 [16] 근거이며 별도 그림이 아님."})
                    continue
                if re.search(r"(?:rank[- ]?1[^.!?。]{0,25})?도킹\s*변화량",clause,re.I):expected=delta
                elif re.search(r"상충|세\s*유사체의\s*지표\s*변화",clause):expected=tradeoff
                elif re.search(r"구조\s*비교|구조\s*변화",clause):
                    ids=set(re.findall(r"(?<!\d)(0001|0002|0010)(?!\d)",clause))
                    if len(ids)==1:expected=by_path("_"+next(iter(ids))+"_seed_comparison")
                    elif re.search(r"세\s*유사체|3\s*개",clause):
                        issues.append({"slot":"analogues","paragraph":i,"facts":f"세 유사체의 개별 구조는 그림 {sorted(structure)}에 각각 제시됨; 그림 {n} 하나에 모두 있지 않음."})
                        continue
                    else:expected=structure
                if expected and n not in expected:
                    issues.append({"slot":"analogues","paragraph":i,"facts":f"그림 {n}의 개별 설명과 실제 자산 주제 불일치; 해당 그림 {sorted(expected)}."})
    return issues

def exhibit_reference_issues(prose,b):
    """자동 조립과 동일한 전역 번호. 명확한 주제 불일치와 범위 오류만 차단."""
    if not b.get("tables") or not b.get("figures"):
        return []
    items={"표":b["tables"],"그림":b["figures"]}
    # 각 절의 실제 제목/파일로부터 번호를 계산한다(번호 하드코딩 금지).
    rules=[
        ("data","그림",r"개발\s*데이터[^.!?。]{0,45}필터","chembl_strict_filter_funnel"),
        ("docking","그림",r"(?:GNINA|affinity)[^.!?。]{0,60}(?:두\s*점수|점수\s*분포)","gnina_two_score_comparison"),
        ("leads","그림",r"2D\s*구조","priority_2D_structures"),
        ("leads","표",r"원본\s*SMILES","최종 후보 ID 및 원본 SMILES"),
        ("leads","표",r"예측\s*및\s*계산\s*지표|구조\s*기술자","후보 구조 기술자"),
        ("analogues","그림",r"(?:세|3개|세\s*가지)\s*유사체[^.!?。]{0,75}구조|구조\s*비교\s*그림\s*\d+[,·、]","_seed_comparison"),
    ]
    issues=[]
    for slot,vs in prose.items():
        for i,v in enumerate(vs,1):
            active_ids=set()
            for sentence in re.split(r"(?<=[.!?。])\s+|\n+",v):
                mentioned=set(re.findall(r"(?<!\d)(0001|0002|0008|0010)(?!\d)",sentence))
                if mentioned: active_ids=mentioned
                elif re.search(r"세\s*유사체|세\s*사례|전체\s*유사체|공통\s*비교",sentence): active_ids=set()
                refs={"표":set(),"그림":set()}
                for m in re.finditer(r"(그림|표)\s*(\d+(?:\s*[,·、와과~–—-]\s*\d+)*)",sentence):
                    nums=[int(n) for n in re.findall(r"\d+",m[2])]
                    if re.search(r"[~–—-]",m[2]) and len(nums)==2 and 0<=nums[1]-nums[0]<=100:
                        nums=list(range(nums[0],nums[1]+1))
                    refs[m[1]].update(nums)
                for kind,numbers in refs.items():
                    if not numbers: continue
                    wrong={n for n in numbers if not 1<=n<=len(items[kind])}
                    if wrong:
                        issues.append({"slot":slot,"paragraph":i,"facts":f"{kind} 번호 범위 오류: {sorted(wrong)}"})
                    expected=set()
                    for owner,typ,pattern,needle in rules:
                        if slot==owner and kind==typ and re.search(pattern,sentence,re.I):
                            expected.update(n for n,x in enumerate(items[kind],1) if needle in x.get("path",x.get("title","")))
                    # Allow sentences jointly discussing recognized and other exhibits; only disjoint sets fail.
                    if expected and numbers.isdisjoint(expected):
                        issues.append({"slot":slot,"paragraph":i,"facts":f"{kind} 주제와 참조 번호 불일치: {sorted(numbers)}; 해당 주제 {sorted(expected)}"})
                if slot=="analogues" and refs["그림"] and ((re.search(r"동시\s*상승|ΔpIC50|ΔlogS|pIC50[^.!?。]{0,40}logS",sentence,re.I) and not re.search(r"도킹|rank[- ]?1|affinity|CNN\s*pose",sentence,re.I)) or (re.search(r"동시\s*상승|ΔpIC50|ΔlogS",v,re.I) and not re.search(r"도킹|rank[- ]?1|affinity|CNN\s*pose",v,re.I))):
                    docking_delta={n for n,x in enumerate(items["그림"],1) if "mol2mol_rank1_docking_deltas" in x["path"] or "_seed_comparison" in x["path"]}
                    if refs["그림"]<=docking_delta and not re.search(r"구조|작용기|골격|고리|측쇄|치환|결합",sentence,re.I):
                        issues.append({"slot":slot,"paragraph":i,"facts":"개별 구조·도킹 변화량 그림은 GNN/logS 동시 예측 상승 집계의 근거가 아님(표 12 및 [16])."})
                if slot=="analogues" and refs["그림"] and re.search(r"동시\s*예측\s*상승|예측\s*동시\s*상승|0015[^.!?。]{0,18}0016",sentence,re.I) and not re.search(r"도킹\s*동시\s*개선|세\s*유사체의\s*상충",sentence,re.I):
                    predicted_wrong={n for n,x in enumerate(items["그림"],1) if "mol2mol_rank1_docking_deltas" in x["path"] or "mol2mol_three_docking_improved_tradeoffs" in x["path"]}
                    if refs["그림"] <= predicted_wrong:
                        issues.append({"slot":slot,"paragraph":i,"facts":"동시 예측 상승 4행/0015·0016은 표 12 및 [16]의 원본 집계이며, 그림 15·16의 도킹 비교와 다른 집합."})
                if slot=="docking" and refs["그림"] and re.search(r"100\s*(?:개\s*)?(?:poses?|포즈)|rank[- ]?1\s*20\s*개",sentence,re.I):
                    score_fig={n for n,x in enumerate(items["그림"],1) if "gnina_two_score_comparison" in x["path"]}
                    if refs["그림"]==score_fig and not refs["표"] and not re.search(r"두\s*점수|점수\s*분포",sentence):
                        issues.append({"slot":slot,"paragraph":i,"facts":"전체 포즈 수와 rank1 집계는 도킹 검증 표 5 근거. 그림 7은 두 점수 비교."})
                if slot=="analogues" and refs["그림"] and len(active_ids)==1:
                    panel={n:next((id for id in ("0001","0002","0010") if re.search("_"+id+r"_seed_comparison",x["path"])),None) for n,x in enumerate(items["그림"],1)}
                    wrong_panels={n for n in refs["그림"] if panel.get(n) and panel[n] not in active_ids}
                    if wrong_panels:
                        issues.append({"slot":slot,"paragraph":i,"facts":f"유사체 {next(iter(active_ids))} 설명에 다른 유사체 구조 그림 {sorted(wrong_panels)} 참조. 자기 구조 그림 또는 공통 비교 표/그림 사용."})
                if slot=="generation" and refs["그림"] and re.search(r"단순\s*합|전체\s*(?:세\s*)?(?:생성\s*)?(?:집합[^.!?。]{0,25})?(?:합계|입체표기)",sentence,re.I) and not re.search(r"예시|예제",sentence):
                    sample={n for n,x in enumerate(items["그림"],1) if "reinvent4_eight_diverse" in x["path"]}
                    if sample&refs["그림"]:
                        issues.append({"slot":slot,"paragraph":i,"facts":"사전학습 RNN 구조 예시 그림은 전체 생성 집계의 근거가 아님. 집계는 표/원본 기록, 그림은 실제 구조 예시로 인용."})
                if slot=="docking" and refs["그림"] and re.search(r"두\s*점수[^.!?。]{0,70}2D\s*구조",sentence,re.I):
                    score_fig={n for n,x in enumerate(items["그림"],1) if "gnina_two_score_comparison" in x["path"]}
                    if refs["그림"]==score_fig:
                        issues.append({"slot":slot,"paragraph":i,"facts":"GNINA 두 점수 비교 그림에는 2D 화학 구조가 포함되지 않음."})
                # A combined lead-structure sentence must not attribute raw SMILES only to a drawing.
                if slot=="leads" and refs["그림"] and re.search(r"원본\s*SMILES와\s*2D\s*구조는\s*그림",sentence,re.I):
                    expected={n for n,x in enumerate(items["표"],1) if "최종 후보 ID 및 원본 SMILES" in x["title"]}
                    if not expected<=refs["표"]:
                        issues.append({"slot":slot,"paragraph":i,"facts":"원본 SMILES는 2D 그림이 아니라 원본 SMILES 표에 제시됨."})
    return issues+local_analogue_figure_issues(prose,b)

def generation_coverage_issues(prose,b):
    """원본 수치와 관련 지표의 근접 기재를 확인. 의미·방향은 별도 검토."""
    q=b.get("generation_qc",{})
    if not q:
        return []
    paragraphs=[re.sub(r"(?<=\d),(?=\d{3}(?!\d))","",re.sub(r"\[\d+\]","",v)) for v in prose.get("generation",[])]
    labels={
        "similarity_excluded":("Mol2Mol 유사도 범위 제외",r"유사도|Tanimoto|similarity"),
        "scaffold_excluded":("Mol2Mol 골격 정원 초과",r"(?:골격|scaffold)[^.!?。\n]{0,28}(?:정원|quota|초과|상한|제한)"),
        "isomeric_total":("전체 입체표기 기준",r"입체(?:화학|표기|구조)?|isomeric"),
        "connectivity_total":("전체 연결성 기준",r"연결성|connectivity"),
    }
    issues=[]
    for key,value in q.items():
        label,pattern=labels[key]
        number_pattern=r"(?<![\d.])"+str(value)+r"(?![\d.])"
        found=False
        for v in paragraphs:
            for segment in re.split(r"(?<=[.!?。])\s+|\n+",v):
                if key.endswith("_excluded") and not re.search(r"제외|초과|이탈|탈락|범위\s*(?:밖|외)|removed|excluded",segment,re.I):
                    continue
                if any(abs(m.start()-n.start())<=75 for m in re.finditer(pattern,segment,re.I) for n in re.finditer(number_pattern,segment)):
                    found=True
        if not found:
            issues.append({"slot":"generation","kind":key,"expected":value,"source":"mol2mol_generation_manifest.json / current_evidence/audit.json","facts":label+" 원본 수치 또는 지표 연결 누락. 한 문장으로 함께 기재."})
    return issues

def review_items(prose,b):
    # 수치 단서가 없더라도 올바른 동의어·서술은 자동 FAIL로 처리하지 않는다.
    review=[]
    for item in b["focused_review"]:
        txt=" ".join(prose.get(item["slot"],[]))
        txt=re.sub(r"\[\d+\]","",txt)
        txt=re.sub(r"(?<=\d),(?=\d{3}(?!\d))","",txt)
        missing=[n for n in item["anchors"] if not re.search(r"(?<![\d.])"+re.escape(n)+r"(?![\d.])",txt,re.I)]
        review.append({**item,"missing_numeric_or_version_hints":missing,"status":"REVIEW_MEANING_NOT_AUTOMATIC_FAILURE"})
    # 작성 지시문처럼 보이는 문장만 위치와 함께 검토 후보로 제공한다.
    # 과학적 부정·한계 서술과 인용 문맥도 포함될 수 있으므로 무조건 삭제/FAIL하지 않는다.
    cue=re.compile(r"(?:본문|보고서|결론|문단|캡션)[^.。!?]{0,45}(?:서술|작성|언급|인용|명시|유지|추가|삽입|제거|구분)|(?:단정|서술|기재|인용|언급)하지\s*않|(?:적용|혼동)하지\s*않는다|(?:추측|숨기지)\s*(?:하|않)|(?:출처|문헌|기록)[^.。!?]{0,20}(?:인용한다|인용하며)",re.I)
    for slot,paragraphs in prose.items():
        for i,paragraph in enumerate(paragraphs,1):
            candidates=[sentence.strip() for sentence in re.split(r"(?<=[.!?。])\s+|\n+",paragraph) if cue.search(sentence)]
            if candidates:
                review.append({"slot":slot,"paragraph":i,"source":"skill/screening-report/references/final_review.md","facts":"연구 사실·해석인가, 작성 지침 또는 자기검증 안내인가? 후자만 삭제하거나 실제 연구 사실로 대체한다.","anchors":[],"missing_numeric_or_version_hints":[],"sentence_candidates":candidates,"status":"REVIEW_MEANING_NOT_AUTOMATIC_FAILURE"})
    # Essential interpretation cues with no arbitrary phrasing requirement.
    data_text=" ".join(prose.get("data",[])); conclusion_text=" ".join(prose.get("conclusion",[]))
    if data_text and not any(re.search(r"유사도|Morgan|Tanimoto",v,re.I) and re.search(r"strict\s*469|개발[^.!?。]{0,20}(?:구조|분자|자료)|학습[^.!?。]{0,20}(?:구조|분자)",v,re.I) and re.search(r"0[.]6",v) for v in prose.get("data",[])):
        review.append({"slot":"data","source":"src/select_gnina_pilot.py; pilot_manifest.json","facts":"0.6 기준의 비교 대상은 후보 분자와 strict469 개발 분자. 골격 간 유사도가 아님.","anchors":[],"missing_numeric_or_version_hints":[],"status":"REVIEW_MEANING_NOT_AUTOMATIC_FAILURE"})
    if conclusion_text and not re.search(r"(?:작은|적은|소규모|제한된)[^.!?。]{0,30}(?:test|테스트|평가|검증)\s*(?:집합|표본|세트)?|(?:test|테스트|평가)\s*(?:집합|표본|세트)[^.!?。]{0,35}(?:작|적|제한|불확실)",conclusion_text,re.I):
        review.append({"slot":"conclusion","source":"RF/GCN 및 ESOL metrics","facts":"작은 held-out test 45/36에 따른 성능 일반화 불확실성을 짧게 유지. 모델별 전체 성능 재나열 금지.","anchors":[],"missing_numeric_or_version_hints":[],"status":"REVIEW_MEANING_NOT_AUTOMATIC_FAILURE"})
    for item in topic_repetition_candidates(prose):
        review.append({"slot":item["owner"],"source":"skill/screening-report/references/final_review.md","facts":item["action"],"anchors":[],"missing_numeric_or_version_hints":[],"overlap":item,"status":"REVIEW_MEANING_NOT_AUTOMATIC_FAILURE"})
    for issue in source_transcription_issues(prose,b):
        review.append({**issue,"facts":issue.get("action",issue.get("facts","원본 대응 확인")),"anchors":[],"missing_numeric_or_version_hints":[],"status":"REPAIR_SOURCE_TRANSCRIPTION"})
    # Context-dependent interpretation candidates require scholarly review, not regex verdict.
    for slot,vs in prose.items():
        for i,v in enumerate(vs,1):
            if re.search(r"더\s*좋은\s*pose|더\s*좋은\s*포즈|성격을\s*반영한다|유전체|RDKit[^.!?。]{0,60}\[11\]",v,re.I):
                review.append({"slot":slot,"paragraph":i,"source":"skill/screening-report/references/required_detail.md","facts":"데이터 종류·인용 대상·affinity와 포즈 순위·성능 차이의 인과 추론을 원본과 대조한다.","anchors":[],"missing_numeric_or_version_hints":[],"status":"REVIEW_MEANING_NOT_AUTOMATIC_FAILURE"})
    for issue in generation_coverage_issues(prose,b):
        review.append({**issue,"anchors":[],"missing_numeric_or_version_hints":[str(issue["expected"])],"status":"REPAIR_REQUIRED_SOURCE_COVERAGE"})
    for issue in detail_coverage_issues(prose,b)+exhibit_reference_issues(prose,b)+exhibit_coverage_issues(prose,b)+redundant_smiles_issues(prose,b)+redundant_catalog_issues(prose):
        review.append({**issue,"source":"evidence.md","anchors":[],"missing_numeric_or_version_hints":[],"status":"REPAIR_SOURCE_REFERENCE_OR_COVERAGE"})
    for mismatch in statement_mismatches(prose):
        review.append({**mismatch,"source":"skill/screening-report/references/required_detail.md","anchors":[],"missing_numeric_or_version_hints":[],"status":"REPAIR_CONFIRMED_STATEMENT_MISMATCH"})
    for item in citation_style_review(prose):
        review.append({**item,"source":"skill/screening-report/references/final_review.md","anchors":[],"missing_numeric_or_version_hints":[],"status":"REVIEW_MEANING_NOT_AUTOMATIC_FAILURE"})
    contextual=[
        ("models",r"ADMET-AI|ADMET\s*추론","실제 ADMET-AI 추론 환경은 GitHub Actions CPU 원격 실행. GCN 호스팅 CPU와 GNINA GPU를 구별."),
        ("models",r"ESOL.*Delaney|Delaney.*ESOL","Delaney 원저는 ESOL 데이터/원래 방법의 출처. 본 프로젝트의 6-32-16-1 MLP는 별도 학습한 모델이다."),
        ("generation",r"최종\s*평가용.*보존|test\s*45","TL test45는 학습·검증 제외로만 확인됨; 별도 TL 최종 평가 수행이나 예정은 원본에서 확인되지 않음."),
        ("data",r"469|490|472","실험 집계에는 [16], Murcko scaffold 정의에는 [9]를 연결."),
        ("conclusion",r"469\s*개[^.!?。\n]{0,40}(?:개발\s*)?구조[^.!?。\n]{0,35}(?:학습|훈련)","469개 개발 집합 전체가 학습 분할이 아니다. RF/GCN 실제 train403, ESOL 실제 train1020. 결론은 분리된 학습 자료만 간결히 설명."),
        ("generation",r"test\s*45[^.!?。\n]{0,35}최종\s*평가","TL test45는 실제 학습/validation에서 제외된 집합이며 별도 TL 최종평가가 실행되었다는 근거 없음."),
        ("leads",r"단일\s*(?:컨포머|conformer)[^.!?。\n]{0,90}열거","실제 단일 준비 구조 사용과 다중 conformer/양성자화/호변이성질체 체계적 열거 미실시를 구분."),
        ("analogues",r"예외도\s*보고한다|점수\s*공란으로\s*유지한다|일반화는\s*틀리다|최소\s*affinity로\s*대체하지\s*않는다","편집·보고 방침 대신 실제 결과(미도킹으로 점수 없음, rank1/최저 affinity 구분, 미지정 중심 분포)만 서술; 과학적 사실 유지."),
        ("conclusion",r"(?:(?:RF|GCN|ESOL|ADMET|GNINA|REINVENT)[^.!?。\n]{0,20}\[\d+\][,·\s]*){4,}","앞 절에서 인용한 모델·서지 명칭 목록은 결론에 되풀이하지 않고 실제 종합 판단의 인용만 유지."),
        ("data",r"2,?541|1,?200","적격→최종 후보 정렬·골격당 최대 2개·전체 최대 1,200개. 3,000은 API·구조 처리 및 후속 계산 규모 설정. 표 4의 제외 수치는 항목별 의미와 함께 대조."),
        ("analogues",r"0008","0008 rank1/pose2 예외는 표 12의 해당 행을 연결."),
        ("docking",r"20\s*개|20\s*화합물","그림 7의 두 도킹 점수 비교를 실제 결과 해석 문장에 연결."),
        ("models",r"(?:\[\d+\]\s*){4,}","모델 원저 [3] RF, [4] GCN, [5] ESOL, [6] ADMET-AI, [7] GNINA, [8] REINVENT4를 해당 모델 설명에 배치; 단독 인용 묶음 제거. 실제 프로젝트 수치·실행 근거 [16]."),
        ("models",r"ADMET-AI","실제 ADMET-AI v2.0.1, BRAF 개발469 및 독립1200 예측 수행·104열/52 percentile은 [16] 근거. 모델 원저 [6]과 구분."),
        ("generation",r"prior|Mol2Mol","prior와 Mol2Mol 각각의 실제 seed 42 및 가중치 무결성 검증 사실을 간결히 명시; TL과 구분. 집계 152와 연결성 150 구분."),
        ("conclusion",r"111|Solar\s*작성\s*전","111건 파생 근거 검산과 별도 pre-Solar 검사를 합치지 않는다. 원본 예측·화학 구조·유사체 변화량·포즈 검산만 해당. 별도 CPU 재학습은 실제 수행 성공이다. 111건 검산만 재학습이 아니므로 지시어·부정 표현이 실제 재학습까지 부정하지 않는지 확인."),
        ("leads",r"pIC50|외삽","표 9의 높은 예측 pIC50와 낮은 최고 Morgan 유사도를 연결해 외삽 한계를 해석. 7312의 상대적으로 높은 logS와 QED·낮은 네 독성 양성 예측점수는 균형 선정의 근거. 수치 전체 재나열 불필요."),
        ("target",r"272|258","잔기 수 설명의 실제 출처 [13] [16]을 바로 연결. [12]는 단백질 식별에 연결."),
        ("data",r"499|490|74\s*개|57\s*개","프로젝트 집계는 [16], Murcko 골격 방법만 [9]. assay/문헌수는 표 4의 실제 값."),
        ("analogues",r"0008|0001|0002|0010","0008 예외는 표 12. 구조별 그림 12/13/14는 해당 해석에 연결. 전체 성공 19행 기준 affinity 최대 개선 0010과 CNN pose 최대 상승 0002 구분."),
        ("generation",r"150|152|단순\s*합","74+58+20=152는 입체표기 단순 합과 일치. 연결성 150은 별도 중복 제거 후 집계. 두 집계 모두 단순 합이라고 쓰지 않는다."),
        ("conclusion",r"111|검산|재도킹","111개 저장 검산은 원본·파생 자료 검증. 새 GPU 도킹이나 모델 재학습 실행 결과와 구별하고, 재학습 MAE 근거와 혼동하지 않는다."),
        ("analogues",r"0010","표 13에서 0010의 AMES·hERG·DILI·ClinTox 네 양성 예측점수 모두 증가. 친화도 개선과 위험·활성·용해도 지표 상충을 해석."),
        ("analogues",r"0015|0016","두 ID의 동일 연결성 및 동일 예측값을 함께 서술하고 동시 예측 상승의 실제 범위를 대조."),
        ("target",r"272|258","사슬 잔기 수·구조 감사의 실제 근거 [13] [16]을 해당 주장에 연결; [12]는 UniProt 식별 근거."),
        ("generation",r"전이\s*학습|(?<![A-Za-z])TL(?![A-Za-z])","TL QC도 기존 BRAF 측정 스냅샷 전체 및 독립 1,200개 제외; 각 prior 별도 출처·해시 확인. 중복 제외 범위를 prior에만 서술하지 않음."),
        ("leads",r"낮은\s*ADMET","ADMET 전체가 낮을수록 유리한 것이 아니라 AMES·hERG·DILI·ClinTox 양성 예측점수에만 해당."),
        ("leads",r"QED|약물유사성","비교 문장에 포함된 모든 지표 방향을 각각 검토. QED와 독성 분류점수를 구분."),
        ("generation",r"SHA256|해시|중복|가중치","해당 실험의 가중치 출처·실행 환경·시간 순서·중복 제외 범위 대조. 세 집합 후속 평가의 중복은 통합."),
        ("data",r"confidence\s*9|Ro5|Murcko|2,?921,?148","필터 적용 목적을 설명하고 인용 번호 바로 앞 주장을 실제 서지와 대조."),
        ("data",r"미측정|신규\s*분자","저장 BRAF 측정 스냅샷과 비중복인 독립 스크리닝 입력이라는 범위만 주장. 전 세계 미측정 여부는 미확인."),
        ("conclusion",r"MAPK\s*[–—-]\s*MEK\s*[–—-]\s*ERK|활성\s*예측[^.!?。\n]{0,50}logS","MAPK 경로(BRAF–MEK–ERK)와 활성 pIC50·용해도 logS 구분."),
        ("target",r"활성\s*예측[^.!?。\n]{0,50}logS","활성 pIC50와 용해도 logS는 별도 모델 출력."),
        ("models",r"그래프\s*연결\s*정보|fingerprint","Morgan fingerprint의 국소 결합 환경과 GNN 직접 그래프 입력 차이를 설명."),

        ("leads",r"affinity\s*(?:와|과|및)\s*CNN\s*pose\s*(?:점수)?가?\s*더\s*높|한\s*측쇄[^.!?。\n]{0,65}삼차\s*알코올[^.!?。\n]{0,35}메틸\s*에스터","두 후보의 affinity 수치 방향(266979가 더 음수)과 서로 다른 두 측쇄의 위치를 원본과 대조."),
        ("models",r"호스팅|Colab|로컬(?:에서|로)\s*(?:수행|실행|학습)|REINVENT\s*생성물[^.!?。\n]{0,30}추론","실제 CPU/GPU 수행 환경 및 prior/TL/Mol2Mol별 ADMET 수행 범위를 근거와 대조. 실제 프로젝트 환경·수치는 [16], 모델 원저는 모델 설명에 인용."),
        ("target",r"인용(?:하|은|을)|3IDP|Open\s*Targets|MAPK\s*[–—-]\s*MEK|BRAF\s*[–—-]\s*MEK\s*[–—-]\s*MAPK","인용 번호가 실제 표적치료·내성 주장에 연결되는지 확인하고 불필요한 작성 방침·비사용 구조 설명을 제외."),
        ("analogues",r"(?:0[.]8405|MAE)[^.!?。\n]{0,130}(?:유의성|신뢰구간)","작은 활성 예측 상승 폭과 test MAE의 평균오차 규모를 비교하되 개별 신뢰구간이나 유의성 판정으로 사용하지 않음."),
    ]
    for slot,pattern,fact in contextual:
        for i,v in enumerate(prose.get(slot,[]),1):
            if re.search(pattern,v,re.I):
                review.append({"slot":slot,"paragraph":i,"source":"skill/screening-report/references/final_review.md","facts":fact,"anchors":[],"missing_numeric_or_version_hints":[],"status":"REVIEW_MEANING_NOT_AUTOMATIC_FAILURE"})
    return review

def stage_role_issues(prose,b):
    """원본의 모집단·성공/실패 역할과 단계가 명시된 본문을 대조한다."""
    m=b.get("method_evidence",{})
    issues=[]
    ds=m.get("docking_stages")
    if ds:
        original=ds["original"]; mid=ds["retry_pilot"]; final=ds["final"]
        expected={"initial":(original["success"],original["ligand_preparation_failed"]),
                  "middle":(mid["total_success"],mid["remaining_failed"]),
                  "final":(final["success"],final["failed"])}
        # Explicit assignments only: do not interpret attempted counts or the number of retry inputs as successes.
        roles=r"(?:GNINA\s*이전에\s*)?(?:리간드\s*)?(?:구조\s*)?(?:준비\s*)?(성공|실패)"
        before=r"(?<!\d)(\d+)\s*(?:개|건|행|분자)\s*(?:후보\s*)?(?:가|은|는|이)?\s*(?:모두\s*|전부\s*)?"+roles
        after=roles+r"\s*(?:수|누계|은|는|이|가|:)?\s*(\d+)\s*(?:개|건|행|분자)"
        for i,v in enumerate(prose.get("docking",[]),1):
            for sentence in re.split(r"(?<=[.!?。])\s+|\n+",v):
                marks=list(re.finditer(r"초기|최초|Colab\s*10|중간(?:\s*누적)?|최종(?:적으로)?",sentence,re.I))
                for j,mark in enumerate(marks):
                    clause=sentence[mark.end():marks[j+1].start() if j+1<len(marks) else len(sentence)]
                    stage="initial" if re.search(r"초기|최초|10",mark.group()) else "middle" if "중간" in mark.group() else "final"
                    found=[(int(n),role) for n,role in re.findall(before,clause,re.I)]
                    if not found:found=[(int(n),role) for role,n in re.findall(after,clause,re.I)]
                    # Middle success can mean additional rather than cumulative, and final may describe the retry subset.
                    if stage=="middle" and not re.search(r"누적|누계|전체|총",mark.group()+clause):continue
                    if stage=="final" and re.search(r"추가|재시도\s*대상|실패한\s*\d+\s*개",clause):continue
                    for n,role in found:
                        value=expected[stage][0 if role=="성공" else 1]
                        if n!=value:
                            issues.append({"slot":"docking","paragraph":i,"kind":"docking_stage_role","observed":f"{stage} {role} {n}","expected":value,"source":"validated_retry_2026-12-05.json","action":"초기 13 성공/7 준비 실패 → 중간 16 누계/4 잔여 → 최종 20 성공/0 실패. 재시도 입력 수와 추가 성공 수를 구분."})
                retry=re.search(rf"(?<!\d){original['ligand_preparation_failed']}\s*개[^.!?。]{{0,100}}(?:전부|모두)([^.!?。]{{0,35}})성공[^.!?。]{{0,50}}중간[^.!?。]{{0,40}}{mid['total_success']}\s*개",sentence)
                if retry and (re.search(r"GNINA|도킹",retry[1],re.I) or not re.search(r"준비|최적화|수렴|임베딩|최종",retry[1])):
                    issues.append({"slot":"docking","paragraph":i,"kind":"docking_retry_contradiction","action":"중간 추가 성공은 누계 차이이며 초기 실패 전부의 성공은 최종 결과."})
    eligible=m.get("pilot_eligible")
    if eligible is not None:
        # Link developer-scaffold exclusion to the actual pilot selection paragraph, not any other use of exclusion.
        pattern=r"(?:개발|학습|strict\s*469|기존\s*BRAF)[^.!?。\n]{0,70}(?:골격|scaffold)[^.!?。\n]{0,45}(?:제외|비중복|겹치지|미관찰|관찰되지)|(?:골격|scaffold)[^.!?。\n]{0,40}(?:개발|학습|strict\s*469)[^.!?。\n]{0,40}(?:제외|비중복|겹치지|미관찰|관찰되지)"
        if not any(re.search(pattern,v,re.I) and re.search(rf"(?<!\d){eligible}(?!\d)|도킹\s*(?:전|시범)|GNN[^.!?。]{0,30}12\s*개",v,re.I) for v in prose.get("data",[])):
            issues.append({"slot":"data","kind":"pilot_development_scaffold","source":"pilot_manifest.json; select_gnina_pilot.py","action":"도킹 시범군 선정에서 개발 자료의 관찰 골격을 제외한 사실을 적격 집합과 연결해 설명한다."})
    return issues

def comparison_direction_issues(prose,b):
    """Explicit comparisons only; do not require particular prose wording."""
    r=b.get("result_links",{})
    if not r: return []
    issues=[]
    for slot in ("leads","conclusion"):
        for i,v in enumerate(prose.get(slot,[]),1):
            for sentence in re.split(r"(?<=[.!?。])\s+|\n+",v):
                subject=re.match(r"\s*(CHEMBL\d+)(?:의|은|는|이|가)",sentence)
                if not subject or subject[1] not in r["lead_metrics"]: continue
                first=subject[1]
                for m in re.finditer(r"(CHEMBL\d+)보다\s*(?:더\s*)?(높|낮)",sentence):
                    second=m[1]
                    if second==first or second not in r["lead_metrics"]: continue
                    # Last explicitly coordinated claim, not earlier separate directions.
                    prefix=sentence[:m.start()]
                    clause=re.split(r"(?:높|낮)(?:고|으며|지만|다|았다|은데)",prefix)[-1]
                    for key in r["lead_metrics"][first]:
                        if not (re.search(r"(?<![A-Za-z])"+key+r"(?![A-Za-z])",clause,re.I) or key in ("AMES","hERG","DILI","ClinTox") and re.search(r"네\s*독성\s*양성",clause)): continue
                        x,y=r["lead_metrics"][first][key],r["lead_metrics"][second][key]
                        if (x>y)!=(m[2]=="높") and x!=y:
                            issues.append({"slot":slot,"paragraph":i,"kind":"lead_comparison_direction","metric":key,"observed":m[2],"expected":{first:x,second:y},"source":"balanced_followup_shortlist.csv","action":"비교 방향을 원본값에 맞춘다. QED와 독성 양성 점수는 서로 다른 지표."})
    for i,v in enumerate(prose.get("data",[]),1):
        for n,sc in re.findall(r"(?<!\d)(\d[\d,]*)\s*(?:건|개|행)\s*[(（/]\s*(\d[\d,]*)\s*(?:개|종)?\s*(?:Murcko\s*)?(?:scaffold|골격)",v,re.I):
            n,sc=int(n.replace(",","")),int(sc.replace(",",""))
            stages=b["method_evidence"]
            expected={stages["library_stages"]["eligible"]:None,stages["library_stages"]["final"]:r["final_scaffolds"],stages["pilot_eligible"]:r["pilot_scaffolds"]}
            if n in expected and expected[n]!=sc:
                issues.append({"slot":"data","paragraph":i,"kind":"scaffold_stage","observed":[n,sc],"expected":expected[n],"source":"library_manifest.json; pilot_manifest.json","action":"적격·최종 라이브러리·도킹 전 적격 집합의 골격 수를 구분. 미확인 수치는 붙이지 않는다."})
    return issues

def analogue_subject_chunks(paragraph,ids):
    """Split only on actual analogue identifiers, not seed IDs or unrelated decimals."""
    suffixes=[k.rsplit("_",1)[-1] for k in ids]
    pat=r"(?<![\dA-Za-z_])(?:M2M_CHEMBL\d+_)?("+"|".join(suffixes)+r")(?!\d)"
    matches=list(re.finditer(pat,paragraph,re.I))
    return [(m[1],paragraph[m.end():matches[j+1].start() if j+1<len(matches) else len(paragraph)]) for j,m in enumerate(matches)]

def identifier_distance(a,b):
    """Small Levenshtein distance for identifying typo-like prefixes, not guessing replacements."""
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        nextrow=[i]
        for j,y in enumerate(b,1):
            nextrow.append(min(row[j]+1,nextrow[-1]+1,row[j-1]+(x!=y)))
        row=nextrow
    return row[-1]

def science_source_issues(prose,b):
    """Check clear source contradictions; absence is handled separately."""
    sc=b.get("result_links",{}).get("science",{})
    if not sc:return []
    issues=[]
    def add(slot,i,kind,expected,source):
        issues.append({"slot":slot,"paragraph":i,"kind":kind,"expected":expected,"source":source,"action":"해당 주장만 원본과 대조하여 수정; 다른 문단의 정답으로 상쇄하지 않는다."})
    model=sc["model_data"]; bn=model["BRAF"]["development"]; en=model["ESOL"]["development"]
    # Both directions of an explicit shared-data assignment. Separate clauses and negation are allowed.
    seq=r"(?:RF|Random\s*Forest)\s*[·ㆍ/,및과와\s]+(?:GCN|GNN)\s*[·ㆍ/,및과와\s]+(?:ESOL\s*)?MLP"
    for slot,vs in prose.items():
        for i,v in enumerate(vs,1):
            known=set(sc["pilot_ids"])|{"CHEMBL5145"}
            # Identify candidate-shaped tokens, then compare to the actual source set.
            # No space before digits: ordinary "ChEMBL 3,000" is a dataset count, not an ID.
            for match in re.finditer(r"(?<![A-Za-z])(CHEMB1|[A-Za-z]{4,8})(\d+)(?!\d)",v,re.I):
                prefix=match[1].upper()
                candidate="CHEMBL"+match[2]
                if prefix!="CHEMBL":
                    if not (prefix=="CHEMB1" or identifier_distance(prefix,"CHEMBL")<=1 or candidate in known and identifier_distance(prefix,"CHEMBL")<=2):
                        continue
                    add(slot,i,"chembl_id_spelling",candidate if candidate in known else "원본 ID 재확인","pilot_20_pre_docking_multimodel_scorecard.csv")
                    issues[-1]["observed"]=match.group()
                elif slot in ("docking","leads","generation","analogues","conclusion") and candidate not in known:
                    add(slot,i,"chembl_candidate_id","저장된 20 도킹 후보 및 두 seed ID","pilot_20_pre_docking_multimodel_scorecard.csv")
                    issues[-1]["observed"]=match.group()
            # Full generated ID must exist, including the correct seed and suffix.
            for token in re.findall(r"(?<![A-Za-z0-9])M2M_[A-Za-z0-9]+_\d+(?!\d)",v,re.I):
                if token not in b.get("analogue_ids",[]) and not re.fullmatch(r"M2M_CHEMBL\d+_\d+",token,re.I):
                    add(slot,i,"analogue_id_spelling","원본 generated_id 전체 재확인","integrated_20_analogue_scorecard.csv")
                    issues[-1]["observed"]=token
            if slot=="data":
                for sent in re.split(r"(?<=[.!?。])\s+|\n+",v):
                    if re.search(r"(?:scaffold|골격)\s*(?:간|사이)\s*(?:최대\s*)?(?:Morgan\s*)?유사도[^.!?。]{0,18}0[.]6",sent,re.I) and not re.search(r"아니|아닌|않",sent):
                        add(slot,i,"pilot_similarity_reference",sc.get("pilot_selection",{}),"pilot_manifest.json; select_gnina_pilot.py (후보 분자 vs strict469 최대 Morgan 유사도; 골격 간 유사도가 아님)")
                    # Explicitly assign the library quota to the pilot, not a truthful mention of both stages.
                    if re.search(r"(?:도킹\s*(?:전|후보|시범군|대상)|선정\s*시)[^.!?。]{0,45}(?:scaffold|골격)\s*당\s*최대\s*2\s*개",sent,re.I) and not re.search(r"1,?200|라이브러리|아니|않|달리",sent):
                        add(slot,i,"pilot_scaffold_quota","도킹 대상 20개는 골격당 1개; 골격당 최대 2개는 1,200개 라이브러리 구성","select_gnina_pilot.py; build_candidate_library.py")
            if slot in ("docking","analogues"):
                if re.search(r"(?:더\s*음수|음수\s*방향)[^!?\n]{0,95}(?:즉\s*)?(?:수치상\s*)?더\s*낮은\s*친화도",v,re.I):
                    add(slot,i,"affinity_direction_meaning","더 음수인 경험적 affinity 계산 점수는 계산상 유리한 방향; 실측 친화도 감소나 실제 결합력의 증명 아님","REPORT_INTERPRETATION.md; GNINA output")
            if slot in ("models","conclusion"):
                for sent in re.split(r"(?<=[.!?。])\s+|\n+",v):
                    if re.search(r"아니라|별도|독립(?:된|적인)?\s*ESOL|구별|달리|반면|않",sent):continue
                    braf=rf"(?:BRAF|IC50|{bn}\s*개)"
                    train=r"학습|훈련|training"
                    if (re.search(braf+r"[^.!?。]{0,115}(?:"+train+r")[^.!?。]{0,30}"+seq,sent,re.I)
                        or re.search(braf+r"[^.!?。]{0,115}"+seq+r"[^.!?。]{0,25}(?:"+train+r")",sent,re.I)
                        or re.search(seq+r"[^.!?。]{0,100}"+braf+r"[^.!?。]{0,40}(?:"+train+r")",sent,re.I)):
                        add(slot,i,"model_data_assignment",model,"RF/GCN 및 ESOL MLP metrics")
                    if re.search(rf"(?:ESOL|MLP)[^.!?。]{{0,35}}(?:BRAF|IC50)[^.!?。]{{0,40}}{bn}\s*개[^.!?。]{{0,25}}(?:학습|훈련)",sent,re.I):
                        add(slot,i,"model_data_assignment",model,"RF/GCN 및 ESOL MLP metrics")
                    if re.search(rf"(?:RF|GCN|GNN)[^.!?。]{{0,40}}ESOL[^.!?。]{{0,30}}{en:,}".replace(",","[,]?")+r"[^.!?。]{0,25}(?:학습|훈련)",sent,re.I) and "MLP" not in sent:
                        add(slot,i,"model_data_assignment",model,"RF/GCN 및 ESOL MLP metrics")
            if slot in ("generation","models","conclusion") and re.search(r"(?:세|3\s*개)\s*생성\s*실험[^.!?。]{0,45}각각[^.!?。]{0,20}아키텍처[^.!?。]{0,30}다르",v,re.I):
                add(slot,i,"architecture_assignment","prior/TL 동일 RNN; Mol2Mol Transformer","REINVENT4 실행 기록")
            if slot=="analogues":
                for suffix,chunk in analogue_subject_chunks(v,sc["analogue_structures"]):
                    if suffix=="0010" and re.search(r"에스터|ester",chunk,re.I) and re.search(r"(?:furan|퓨란)[^.!?。]{0,35}방향족\s*측쇄(?:로|가)[^.!?。]{0,20}(?:변경|변화|바뀌|치환)",chunk,re.I):
                        add(slot,i,"analogue_structure_contradiction",sc["analogue_structures"]["M2M_CHEMBL7312_0010"]["meaning"],"candidate_results.csv; REPORT_INTERPRETATION.md")
                    if suffix=="0002" and re.search(r"(?:Z\s*)?이중결합\s*이후[^.!?。]{0,22}(?:단축|짧아)",chunk,re.I):
                        add(slot,i,"analogue_structure_contradiction",sc["analogue_structures"]["M2M_CHEMBL266979_0002"]["meaning"],"candidate_results.csv; REPORT_INTERPRETATION.md")
    return issues

def science_coverage_issues(prose,b):
    sc=b.get("result_links",{}).get("science",{})
    if not sc:return []
    issues=[]
    def fail(slot,facts):issues.append({"slot":slot,"facts":facts})
    # Independent semantic elements in each ID's own block. No fixed sentence form or word count.
    rules={
      "0001":[r"cyclopentan|사이클로펜탄|시클로펜탄|5\s*원(?:자)?\s*탄소",r"에스터|ester|carboxylate",r"아미노\s*알코올|amino\s*alcohol|(?:아민|amine)[^.!?。]{0,75}(?:알코올|alcohol)|(?:알코올|alcohol)[^.!?。]{0,75}(?:아민|amine)",r"유지|보존|공통|동일|남아",r"tert[- ]?butyl|tert[- ]?부틸|터트부틸|삼차\s*부틸",r"트리아졸|triazol",r"에터|에테르|ether",r"메틸|methyl"],
      "0002":[r"cyclopentanone|사이클로펜타논|시클로펜타논|고리[^.!?。]{0,22}(?:케톤|ketone)",r"하이드록실|히드록실|hydroxyl|알코올|OH|수산기",r"메틸\s*에스터|methyl\s*ester",r"카복실산|카르복실산|carboxylic\s*acid|COOH",r"이중\s*결합|C=C",r"고리\s*(?:쪽|방향|가까|근처|측)|고리에\s*(?:더\s*)?가까|고리와의\s*거리[^.!?。]{0,25}(?:감소|짧아)",r"이동|옮|위치\s*변화|shift",r"유지|보존|공통|동일|남아"],
      "0010":[r"tert[- ]?butyl|tert[- ]?부틸|터트부틸|삼차\s*부틸",r"아미노\s*알코올|amino\s*alcohol|(?:아민|amine)[^.!?。]{0,75}(?:알코올|alcohol)|(?:알코올|alcohol)[^.!?。]{0,75}(?:아민|amine)",r"에스터|ester",r"유지|보존|공통|동일|남아",r"(?:7|일곱)\s*원(?:자)?|7[- ]?membered",r"비\s*방향족|non[- ]?aromatic",r"두\s*(?:개(?:의)?\s*)?(?:C=C|이중결합)|(?:C=C|이중결합)[^.!?。]{0,12}(?:2\s*개|두\s*개)",r"퓨란|푸란|furan",r"단일\s*결합|single\s*bond|비융합|융합되지|융합된[^.!?。]{0,40}아니|별도[^.!?。]{0,20}(?:퓨란|furan)"],
    }
    chunks={k:[] for k in rules}
    for v in prose.get("analogues",[]):
        for suffix,chunk in analogue_subject_chunks(v,sc["analogue_structures"]):chunks[suffix].append(chunk)
    for aid,raw in sc["analogue_structures"].items():
        suffix=aid.rsplit("_",1)[-1]; joined=" ".join(chunks[suffix])
        if not all(re.search(pattern,joined,re.I) for pattern in rules[suffix]):
            fail("analogues",f"{aid} 구조 비교 누락: {raw['meaning']}. 해당 ID 문단에만 유지/변경 설명을 연결.")
    ds=b["method_evidence"]["docking_stages"];mid=ds["retry_pilot"]
    if not any(re.search(r"중간|누계|누적",v) and all(re.search(rf"(?<!\d){n}(?!\d)",v) for n in (mid["total_success"],mid["remaining_failed"],mid["poses"])) for v in prose.get("docking",[])):
        fail("docking",f"중간 재시도 누적 {mid['total_success']} 성공/{mid['remaining_failed']} 잔여/{mid['poses']} poses. 한 문장에 연결.")
    # Candidate-local comparison: both candidates' two contact-count facts, no repeated full property table.
    contact_paragraphs=prose.get("leads",[])
    contact_chunks={aid:[] for aid in sc["contact_counts"]}
    for v in contact_paragraphs:
        refs=list(re.finditer(r"CHEMBL(?:7312|266979)(?!\d)(?!\s*\([^)]*\)\s*보다|보다)",v))
        for j,m in enumerate(refs):
            contact_chunks[m.group()].append(v[m.end():refs[j+1].start() if j+1<len(refs) else len(v)])
    for aid,(contact,shared) in sc["contact_counts"].items():
        if not any(re.search(r"접촉",v) and re.search(r"공통|공유",v) and all(re.search(rf"(?<!\d){n}\s*(?:개|종|잔기)",v) for n in (contact,shared)) for v in contact_chunks[aid]):
            # Common compact ordered pair phrasing; require IDs and both metric labels.
            ordered=False
            for v in contact_paragraphs:
                for a,z in (list(sc["contact_counts"]),list(reversed(sc["contact_counts"]))):
                    c1,s1=sc["contact_counts"][a]; c2,s2=sc["contact_counts"][z]
                    if re.search(a+r"[^.!?。]{0,40}"+z,v) and re.search(r"접촉[^.!?。]{0,25}"+str(c1)+r"\s*(?:개|/|·|,|대|및|와|과|잔기|\s)+\s*"+str(c2),v) and re.search(r"(?:공통|공유)[^.!?。]{0,25}"+str(s1)+r"\s*(?:개|/|·|,|대|및|와|과|잔기|\s)+\s*"+str(s2),v):
                        ordered=True
            if not ordered:fail("leads",f"{aid}의 실제 4 Å 접촉 {contact}개/5I4 공통 {shared}개 비교 누락.")
    # Fix paragraph-wide false positive: 0010's affinity maximum cannot satisfy 0002's CNN pose maximum.
    ex=b["method_evidence"]["rank1_extrema"]
    mx=r"(?:가장|최대|최고|제일)"
    for metric,pat in (("affinity",r"(?<!CNN\s)(?<!CNN)affinity|친화도"),("cnn_pose",r"CNN\s*(?:pose|포즈)")):
        expected=ex[metric]["id"].rsplit("_",1)[-1]
        if not any(re.search(r"(?:"+pat+r")[^.!?。]{0,30}"+mx+r"|"+mx+r"[^.!?。]{0,25}(?:"+pat+r")",v,re.I) for v in chunks[expected]):
            # Metric-first comparison: mask decimal dots only in this matching copy; sentence boundaries and ID-local checks remain unchanged.
            if not any(re.search(r"(?:(?:"+pat+r")[^.!?。]{0,35}"+mx+r"|"+mx+r"[^.!?。]{0,15}(?:"+pat+r"))[^.!?。]{0,22}(?:M2M_CHEMBL\d+_)?"+expected+r"(?!\d)",re.sub(r"(?<=\d)\.(?=\d)","·",v),re.I) for v in prose.get("analogues",[])):
                fail("analogues",f"전체 성공 {ex['n']}행의 {metric} 최대 개선은 {ex[metric]['id']}. 해당 ID와 지표의 최대 방향을 직접 연결.")
    n=sc["mol2mol_predictions"]
    if not any(re.search(r"Mol2Mol|유사체",v,re.I) and re.search(rf"(?<!\d){n}\s*(?:개|행|건)",v) and all(re.search(pattern,v,re.I) for pattern in (r"GNN|GCN|pIC50",r"MLP|ESOL|logS",r"ADMET",r"추론|예측|평가|완료")) for paragraph in prose.get("generation",[])+prose.get("analogues",[]) for v in re.split(r"(?<=[.!?。])\s+|\n+",paragraph)):
        fail("generation",f"Mol2Mol 전체 {n}개 GNN/MLP/ADMET 후속 예측 완료 범위를 실제 도킹 성공 수와 구별.")
    return issues

def source_transcription_issues(prose,b):
    """검증된 저장 데이터와 직접 대조한다. 일반 화학 명칭·수치 표현을 강제하지 않는다."""
    issues=[]
    for slot,vs in prose.items():
        for i,v in enumerate(vs,1):
            for candidate,canonical in b["candidate_smiles"].items():
                # 완전한 후보 SMILES의 재전사는 불필요하나 정확한 문자열 자체는 허용한다.
                prefix=canonical[:16]
                for match in re.finditer(re.escape(prefix)+r"[A-Za-z0-9@+\-\[\]()=#$%./\\]*",v):
                    token=match.group().rstrip(".")
                    if token!=canonical:
                        issues.append({"slot":slot,"paragraph":i,"kind":"candidate_smiles","observed":token,"expected":canonical,"source":"balanced_followup_shortlist.csv","action":"잘못된 전체 SMILES를 삭제하고 표 8을 참조한다. 구조 설명은 유지한다."})
            if re.search(r"[A-Za-z0-9]\\{2,}[A-Za-z0-9]",v):
                issues.append({"slot":slot,"paragraph":i,"kind":"escaped_smiles","action":"디코딩된 본문의 중복 역슬래시를 확인. 원본 표 8을 사용하고 전체 SMILES를 다시 작성하지 않는다."})
            for id in re.findall(r"M2M_CHEMBL\d+_\d+",v,re.I):
                if id not in b["analogue_ids"]:
                    issues.append({"slot":slot,"paragraph":i,"kind":"analogue_id","observed":id,"source":"integrated_20_analogue_scorecard.csv","action":"원본에서 ID를 확인한다. 번호를 추정하여 교체하지 않는다."})
    # 재학습 비교는 실제 manifest 값과 대조. 4자리 이상 반올림을 허용하고 모델별 원본/재학습 값이 둘 다 있어야 한다.
    # MAE가 같은 반올림값으로 표현되는 경우(ESOL)는 한 값으로도 비교 가능하다.
    replay_paragraphs=[(i,v) for i,v in enumerate(prose.get("conclusion",[]),1) if re.search(r"재\s*학습|retrain|training\s*replay",v,re.I)]
    number_tokens=[t for _,v in replay_paragraphs for t in re.findall(r"(?<![\d.])0[.]\d{4,}(?!\d)",v)]
    def matches(value):
        return any(abs(float(t)-value)<=0.5*10**(-len(t.split(".")[1]))+1e-12 for t in number_tokens)
    for model,values in b.get("replay_mae",{}).items():
        missing=[stage for stage,value in values.items() if not matches(value)]
        if missing:
            issues.append({"slot":"conclusion","paragraphs":[i for i,_ in replay_paragraphs],"kind":"replay_mae","model":model,"expected":values,"missing":missing,"source":"fresh_training_replay_manifest.json","action":"해당 모델의 기존 및 재학습 test MAE를 원본과 다시 대조한다. 반올림 허용."})
    # 명시적 모델별 전후 화살표/비교쌍은 방향까지 검증한다. 기타 서술 형식은 위 원값 대조를 사용한다.
    for i,v in replay_paragraphs:
        for label,model in [(r"RF|Random\s*Forest","rf"),(r"GCN(?:Conv)?|GNN","gnn"),(r"ESOL\s*MLP|MLP","esol_mlp")]:
            values=b.get("replay_mae",{}).get(model)
            if not values:
                continue
            for pair in re.finditer(r"(?<![A-Za-z])(?:"+label+r")(?![A-Za-z])\s*(?:test\s*)?(?:MAE\s*)?(?:는|은)?[:：=]?\s*(?:기존\s*|원래\s*)?(0\.\d{4,})\s*(?:→|->|에서)\s*(?:재\s*학습\s*)?(0\.\d{4,})",v,re.I):
                if any(abs(float(t)-values[stage])>0.5*10**(-len(t.split(".")[1]))+1e-12 for t,stage in zip(pair.groups(),("original","retrained"))):
                    issues.append({"slot":"conclusion","paragraph":i,"kind":"replay_mae_pair","model":model,"observed":pair.groups(),"expected":values,"source":"fresh_training_replay_manifest.json","action":"모델별 원래 test MAE → 재학습 test MAE 순서를 확인한다."})
    return issues+linked_fact_issues(prose,b)+stage_role_issues(prose,b)+comparison_direction_issues(prose,b)+science_source_issues(prose,b)

def redundant_smiles_issues(prose,b):
    return [{"slot":slot,"paragraph":i,"facts":f"{id} 전체 원본 SMILES는 표 8에 이미 있음. 문자열만 제거하고 표 8 참조 및 정확한 구조 해석 유지."}
            for slot,vs in prose.items() for i,v in enumerate(vs,1)
            for id,canonical in b.get("candidate_smiles",{}).items() if canonical in v]

def independent_audit_outcome(prose,b=None):
    core=(b or {}).get("core_coverage",{})
    total=core.get("audit_total",111); passed=core.get("audit_passed",total)
    count=rf"(?<![\d.]){total}(?!\d)"
    for paragraph in prose.get("conclusion",[]):
        for sentence in re.split(r"(?<=[.!?。])\s+|\n+",paragraph):
            if not re.search(r"검산|독립\s*감사",sentence,re.I):continue
            if not re.search(count,sentence):continue
            if re.search(r"일부\s*통과|통과하지\s*않|미통과|실패|미완료",sentence,re.I):continue
            if passed==total and re.search(r"통과|PASS|모두\s*성공|전부\s*성공",sentence,re.I):
                partial=re.search(r"(?<!\d)(\d+)\s*(?:개|건)?(?:\s*(?:독립|파생\s*근거|검산|감사|검사|항목)){0,4}\s*(?:중|/)\s*(\d+)\s*(?:개|건)?",sentence)
                if partial and any(int(v)!=total for v in partial.groups()):continue
                outcome=re.search(r"(?<!\d)(\d+)\s*(?:개|건|항목)?\s*(?:모두\s*)?(?:통과|PASS)",sentence,re.I)
                if outcome and int(outcome.group(1))!=total:continue
                return True
    return False

def prose_checks(prose, nrefs, analogue_ids=None, source_bundle=None):
    cited={}
    for k,v in prose.items():
        cited[k]={int(x) for x in re.findall(r"\[(\d+)\]","\n".join(v))}
    txt="\n".join(v for vs in prose.values() for v in vs)
    # 좁고 확실한 오류만 자동 차단한다. 의미·누락 평가는 별도의 절별 대조가 필요하다.
    paragraphs=[v.strip() for vs in prose.values() for v in vs]
    normalized=[re.sub(r"\s+","",v) for v in paragraphs]
    headings={h for k,h,q in SLOTS}|{"4. 최종 후보 선정 및 구조","5. 분자 구조 탐색 범위 확장","참고문헌"}
    mentioned_ids=set(re.findall(r"M2M_CHEMBL\d+_\d+",txt,re.I))
    # 이번에 반복된 명백한 오류는 좁게 차단; 완전한 화학/학술 의미 검사는 아님.
    lead_text=" ".join(prose.get("leads",[])).translate(str.maketrans("₂₃","23"))
    lead_compact=re.sub(r"[\s–—−-]","",lead_text.upper())
    generation=" ".join(prose.get("generation",[]))
    conclusion=" ".join(prose.get("conclusion",[]))
    rnn=re.search(r"RNN|LSTM|순환\s*신경망",generation,re.I)
    transformer=re.search(r"Transformer|트랜스포머",generation,re.I)
    # Check only explicit observed local mismatches; a number's presence elsewhere is valid.
    bad_rdkit=any(re.search(r"RDKit\s*(?:을|를|으로)?\s*(?:사용하(?:였|았|고|며|여|는)|이용하(?:였|았|고|며|여|는))[^.!?。\n]{0,18}\[11\](?!\[15\])",v,re.I) for vs in prose.values() for v in vs)
    return {
        "아미노 알코올·활성 데이터·RDKit 인용 명백한 오기 없음":not (re.search(r"아미노\s*산\s*알코올"," ".join(prose.get("analogues",[])+prose.get("leads",[]))) or re.search(r"활성[·ㆍ/·]유전체\s*근거가\s*있는\s*개발"," ".join(prose.get("data",[]))) or bad_rdkit),
        "최근 명백한 구조·포즈·prior 수치 오기 없음":not (
            re.search(r"100\s*(?:개(?:의)?\s*)?rank[- ]?1\s*포즈", " ".join(prose.get("docking",[])), re.I)
            or re.search(r"이차\s*알코올기?가\s*있는\s*메틸렌|23\s*=\s*C24\s*=\s*O",lead_text,re.I)
            or any(re.search(r"91\s*개|74\s*개",v) and not re.search(r"전이\s*학습|\bTL\b|77\s*개|58\s*개",v,re.I) and re.search(r"Ro5\s*위반\s*18\s*개(?:와|가|를|의|였|이다|\s|[.,;])",v,re.I) for v in prose.get("generation",[]))
        ),
        "266979 측쇄의 잘못된 CH2 추가 없음":"CH2CH2CH=CHCH2CH2CH2C(=O)OCH3" not in lead_compact and not any(wrong_266979_sidechain(v) for v in prose.get("leads",[])),
        "Mol2Mol 아키텍처와 RNN 구분":bool(rnn and transformer) and not re.search(r"(?:세|3개)\s*(?:실험|모델|생성)[^.。]{0,60}(?:모두|전부)[^.。]{0,30}(?:같은|동일한)?\s*RNN",generation,re.I) and not re.search(r"(?:세|3(?:개|가지))\s*(?:생성\s*)?(?:실험|접근|방식|방법)(?:은|는|이|가)?\s*(?:모두\s*|각각\s*)?서로\s*다른\s*(?:모델\s*)?아키텍처(?:를|을)?\s*(?:사용(?:한다|하며|했다|하였)|갖(?:는다|고)|가진다)",txt,re.I),
        "결론 실제 재학습 및 111개 검산 기재":bool(re.search(r"재\s*학습|retrain",conclusion,re.I) and re.search(r"MAE|평균\s*절대오차",conclusion,re.I) and independent_audit_outcome(prose,source_bundle)) and not re.search(r"독립\s*검산[^.。]{0,35}일부\s*통과",conclusion),
        "본문에 중복 제목·수동 캡션 없음":not any(v in headings or re.match(r"^(?:#{1,6}\s+|(?:\d+(?:\.\d+)+[.)]?|\d+[.)])\s+[^\d]|(?:표|그림)\s*\d+\s*[.:])",v) for v in paragraphs),
        "완전히 동일한 본문 문단 반복 없음":len(normalized)==len(set(normalized)),
        "본문의 전체 유사체 ID가 실제 생성 집합에 존재":analogue_ids is None or mentioned_ids<=set(analogue_ids),
        "0010의 비융합 furan 구조 오기 없음":not any(wrong_0010_furan(v) for v in prose.get("analogues",[])),
        "본문에 괄호를 제거한 잘못된 SMILES 입체표기 없음":not re.search(r"(?<!\[)C@{1,2}H(?=\d|[()A-Za-z/\\]|$)",txt),
        "절별 필수 문헌 번호 인용":all(ids<=cited.get(k,set()) for k,ids in REQUIRED_CITATIONS.items()),
        "본문 인용 번호 유효":all(1<=i<=nrefs for ids in cited.values() for i in ids),
        "전체 해시 및 커밋 문자열 없음":not re.search(r"(?<![0-9a-fA-F])(?:[0-9a-fA-F]{64}|[0-9a-fA-F]{40})(?![0-9a-fA-F])",txt),
        "기존 명백한 오타 없음":not re.search(r"입력は分子|CCHEMBL\d+|CND\s*pose|수용해also|separately\s*집계|GL\s+U\b|radial\s*=\s*2|대한\s*bfs\s*결과|활동[·ㆍ]\s*logS|50에서어졌다|체포된\s*3,?000건|메틸렌,secondary",txt),
        "예측 목적 부정 표현 없음":not re.search(r"실측\s*활성(?:과|에)\s*무관(?:하다|하며|합니다)(?=[.。;,]|$)",txt),
        "명백한 보고서 작성 지시문 노출 없음":not explicit_instruction_leak(txt),
        "직접 비교·생성 순서·인용 명백한 오기 없음":not statement_mismatches(prose),
        "본문 전사값 원본 대조":source_bundle is None or not source_transcription_issues(prose,source_bundle),
        "Mol2Mol 제외 및 전체 생성 집계 기재":source_bundle is None or not generation_coverage_issues(prose,source_bundle),
        "필수 표적 및 생성 가중치 식별자 기재":source_bundle is None or not detail_coverage_issues(prose,source_bundle),
        "그림·표 참조 번호 및 명백한 주제 일치":source_bundle is None or not exhibit_reference_issues(prose,source_bundle),
        "관련 절의 핵심 그림·표 본문 참조":source_bundle is None or not exhibit_coverage_issues(prose,source_bundle),
        "확실한 자동 표 중복 전사 없음":source_bundle is None or not redundant_smiles_issues(prose,source_bundle),
        "결론의 명백한 상세 재소개 없음":source_bundle is None or not redundant_catalog_issues(prose),
        "원본 사실 카드 필수 본문 단서 누락 없음":source_bundle is None or not any(x["missing"] for x in fact_contract_audit(prose,source_bundle)),
    }
# Preserve JSON and paragraph text; only numerical citation runs are raised.
BODY_CITATION_RE=re.compile(r"\[\d+\](?:[ \t]*\[\d+\])*")
def add_cited_paragraph(document,text):
    pp=document.add_paragraph()
    pos=0
    for match in BODY_CITATION_RE.finditer(text):
        if match.start()>pos:pp.add_run(text[pos:match.start()])
        pp.add_run(match.group()).font.superscript=True
        pos=match.end()
    if pos<len(text):pp.add_run(text[pos:])
    return pp

def body_citations_superscript(body):
    return bool(body) and all(
        [m.group() for m in BODY_CITATION_RE.finditer(pp.text)]==
        [rr.text for rr in pp.runs if rr.font.superscript is True]
        and all(BODY_CITATION_RE.fullmatch(rr.text) is not None for rr in pp.runs if rr.font.superscript is True)
        for pp in body
    )

FIGURE_DISPLAY_SCALE={
    "rf_gcn_measured_vs_predicted.png":0.93,
    "esol_test_scatter_original.png":0.88,
    "esol_test_mae_baseline.png":0.85,
    "chembl_strict_filter_funnel.png":0.87,
    "independent_screening_flow.png":0.87,
    "reference_redocking_3d_pocket.png":0.93,
    "gnina_two_score_comparison.png":0.93,
    "CHEMBL7312_3d_pocket.png":0.93,
    "CHEMBL266979_3d_pocket.png":0.93,
}
def figure_display_dimensions(f):
    with Image.open(path(f["path"])) as im:w,h=im.size
    scale=FIGURE_DISPLAY_SCALE.get(Path(f["path"]).name,1.0)
    width=int(Inches(min(6.25,3.5*w/h))*scale)
    return width,int(round(width*h/w))

def figure_layout_audit(document,b):
    expected=[figure_display_dimensions(f) for f in b["figures"]]
    shapes=list(document.inline_shapes)
    rows=[{"path":f["path"],"width_mm":round(w/36000,2),"height_mm":round(h/36000,2),
           "actual_width_mm":round(sh.width/36000,2),"actual_height_mm":round(sh.height/36000,2),
           "pass":abs(sh.width-w)<=2 and abs(sh.height-h)<=2 and sh._inline.docPr.get("descr")==f["path"]}
          for f,(w,h),sh in zip(b["figures"],expected,shapes)]
    return {"policy":"source_figure_compact_v1","pass":len(shapes)==len(expected) and all(r["pass"] for r in rows),"figures":rows}

def make_doc(b,prose,out,fixture=False):
    require(set(prose)=={k for k,h,q in SLOTS},"본문 JSON 절 키가 일치하지 않음")
    for k,v in prose.items():
        require(isinstance(v,list) and v and all(isinstance(x,str) and x.strip() for x in v),"본문 비어 있음 "+k)
        require(fixture or sum(len(x) for x in v)>=100,"설명이 지나치게 짧음 "+k)
        require(fixture or not any("SMILES:" in x or "[그림 누락" in x or "TODO" in x or re.search(r"[A-Za-z]:\\\\",x) for x in v),"금지된 직접 구조 입력/경로/자리표시자 "+k)
    if not fixture:
        require(all(prose_checks(prose,len(b["references"]),b["analogue_ids"],b).values()),"본문 사전 검사 실패: "+str(prose_checks(prose,len(b["references"]),b["analogue_ids"],b)))
    d=Document(); sec=d.sections[0];sec.page_width=Mm(210);sec.page_height=Mm(297);sec.top_margin=Mm(18);sec.bottom_margin=Mm(18);sec.left_margin=Mm(20);sec.right_margin=Mm(20)
    for s,z in [("Normal",11),("Heading 1",12),("Heading 2",11),("Caption",9)]:setfont(d.styles[s],z)
    d.styles["Normal"].paragraph_format.space_after=Pt(4)
    d.styles["Normal"].paragraph_format.line_spacing=1.08
    for s in ["Heading 1","Heading 2"]:
        d.styles[s].paragraph_format.keep_with_next=True
        d.styles[s].paragraph_format.space_before=Pt(8)
        d.styles[s].paragraph_format.space_after=Pt(4)
    for txt,z in [("BRAF V600E 변이 양성 흑색종 가상 스크리닝",16),("딥러닝 기말프로젝트 최종 보고서",12),("대상 질환: BRAF V600E 변이 양성 흑색종",11),("작성 모델: Solar Pro4" if not fixture else "검사 전용 모의 본문 — 제출 금지",11)]:
        p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run(txt);r.font.size=Pt(z);r.bold=z>11;p.paragraph_format.keep_with_next=True
    ti=fi=0
    def put_table(t):
        nonlocal ti
        ti+=1; p=d.add_paragraph("표 "+str(ti)+". "+t["title"],"Caption");p.paragraph_format.keep_with_next=True
        grid=d.add_table(rows=0,cols=len(t["rows"][0]));grid.style="Table Grid"
        for i,row in enumerate(t["rows"]):
            cells=grid.add_row().cells;tr=cells[0]._tc.getparent();pr=tr.get_or_add_trPr();pr.append(OxmlElement("w:cantSplit"))
            if i==0:pr.append(OxmlElement("w:tblHeader"))
            for cell,value in zip(cells,row):
                cell.text=value
                for pp in cell.paragraphs:
                    pp.paragraph_format.space_after=Pt(2);pp.paragraph_format.space_before=Pt(1);pp.paragraph_format.line_spacing=1.0
                    # 작은 표는 전체를 함께 배치하고 긴 표는 헤더 반복으로 분할한다.
                    if len(t["rows"])<=5:pp.paragraph_format.keep_with_next=i<len(t["rows"])-1
                    for rr in pp.runs:rr.font.size=Pt(9.5);rr.bold=i==0
    def put_fig(f):
        nonlocal fi
        fi+=1; p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.paragraph_format.keep_with_next=True
        p.paragraph_format.space_before=Pt(0)
        p.paragraph_format.space_after=Pt(1)
        p.paragraph_format.line_spacing=1.0
        width,height=figure_display_dimensions(f)
        shape=p.add_run().add_picture(str(path(f["path"])),width=width,height=height)
        shape._inline.docPr.set("descr",f["path"])
        cp=d.add_paragraph("그림 "+str(fi)+". "+f["caption"]+". 출처: "+Path(f["path"]).name,"Caption")
        cp.alignment=WD_ALIGN_PARAGRAPH.CENTER
        cp.paragraph_format.space_before=Pt(2)
        cp.paragraph_format.space_after=Pt(3)
        cp.paragraph_format.line_spacing=1.05
        cp.paragraph_format.keep_with_next=False
    for k,h,q in SLOTS:
        if k=="docking":d.add_heading("4. 최종 후보 선정 및 구조",level=1)
        if k=="generation":d.add_heading("5. 분자 구조 탐색 범위 확장",level=1)
        d.add_heading(h,level=2 if k in ["docking","leads","generation","analogues"] else 1)
        for txt in prose[k]:add_cited_paragraph(d,txt)
        for t in b["tables"]:
            if t["slot"]==k:put_table(t)
        for f in b["figures"]:
            if f["slot"]==k:put_fig(f)
    d.add_heading("참고문헌",level=1)
    for i,ref in enumerate(b["references"],1):
        pp=d.add_paragraph(f"[{i}] {ref}")
        pp.paragraph_format.keep_together=True
        pp.paragraph_format.space_after=Pt(3)
        if i==len(b["references"])-1:pp.paragraph_format.keep_with_next=True
    out.parent.mkdir(parents=True,exist_ok=True);d.save(out)
def verify(b,out,prose=None):
    d=Document(out); checks={}
    actual=[[[c.text for c in row.cells] for row in t.rows] for t in d.tables]
    checks["원본 표 전체 및 순서 일치"]=actual==[t["rows"] for t in b["tables"]]
    checks["최종 후보 ID-SMILES 정확 일치"]=all(any([id,b["candidate_smiles"][id]] in t for t in actual) for id in IDS)
    from lxml import etree
    ns={"w":"http://schemas.openxmlformats.org/wordprocessingml/2006/main","a":"http://schemas.openxmlformats.org/drawingml/2006/main","r":"http://schemas.openxmlformats.org/officeDocument/2006/relationships","wp":"http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"}
    with ZipFile(out) as z:
        xml=etree.fromstring(z.read("word/document.xml"))
        rel=etree.fromstring(z.read("word/_rels/document.xml.rels"))
        links={x.get("Id"):x.get("Target") for x in rel}
        hashes=[]
        for el in xml.xpath("//w:body//a:blip[@r:embed]",namespaces=ns):
            target=links[el.get("{"+ns["r"]+"}embed")]
            name=target.lstrip("/") if target.startswith("/") else "word/"+target
            hashes.append(hashlib.sha256(z.read(name)).hexdigest())
    checks["모든 필수 그림 실제 삽입·순서·바이트 일치"]=hashes==[f["sha256"] for f in b["figures"]]
    layout=figure_layout_audit(d,b)
    checks["그림 표시 크기·원본 비율 보존"]=layout["pass"]
    pars=[p.text for p in d.paragraphs]
    checks["검증 서지 전부 정확 일치"]=all(f"[{i}] {v}" in pars for i,v in enumerate(b["references"],1))
    expected_caps=["그림 "+str(i)+". "+f["caption"]+". 출처: "+Path(f["path"]).name for i,f in enumerate(b["figures"],1)]
    checks["그림 캡션 정확 일치"]=[x for x in pars if re.match(r"^그림 \d+\.",x)]==expected_caps
    expected_tables=["표 "+str(i)+". "+t["title"] for i,t in enumerate(b["tables"],1)]
    checks["표 제목 정확 일치"]=[x for x in pars if re.match(r"^표 \d+\.",x)]==expected_tables
    checks["모든 필수 절"]=all(h in pars for k,h,q in SLOTS)
    checks["본문 기본 11pt"]=d.styles["Normal"].font.size==Pt(11)
    expected_body=[v for k,h,q in SLOTS for v in prose[k]] if prose is not None else []
    # 제목 4개 뒤의 일반 문단 중 참고문헌 앞까지가 Solar 작성 본문이다.
    body=[]
    for pp in d.paragraphs[4:]:
        if pp.text=="참고문헌":break
        if pp.style.name=="Normal" and pp.text.strip():body.append(pp)
    checks["작성 본문 그대로 삽입"] = prose is not None and [pp.text for pp in body]==expected_body
    # 실제 DOCX 본문과 입력이 같을 때만 인용·문체 검사도 통과할 수 있다.
    checks.update(prose_checks(prose or {},len(b["references"]),b["analogue_ids"],b))
    checks["본문 인용 번호만 위첨자 적용"]=body_citations_superscript(body)
    checks["실제 본문 글자 크기 11pt"]=bool(body) and all((rr.font.size or pp.style.font.size)==Pt(11) for pp in body for rr in pp.runs if rr.text)
    text="\n".join(pars+[" ".join(r) for t in actual for r in t])
    checks["자리표시자 및 개인 절대경로 없음"]=not re.search(r"\[그림 누락|TODO|[A-Za-z]:\\(?:Users|Windows)\\",text)
    checks["자동 검사 대상 출처 해시 유지"]=all(sha(path(p))==v for p,v in b["sources"].items())
    return {"status":"PASS_AUTOMATED_ASSETS_ONLY" if all(checks.values()) else "FAIL","checks":checks,"tables":len(actual),"embedded_images":len(hashes),"figure_layout":layout,"docx_sha256":sha(out),"manual_remaining":["본문의 과학적 의미·지시문 노출·인용 문맥 검토","실제 렌더링 20쪽 이하 및 모든 페이지 가독성","새 Solar 세션 재현"]}
def selftest(work):
    b=prepare(work)
    # Exercise the same on-disk comparison as build/verify in a separate Python process.
    # This catches tuple-to-list JSON conversion that in-memory selftests missed.
    subprocess.run([sys.executable,"-c",
        "import runpy,sys; from pathlib import Path; m=runpy.run_path(sys.argv[1]); m['load_prepared_bundle'](Path(sys.argv[2]))",
        str(Path(__file__).resolve()),str(work.resolve())],check=True)
    saved=work/"evidence.json"
    original=saved.read_bytes()
    try:
        altered=json.loads(original)
        altered["figures"][0]["sha256"]="0"*64
        dump(saved,altered)
        try: load_prepared_bundle(work)
        except ValueError as exc: require("EVIDENCE_CHANGED" in str(exc) and "figures" in str(exc),"예상하지 않은 근거 비교 오류: "+str(exc))
        else: raise ValueError("변경 근거 거부 시험 실패")
    finally: saved.write_bytes(original)
    f={k:["검사 전용 모의 본문("+k+"). 실제 제출 문장이나 실험 해석이 아니다. "+ " ".join(f"[{i}]" for i in sorted(REQUIRED_CITATIONS.get(k,set())))] for k,h,q in SLOTS}
    q=b["generation_qc"]
    f["target"].append("검사 전용 표적 "+b["source_identifiers"]["uniprot"])
    core=b["core_coverage"]
    f["target"].append("검사 전용: 기존 BRAF 억제 치료의 획득 내성이 보고되었다 [2].")
    f["data"].append("검사 전용: Ro5 위반 수 및 ChEMBL ID 문자열 정렬, 골격당 최대 2개.")
    f["models"].append("검사 전용: ESOL 용해도 예측은 BRAF 후보 적용 시 분포 이동.")
    f["models"].append(f"검사 전용: ADMET-AI BRAF 개발 {b['method_evidence']['admet_scope']['development']}개 및 독립 {b['method_evidence']['admet_scope']['independent']}개 GitHub Actions CPU 추론.")
    f["generation"].append(f"검사 전용: RNN prior 샘플링 seed {core['prior_seed']}. TL 전이학습 seed {core['tl_seed']}.")
    f["generation"].append("검사 전용: REINVENT4 "+b["method_evidence"]["reinvent_version"]+", Mol2Mol 다항분포 샘플링 온도 1.0, 입력 SMILES 무작위화.")
    f["data"].append(f"검사 전용: 고유 assay {core['assays']}개와 고유 문헌 {core['documents']}개 [16].")
    f["analogues"].append(f"검사 전용: pIC50 상승 {core['prediction_up']}행, logS 상승 {core['solubility_up']}행 [16].")
    f["generation"].append("검사 전용 가중치 "+b["source_identifiers"]["rnn_prior"]+" / "+b["source_identifiers"]["mol2mol_prior"]+". 각 해시 검증. prior/TL은 기존 BRAF 측정 스냅샷 전체 및 독립 1,200개와 중복 제외.")
    f["analogues"].append("검사 전용: 0015/0016 동일 연결성 및 동일 예측값. "+"; ".join(f"{k}: {v[0]:.6f}~{v[1]:.6f}" for k,v in b["analogue_prediction_ranges"].items()))
    ex=b["method_evidence"]["rank1_extrema"]
    f["analogues"].append(f"동일 실행 성공 {ex['n']}행 중 {ex['affinity']['id']}의 affinity 개선이 가장 크고, {ex['cnn_pose']['id']}의 CNN pose 상승이 가장 크다.")
    f["analogues"].append(f"작은 pIC50 예측 상승 폭은 GNN test MAE {b['method_evidence']['gnn_test_mae']:.4f}의 평균 절대오차 규모와 비교하면 실제 활성 향상을 입증하지 않는다. MAE는 개별 신뢰구간이 아니다.")
    prep=b["analogue_preparation"]
    f["analogues"].append(f"검사 전용: {prep['failed_id']} ETKDGv3 임베딩 {prep['embed_attempts']}회 실패. 미지정 입체중심: "+", ".join(f"{k}개 {v}행" for k,v in prep["stereo_counts"].items())+".")
    for key in ("models","data","docking","leads","generation","analogues"):
        tn=next(n for n,t in enumerate(b["tables"],1) if t["slot"]==key)
        fn=next(n for n,t in enumerate(b["figures"],1) if t["slot"]==key)
        f[key].append(f"검사 전용 자료 {key}: 표 {tn}, 그림 {fn}.")
    f["generation"].append(f"검사 전용: RNN과 Transformer 구분. Mol2Mol 유사도 범위 제외 {q['similarity_excluded']}행, 골격 정원 초과 {q['scaffold_excluded']}행. 전체 입체표기 {q['isomeric_total']}개, 연결성 {q['connectivity_total']}개.")
    f["conclusion"].append("검사 전용: 재학습 MAE 및 111개 검산 통과 [16]. "+"; ".join(f"{k} {v['original']:.10f} → {v['retrained']:.10f}" for k,v in b["replay_mae"].items())+".")
    rl=b["result_links"]; ex20=rl["affinity_example"]; rc=rl["rank1_counts"]
    f["docking"].append(f"{ex20['id']}의 affinity {ex20['affinity_kcal_mol']:.5f}와 CNN pose {ex20['cnn_pose_score']:.4f}는 단일 점수의 한계를 보인다.")
    a20=rc["rank1_affinity_more_negative"]; c20=rc["rank1_CNNaffinity_higher"]
    f["analogues"].append(f"affinity 개선 {a20['record_count']}행({a20['connectivity_count']}개 연결성), CNNaffinity 상승 {c20['record_count']}행({c20['connectivity_count']}개 연결성).")
    f["analogues"].append("동일 실행 seed: "+"; ".join(f"{key} affinity {v['rank1_affinity_kcal_mol']:.5f}, CNN pose {v['rank1_cnn_pose_score']:.4f}" for key,v in rl["seed_scores"].items())+".")
    f["conclusion"].append("RF·GCN은 BRAF 활성 회귀, 별도 ESOL MLP는 용해도 회귀를 수행했다.")
    sc=b["result_links"]["science"]
    mid=b["method_evidence"]["docking_stages"]["retry_pilot"]
    f["docking"].append(f"중간 누적 {mid['total_success']}개 성공, {mid['remaining_failed']}개 잔여, {mid['poses']} poses였다.")
    f["leads"].append("; ".join(f"{aid} 단백질 접촉 {x[0]}개, 5I4 공통 {x[1]}개" for aid,x in sc["contact_counts"].items())+".")
    f["generation"].append(f"Mol2Mol 유사체 전체 {sc['mol2mol_predictions']}개 GNN·MLP·ADMET 예측을 완료했다.")
    f["analogues"].extend([
        "M2M_CHEMBL7312_0001은 cyclopentanecarboxylate ester와 아미노 알코올 측쇄를 유지하고 tert-butyl N-치환기를 메틸기 있는 에터 연결 트리아졸로 변경했다.",
        "M2M_CHEMBL266979_0002는 cyclopentanone과 하이드록실기를 유지하고 말단 메틸 에스터를 카복실산으로 바꾸며 이중결합을 고리 쪽으로 한 위치 이동했다.",
        "M2M_CHEMBL7312_0010은 tert-butyl 아미노 알코올 에스터를 유지하고 cyclopentane을 두 개의 C=C를 가진 비방향족 7원자 탄소환으로 바꾸며 별도 퓨란을 단일결합으로 연결했다.",
    ])
    ledger_fixture={
        "data":["ChEMBL molecule API의 전체 분자 레코드는 2,921,148개이고 BRAF 활성 기록은 25,898행이었다.",
                "개발 strict469 골격을 제외한 적격 1197개(910개 골격)에서 GNN pIC50 상위 12개, 추가 logS 상위 4개, 무작위 대조 4개를 서로 다른 20개 골격으로 선정했다. Morgan 유사도 0.6 이하, 난수 seed 42를 적용했다.",
                "완화 예비 자료 3,528행/2,755구조와 기존 측정 후향 시범군 3,365구조/2,616골격은 독립 후보와 별개이다. strict는 binding assay(B), confidence 9, single protein, 정확한 등호(=) 및 중복·유효구조·V600E 확인을 적용했다."],
        "models":["ADMET-AI 2.0.1로 예측했다."],
        "leads":["CHEMBL7312의 예측 logS는 더 높다. 높은 pIC50 예측과 낮은 Morgan 유사도는 외삽 불확실성을 시사한다. 두 후보의 단백질 접촉과 5I4 공통 잔기를 비교했다."],
        "generation":["Mol2Mol의 난수 seed는 42였다."],
        "analogues":["전체 입력 22개에서 21개 도킹 성공, 105개 포즈를 얻었다.",
                     "affinity 개선 8행, CNN pose 개선 3행, 두 지표 동시 개선 3행이었다.",
                     "0010의 AMES, hERG, DILI, ClinTox 양성 예측점수가 모두 증가했다."]
    }
    for key,vs in ledger_fixture.items():f[key].extend(vs)
    require(not any(x["missing"] for x in fact_contract_audit(f,b)),"원본 사실 계약 정상 문장 누락")
    for slot,vs in ledger_fixture.items():
        for paragraph in vs:
            test={k:list(v) for k,v in ledger_fixture.items()}
            test[slot].remove(paragraph)
            require(any(x["missing"] for x in fact_contract_audit(test,b)),"원본 사실 카드 누락 미검출: "+paragraph)
    alternative={k:list(v) for k,v in ledger_fixture.items()}
    alternative["data"][1]="개발 자료의 골격과 비중복인 1197개 적격 구조(910개 골격) 중 GNN 12개, 용해도 MLP 4개를 추가로 선정하고 무작위 대조군 4개를 선택했다. 골격은 서로 다른 20종이었다. Tanimoto 상한 0.6, 무작위 시드 42."
    require(not any(x["missing"] for x in fact_contract_audit(alternative,b)),"정상 동의 표현 과잉 차단")
    for slot,phrase in [("data","GNN 상위 12개, 그중 logS 상위 4개를 선택했다."),
        ("data","2,921,148개의 활성 레코드가 있었다."),
        ("analogues","전체 입력은 21개였다."),
        ("docking","rank1 affinity는 최소 경험적 affinity를 갖는 포즈의 점수이다.")]:
        require(statement_mismatches({slot:[phrase]}),"새 사실 모순 미검출: "+phrase)
    for phrase in ["rank1 affinity는 최소 affinity와 항상 같지는 않다.","실제 버전은 매니페스트에서 확인되었다."]:
        require(not statement_mismatches({"docking":[phrase]}) and not explicit_instruction_leak(phrase),"정상 의미 과잉 차단: "+phrase)
    gate="원본 사실 카드 필수 본문 단서 누락 없음"
    revised={k:list(v) for k,v in f.items()}
    revised["data"]=[v.replace("1197","1200") for v in revised["data"]]
    require(prose_checks(f,len(b["references"]),b["analogue_ids"],b)[gate],"완전한 사실 카드 관문 실패")
    require(not prose_checks(revised,len(b["references"]),b["analogue_ids"],b)[gate],"누락된 적격 분모가 실제 검사 관문을 통과")
    blocked=work/"fixture_missing_fact_must_not_exist.docx"
    for slot,paras in revised.items():
        if sum(len(v) for v in paras)<100:paras.append("검사 전용 길이 조건 충족을 위한 모의 부연 문장이다. "*5)
    try:make_doc(b,revised,blocked)
    except ValueError as exc:require(repr(gate)+": False" in str(exc),"누락 사실 외의 조건에서 조립이 중단됨: "+str(exc))
    else:raise ValueError("필수 사실 누락 조립이 허용됨")
    require(not blocked.exists(),"필수 사실 누락 DOCX가 생성됨")
    for sentence in ["CHEMBL7312에는 에스터가 존재한다. 에스터나 아마이드, 케톤을 포함하지 않는다.","CHEMBL7312에는 에스터가 없다."]:
        require(statement_mismatches({"leads":[sentence]}),"작용기 자기모순 미검출")
    for sentence in ["CHEMBL7312는 에스터가 존재하며 메틸 에스터는 없다.","CHEMBL7312는 에스터를 포함한다. 별도 케톤은 없다."]:
        require(not statement_mismatches({"leads":[sentence]}),"정상 작용기 설명 차단")
    require(any(x["slot"]=="generation" for x in source_scope_coverage_issues({"generation":["같은 PubChem RNN prior 가중치에서 BRAF train403 중 293개 SMILES로 2에폭(batch 32, seed 42) 학습을 수행하였다.","공식 Mol2Mol prior 가중치를 사용하여 CPU, 난수 seed 42에서 생성했다."]},b)),"TL/Mol2Mol prior 가중치 seed를 RNN prior sampling으로 오인")
    for sentence in ["각 절에서 이를 구별하여 설명한다.","SMILES는 표 8에 자동 삽입되며","실패 행과 점수 공란을 그대로 유지하며"]:
        require(explicit_instruction_leak(sentence),"최신 작성 지시문 미검출")
    # Regression from report (8): prior weight mention in TL does not satisfy prior sampling.
    rng_bad={"generation":["두 번째는 동일한 PubChem RNN prior에서 BRAF strict train 403 중 pIC50 ≥ 7인 293개 SMILES로 2에폭, 배치 크기 32, seed 42 조건으로 전이학습한 RNN 가중치에서 샘플링했다.","Mol2Mol 조건부 생성 seed 42."]}
    require(any("prior 실제" in x["facts"] for x in source_scope_coverage_issues(rng_bad,b)),"TL 가중치 seed를 prior 샘플링으로 오인")
    rng_good={"generation":["RNN prior 샘플링 seed 42. TL 전이학습 seed 42. Mol2Mol 난수 seed 42."]}
    require(not any(x["slot"]=="generation" for x in source_scope_coverage_issues(rng_good,b)),"올바른 단계별 seed 차단")
    require(not any(x["slot"]=="generation" for x in source_scope_coverage_issues({"generation":["세 생성 실험 모두 공통 seed 42를 사용했다."]},b)),"명시적 공통 seed 과잉 차단")
    require(any("ADMET-AI 실제 추론 환경" in x["facts"] for x in source_scope_coverage_issues({"models":["GCN 학습과 ADMET 추론은 Colab·호스팅 CPU, GNINA 도킹은 Colab GPU, REINVENT4는 GitHub 호스팅 CPU에서 수행되었다."]},b)),"REINVENT CPU를 ADMET CPU로 오인")
    require(not independent_audit_outcome({"conclusion":["111건 독립 검산 중 110건 통과했다."]},b),"부분 통과를 전체 통과로 오인")
    require(not independent_audit_outcome({"conclusion":["111건 독립 검산에서 109건 통과했다."]},b),"부분 통과 수 연결 실패")
    require(not any(x["slot"]=="generation" for x in source_scope_coverage_issues({"generation":["prior와 TL은 공통 seed 42를 사용했다. Mol2Mol 난수 seed 42."]},b)),"두 실험의 명시적 공통 seed 차단")
    require(not independent_audit_outcome({"conclusion":["strict 필터를 통과한 개발 469개. 111건 독립 검산은 저장 자료를 대조한 검사이다."]},b),"필터 통과를 독립 검산 통과로 오인")
    require(independent_audit_outcome({"conclusion":["111건 독립 검산을 모두 통과했다 [16]."]},b),"정상 검산 통과 차단")
    for slot,sentence in [("models","입력은 원자 특징과 결합 특징으로 구성된다."),("models","RL, 임상 검증이나 생성물의 신규 도킹을 수행하지 않았다."),("generation","성공하는 19개 유사체와 같은 실행의 seed 대조 2개를 실제 GNINA 도킹에 투입하였다."),("conclusion","개선 지표가 서로 독립적인 신호임을 보여준다.")]:
        require(statement_mismatches({slot:[sentence]}),"최근 학문적 오류 미검출 "+sentence)
    for slot,sentence in [("models","GCN은 원자 특징과 결합 연결 관계를 사용한다."),("models","prior와 TL에는 GNINA 도킹을 수행하지 않았다."),("generation","20개 유사체와 대조 2개를 도킹에 투입하여 19개 유사체가 성공했다."),("conclusion","두 개선 집합의 교집합은 0으로, 독립성을 입증한 것은 아니다.")]:
        require(not statement_mismatches({slot:[sentence]}),"정상 연구 설명 차단 "+sentence)
    for sentence in ["각 모델은 입력·출력·선정 이유·보완 관계·실제 수행 환경을 연결하여 설명한다.","각 집합의 목적과 규모를 데이터 절에서 구별한다.","각 유사체마다 구조 변화와 지표 상충을 한 문단에 묶어 설명하였으며, 그림이나 수치 표만으로 대체하지 않는다."]:
        require(explicit_instruction_leak(sentence),"최근 작성 지시문 미검출")
    p=work/"fixture_not_submission.docx";make_doc(b,f,p,fixture=True)
    good=verify(b,p,f);require(good["status"]=="PASS_AUTOMATED_ASSETS_ONLY","정상 조립 모의시험 실패 "+str(good))
    layout=good["figure_layout"]
    require(layout["pass"] and len(layout["figures"])==16,"그림 배치 정상 시험 실패")
    d=Document(p);d.inline_shapes[0].width=int(d.inline_shapes[0].width*0.5)
    bad_layout=work/"fixture_bad_layout.docx";d.save(bad_layout)
    layout_result=verify(b,bad_layout,f)
    require(layout_result["status"]=="FAIL" and not layout_result["checks"]["그림 표시 크기·원본 비율 보존"] and layout_result["checks"]["모든 필수 그림 실제 삽입·순서·바이트 일치"],"그림 크기 변경 회귀시험 실패")
    d=Document(p);d.tables[next(i for i,t in enumerate(b["tables"]) if t["title"]=="최종 후보 ID 및 원본 SMILES")].cell(1,1).text="CC(COCc1nc[nH]n1)NCC(O)COC(=O)C1CCCC1"
    for el in d.element.xpath(".//w:drawing"):el.getparent().remove(el)
    bad=work/"fixture_corrupted.docx";d.save(bad);failed=verify(b,bad,f)
    require(failed["status"]=="FAIL" and not failed["checks"]["최종 후보 ID-SMILES 정확 일치"] and not failed["checks"]["모든 필수 그림 실제 삽입·순서·바이트 일치"],"오류 회귀시험 실패")
    d=Document(p)
    for pp in d.paragraphs:
        if "Delaney, J. S." in pp.text:pp.text="잘못된 ESOL 서지";break
    bib=work/"fixture_bad_bib.docx";d.save(bib);bf=verify(b,bib,f)
    require(bf["status"]=="FAIL" and not bf["checks"]["검증 서지 전부 정확 일치"],"서지 오류 회귀시험 실패")
    d=Document(p)
    for pp in d.paragraphs:
        if pp.text.startswith("그림 ") and "affinity 음수" in pp.text:pp.text=pp.text.replace("affinity 음수","affinity 양수");break
    cap=work/"fixture_bad_caption.docx";d.save(cap);cf=verify(b,cap,f)
    require(cf["status"]=="FAIL" and not cf["checks"]["그림 캡션 정확 일치"],"캡션 부호 회귀시험 실패")
    d=Document(p);d.tables[1].cell(1,2).text="999.0000"
    num=work/"fixture_bad_value.docx";d.save(num);nf=verify(b,num,f)
    require(nf["status"]=="FAIL" and not nf["checks"]["원본 표 전체 및 순서 일치"],"수치 변경 회귀시험 실패")
    missing_cites={k:["검사 전용 모의 본문."] for k,h,q in SLOTS}
    require(not prose_checks(missing_cites,len(b["references"]))["절별 필수 문헌 번호 인용"],"인용 누락 회귀시험 실패")
    bad_prose={k:list(v) for k,v in f.items()};bad_prose["leads"].append("실측 활성과 무관하다. CCHEMBL7312 "+ "a"*64)
    lint=prose_checks(bad_prose,len(b["references"]))
    require(not lint["예측 목적 부정 표현 없음"] and not lint["기존 명백한 오타 없음"] and not lint["전체 해시 및 커밋 문자열 없음"],"본문 오류 회귀시험 실패")
    regressions={
        "본문에 중복 제목·수동 캡션 없음":("models","2. 가상 스크리닝 모델 선정 및 평가"),
        "완전히 동일한 본문 문단 반복 없음":("data",f["models"][0]),
        "본문의 전체 유사체 ID가 실제 생성 집합에 존재":("analogues","M2M_CHEMBL7312_0004"),
        "0010의 비융합 furan 구조 오기 없음":("analogues","M2M_CHEMBL7312_0010은 benzofuran이다."),
        "본문에 괄호를 제거한 잘못된 SMILES 입체표기 없음":("leads","CHEMBL266979: C/C=C/C@H1C@H(O)CC(=O)C@@H1."),
        "266979 측쇄의 잘못된 CH2 추가 없음":("leads","CHEMBL266979의 측쇄는 –CH₂–CH₂–CH=CH–CH₂–CH₂–CH₂–C(=O)–O–CH₃이다."),
        "Mol2Mol 아키텍처와 RNN 구분":("generation","세 실험은 모두 같은 RNN 기반 생성 프레임워크를 사용한다."),
        "결론 실제 재학습 및 111개 검산 기재":("conclusion","최신 독립 검산도 일부 통과하였다."),
    }
    content_results={}
    for check,(slot,bad_text) in regressions.items():
        bad_prose={k:list(v) for k,v in f.items()}
        bad_prose[slot].append(bad_text)
        content_results[check]=not prose_checks(bad_prose,len(b["references"]),b["analogue_ids"])[check]
        require(content_results[check],"본문 품질 회귀시험 실패: "+check)
    for slot,wrong in [
        ("docking","총 100개의 rank-1 포즈를 확보했다."),
        ("leads","이차 알코올기가 있는 메틸렌이 연결된다."),
        ("leads","에스터 카보닐(23=C24=O)"),
        ("generation","prior 91개 출력에서 74개가 남았다. 제외된 분자에는 Ro5 위반 18개와 비환형 1개가 포함된다."),
    ]:
        trial={k:list(v) for k,v in f.items()};trial[slot].append(wrong)
        require(not prose_checks(trial,len(b["references"]))["최근 명백한 구조·포즈·prior 수치 오기 없음"],"최근 오기 회귀시험 실패: "+wrong)
    for phrase in ["각 모델을 단순히 나열하지 않고, 왜 선택했는지 설명한다.","초기 실패 기록과 재준비 조건은 그대로 보존한다.","최종 188개 scaffold를 섞지 않는다.","prior 74개까지 전부 도킹했다고 쓰지 않으며 범위를 구분한다.","이 두 값을 혼동하지 않는다."]:
        require(explicit_instruction_leak(phrase),"최근 작성 지시문 검출 실패: "+phrase)
    good_recent={k:list(v) for k,v in f.items()}
    good_recent["docking"].append("전체 100개 포즈 중 rank-1 포즈는 20개다.")
    good_recent["leads"].append("이차 알코올의 CH(OH)는 메틴기이며 에스터 카보닐 탄소는 23번, 산소는 24번이다.")
    good_recent["generation"].extend(["prior 91개에서 Ro5 위반 1개 초과 8개를 제외했다.","TL 77개에서 Ro5 위반 18개와 빈 골격 1개를 제외했다."])
    require(all(prose_checks(good_recent,len(b["references"])).values()),"최근 정상 표현 과잉 차단")
    # MAX 보고서에서 관찰된 오류와 의미가 정확한 대조 문장.
    for slot,bad in [
        ("analogues","0001은 아미노산 알코올 측쇄를 유지한다."),
        ("data","이미 활성·유전체 근거가 있는 개발용 내부 데이터"),
        ("target","화합물 처리에는 RDKit을 사용하였으며[11], 기술자를 계산했다."),
    ]:
        trial={k:list(v) for k,v in f.items()};trial[slot].append(bad)
        require(not prose_checks(trial,len(b["references"]))["아미노 알코올·활성 데이터·RDKit 인용 명백한 오기 없음"],"MAX 과학·인용 오기 검출 실패: "+bad)
    for v in ["발생률 백분율이나 모든 BRAF 변이 질환으로의 확장은 이 연구의 선정 사유로 필요하지 않으므로 포함하지 않았다.","원자 번호는 구조 검산용 색인이며 본문에 나열하지 않는다.","이 구분은 결론에서도 반복하며, 예측값 개선을 실제 약효 개선으로 바꿔 쓰지 않는다.","초기 실패 기록은 생략하지 않고 준비 조건의 중요성을 보여주는 이력으로 남긴다.","최종 보고서는 11 pt 본문으로 20쪽 이내를 목표로 작성하였다.","두 구조만으로 인과적 구조-활성 관계를 검증했다고 쓰지 않는다.","prior 74개나 전이학습 58개까지 모두 도킹하였다고 쓰지 않는다.","rank1 값과 best-affinity 값을 별도 열로 유지해야 하며 한쪽을 다른 쪽으로 대체하지 않는다.","작용기 이름이나 치환 위치를 추측하지 않는다."]:
        require(explicit_instruction_leak(v),"MAX 지시문 검출 실패: "+v)
    good_max={k:list(v) for k,v in f.items()}
    good_max["target"].append("NCI의 흑색종 치료 자료[11]는 표적 치료 배경을 제공한다.")
    good_max["data"].append("변이 주석을 검토한 실측 활성 자료와 분자 구조를 사용했다. RDKit을 사용하였다[15]. 유전체 데이터는 모델 입력에 포함되지 않았다.")
    good_max["analogues"].append("아미노 알코올 측쇄를 유지하며 에터로 연결된 트리아졸을 포함한다. pose 2의 최소 affinity는 rank1 값과 구별된다.")
    good_max["conclusion"].append("선택성은 검증하지 않았고 예측값은 실제 효능을 입증하지 않는다.")
    require(all(prose_checks(good_max,len(b["references"])).values()),"MAX 정상 연구 문장 과잉 차단")
    duplicate_max={k:list(v) for k,v in good_max.items()}
    duplicate_max["models"].append("RF test MAE 0.8318, GCN test MAE 0.8405.")
    duplicate_max["conclusion"].append("RF MAE 0.8318과 GCN MAE 0.8405로 비교하였다.")
    require(any(x["owner"]=="models" for x in topic_repetition_candidates(duplicate_max)),"절 간 의미 중복 검토 후보 누락")
    require(all(prose_checks(duplicate_max,len(b["references"])).values()),"중복 검토 후보를 자동 오류로 처리함")
    # 새 MAX 보고서의 문단 간 모순·작성 행위·상세 중복과 정상 서술의 회귀시험.
    inconsistent={k:list(v) for k,v in good_max.items()}
    inconsistent["generation"].append("Prior와 TL은 같은 RNN이며 Mol2Mol은 Transformer이다. 이 세 생성 접근은 서로 다른 모델 아키텍처를 사용하며 목적이 다르다.")
    require(not prose_checks(inconsistent,len(b["references"]))["Mol2Mol 아키텍처와 RNN 구분"],"세 생성 실험 아키텍처 모순 검출 실패")
    for phrase in [
        "질병 치료 배경과 화합물 처리 도구의 인용은 각각 해당 서지에 연결한다.",
        "GCN이 RF보다 오차가 컸다는 사실을 숨기지 않으며 한계를 언급한다.",
        "데이터 절에서는 각 집합의 규모·목적·단위를 간략히 구별하여 서술한다.",
        "설계 역할에 해당한다는 점을 구분하여 서술한다.",
        "두 구간의 집계이며, 둘을 혼동하지 않는다.",
    ]:
        require(explicit_instruction_leak(phrase),"새 MAX 지시문 검출 실패: "+phrase)
    next_good={k:list(v) for k,v in good_max.items()}
    next_good["generation"].append("세 생성 실험은 두 아키텍처 계열을 사용했다. Prior와 TL은 동일 RNN이며 Mol2Mol은 Transformer이다.")
    next_good["leads"].append("CHEMBL266979는 affinity가 더 음수이고 CNN pose가 더 높으며, 삼차 알코올과 메틸 에스터는 서로 다른 측쇄에 존재한다.")
    next_good["analogues"].append("MAE는 개별 예측 차이의 신뢰구간이 아니다. 실제 약효 개선은 확인되지 않았다.")
    require(all(prose_checks(next_good,len(b["references"])).values()),"새 MAX 정상 연구 문장 과잉 차단")
    next_overlap={k:list(v) for k,v in next_good.items()}
    next_overlap["target"].append("재도킹 RMSD 0.407596 Å를 얻었다.")
    next_overlap["docking"].append("재도킹 RMSD 0.407596 Å이며 실제 포즈 비교를 수행했다.")
    next_overlap["leads"].append("pIC50 10.1425, logS -2.2065, affinity -6.84746, CNN pose 0.7212, AMES 0.0709, hERG 0.2493, DILI 0.0219, QED 0.7179.")
    require({"기준 리간드 재도킹 상세","후보 비교표 상세 수치 재나열"}<={x["topic"] for x in topic_repetition_candidates(next_overlap)},"새 MAX 중복 검토 후보 누락")
    require(all(prose_checks(next_overlap,len(b["references"])).values()),"상세 반복을 자동 실패로 처리함")
    # 21쪽 보고서의 직접 비교·인용·생성 순서 오류와 정상 표현 대조.
    for slot,phrase in [
        ("leads","ADMET 분류점수는 AMES 0.3312, hERG 0.3816, DILI 0.0974, ClinTox 0.1212, QED 0.3981로 CHEMBL7312보다 높다."),
        ("generation","사전학습 RNN 생성 74개, BRAF 전이학습 생성 58개와의 중복을 제외한 결과 74개 고유 구조와 72개 scaffold를 확보하였다."),
        ("generation","PubChem pretrained RNN prior는 공식 원저[8]의 SHA256 해시와 Zenodo record 20701824의 공식 Mol2Mol prior 파일로 확인하였다."),
        ("data","당시 전체 분자 레코드 수는 2,921,148개였으나[9] 일부를 수집했다."),
        ("data","Lipinski Ro5 위반 수[14], Murcko scaffold 존재[10]를 확인했다."),
    ]:
        trial={k:list(v) for k,v in next_good.items()};trial[slot].append(phrase)
        require(not prose_checks(trial,len(b["references"]))["직접 비교·생성 순서·인용 명백한 오기 없음"],"21쪽 보고서 오류 검출 실패: "+phrase)
    for phrase in [
        "성능이 RF보다 낮았다는 사실은 숨기지 않으며 한계를 검토한다.",
        "생성 수 20행과 도킹 성공 19행을 혼동하지 않는다.",
        "치환기 명칭이나 결합 위치를 추측해 붙이지 않는다.",
        "이번 실행의 prepare·build·verify 결과와 과거 실험의 재현성 검증은 서로 구분된다.",
    ]:
        require(explicit_instruction_leak(phrase),"새 지시문 검출 실패: "+phrase)
    final_good={k:list(v) for k,v in next_good.items()}
    final_good["leads"].append("CHEMBL266979의 QED는 0.3981로 CHEMBL7312보다 낮고 독성 양성 예측점수는 더 높다.")
    final_good["generation"].append("RNN prior와 별도 Mol2Mol prior를 이용했다. 이후 Mol2Mol에서 기존 사전학습 RNN 생성 74개, BRAF 전이학습 생성 58개와 중복을 배제하여 20개를 얻었다.")
    final_good["data"].append("당시 ChEMBL API 전체 2,921,148개[16] 중 3,000건을 수집했다. Lipinski Ro5 위반 수[10], Murcko scaffold 존재[9]를 확인했다.")
    final_good["analogues"].append("생성 20행 중 19행이 도킹에 성공했다. 별도 활성 검증은 수행하지 않았다.")
    require(all(prose_checks(final_good,len(b["references"])).values()),"21쪽 보고서 정상 문장 과잉 차단")
    final_overlap={k:list(v) for k,v in final_good.items()}
    final_overlap["target"].extend(["7P3V 2.37 Å와 5I4의 좌표로 포켓을 설정했다.","7P3V의 2.37 Å 구조에는 5I4가 결합해 있다."])
    final_overlap["conclusion"].append("RF 0.8318, GCN 0.8405, MLP 0.8729, ADMET, GNINA, REINVENT 결과를 이용했다.")
    require({"공결정 설명 반복","결론 모델별 성능 재나열"}<={x["topic"] for x in topic_repetition_candidates(final_overlap)},"21쪽 보고서 중복 후보 검출 실패")
    require(all(prose_checks(final_overlap,len(b["references"])).values()),"중복 검토를 자동 실패로 판정함")
    # 최신 MAX 보고서의 전사 오류를 실제 원본값으로 회귀시험한다.
    for slot,phrase,kind in [
        ("analogues","동시 상승 ID는 M2M_CHEMBL7312_00016이다.","analogue_id"),
        ("leads","CHEMBL266979의 SMILES는 "+b["candidate_smiles"]["CHEMBL266979"].replace("\\","\\"*8)+"이다.","candidate_smiles"),
    ]:
        trial={k:list(v) for k,v in f.items()};trial[slot].append(phrase)
        require(any(x["kind"]==kind for x in source_transcription_issues(trial,b)),"원본 전사 회귀시험 실패: "+kind)
        require(not prose_checks(trial,len(b["references"]),b["analogue_ids"],b)["본문 전사값 원본 대조"],"잘못된 원본 전사 통과")
    replay_bad={k:list(v) for k,v in f.items()}
    replay_bad["conclusion"]=["실제 CPU 재학습 MAE RF 0.831796에서 0.830605, GCN 0.840512에서 0.840681, ESOL MLP 0.8729214072에서 0.8729214514, 111개 검산 통과."]
    require(any(x["kind"]=="replay_mae" and x["model"]=="rf" for x in source_transcription_issues(replay_bad,b)),"RF 재학습 원값 오류 미검출")
    swapped={k:list(v) for k,v in f.items()}
    swapped["conclusion"]=["재학습 MAE RF 0.8405 → 0.8407, GCN 0.8318 → 0.8316, ESOL MLP 0.8729 → 0.8729."]
    require(any(x["kind"]=="replay_mae_pair" for x in source_transcription_issues(swapped,b)),"모델별 MAE 교차 전사 오류 미검출")
    rounded={k:list(v) for k,v in f.items()}
    rounded["conclusion"]=["실제 재학습 test MAE는 RF 0.8318 → 0.8316, GCN 0.8405 → 0.8407, ESOL MLP 0.8729 → 0.8729이며 111개 독립 검산을 통과했다."]
    rounded["leads"].append("화학 구조는 표 8을 참조한다. "+b["candidate_smiles"]["CHEMBL266979"]+".")
    rounded["analogues"].append("M2M_CHEMBL7312_0016의 예측값이 상승했다.")
    require(not source_transcription_issues(rounded,b),"합리적 반올림·정상 SMILES·ID 과잉 차단")
    for phrase in ["각 집합의 목적·단위·한계를 보고서에서 구별한다.","초기 실패 기록은 없애지 않고 재시도 이력으로 보존한다.","M2M_CHEMBL7312_0011의 준비 실패와 M2M_CHEMBL7312_0008의 rank-1 양수 affinity는 보존하여 보고한다.","실패·예외도 보존해 보고한다.","검증되지 않은 결합기전·구조활성관계·신규성을 만들어 넣지 않았다."]:
        require(explicit_instruction_leak(phrase),"최신 작성 지시문 미검출: "+phrase)
    for phrase in ["초기 실패 기록은 원본 로그에 보존되어 있다.","0011은 준비 실패로 실제 도킹되지 않았다.","검증되지 않은 결합기전은 본 실험으로 확정할 수 없다."]:
        require(not explicit_instruction_leak(phrase),"정상 연구 결과 과잉 차단: "+phrase)
    # 24쪽 MAX 보고서의 실제 누락과 작성 지시문, 과학적 모순 회귀시험.
    missing_generation={k:list(v) for k,v in f.items()}
    missing_generation["generation"]=["RNN prior 및 TL, Transformer Mol2Mol 출발 구조당 48개 요청, 80→20. 입체표기 기준 총 152개. [8][16]"]
    require({x["kind"] for x in generation_coverage_issues(missing_generation,b)}=={"similarity_excluded","scaffold_excluded","connectivity_total"},"생성 핵심 수치 누락 미검출")
    require(not prose_checks(missing_generation,len(b["references"]),b["analogue_ids"],b)["Mol2Mol 제외 및 전체 생성 집계 기재"],"생성 누락 통과")
    require(not generation_coverage_issues(f,b),"정상 생성 집계 차단")
    repetition={**f,"conclusion":["RF는 fingerprint 기준 모델, GCN은 그래프 입력, MLP는 ESOL, ADMET 104개 열, GNINA RMSD 0.407596, REINVENT Transformer를 사용했다."]}
    require(any(x["topic"]=="결론 모델별 성능 재나열" for x in topic_repetition_candidates(repetition)),"24쪽 결론 재나열 검토 후보 미검출")
    for slot,phrase in [("models","본 프로젝트에서 별도의 생성 모델 학습이나 강화학습을 수행하지는 않았다."),("models","도킹은 Colab 호스팅 GPU에서 수행했고, 사용자 노트북의 16 GB RAM 환경에서는 실행되지 않는다."),("generation","Prior 생성은 기존 BRAF 469개 및 ChEMBL 독립 라이브러리 1,200개와의 중복 제외를 적용했다.")]:
        require(statement_mismatches({slot:[phrase]}),"24쪽 보고서 학술 오류 미검출: "+phrase)
    require(not statement_mismatches({"models":["RNN 가중치를 전이학습했고 별도 Transformer 학습이나 강화학습을 수행하지 않았다.","GNINA는 노트북에서 실행하지 않고 호스팅 GPU를 이용했다."],"generation":["Mol2Mol에서는 기존 BRAF 469개 및 독립 1,200개와 중복을 제외했다."]}),"정상적인 과학적 표현 과잉 차단")
    for phrase in ["각 집합의 규모와 목적을 한 문장으로 구분하여 설명한다.","이 점은 연구방법과 재현성 한계에 명시되어야 한다.","초기 실패 기록은 삭제하지 않고 보고서에 남긴다.","각 유사체마다 구조 변화와 지표 상충을 함께 기술하되, 수치의 전체 재나열보다 의미를 해석하는 데 중점을 둔다.","도킹 성공 19행과 전체 생성 20행의 분모를 구분해야 한다.","하나의 문장으로 '모두 높다'고 해석해서는 안 되며"]:
        require(explicit_instruction_leak(phrase),"24쪽 보고서 지시문 미검출: "+phrase)
    for phrase in ["실패한 7개의 준비 로그가 저장되어 있다.","도킹 성공 19개와 생성 20개를 각각 비교의 분모로 사용하였다.","QED는 더 낮았지만 네 독성 양성 예측 점수는 높았다."]:
        require(not explicit_instruction_leak(phrase),"정상 결과 과잉 차단: "+phrase)
    # Medium 보고서의 잘못된 그림/표 번호, 근거 식별자 및 지시문 회귀시험.
    for slot,phrase in [("data","개발 데이터의 필터링 과정은 그림 1에 나타나 있다."),("docking","실제 GNINA 두 점수 분포는 그림 3에 제시되어 있다."),("leads","두 화합물의 원본 SMILES와 2D 구조는 그림 4에, 주요 예측 및 계산 지표는 표 7에 정리되어 있다."),("analogues","세 유사체의 구조는 실제 구조 비교 그림 6, 7, 8과 대조하였다."),("target","그림 999에 제시되어 있다.")]:
        require(exhibit_reference_issues({slot:[phrase]},b),"그림·표 오류 미검출: "+phrase)
    for slot,phrase in [("data","개발 데이터의 필터링 과정은 그림 4에 나타나 있다."),("docking","GNINA 두 점수 분포는 그림 7에 제시되어 있다."),("leads","원본 SMILES는 표 8, 2D 구조는 그림 8, 예측 및 계산 지표는 표 9에 정리되어 있다."),("analogues","세 유사체의 구조 비교 그림 12–14는 변화 양상을 나타낸다.")]:
        require(not exhibit_reference_issues({slot:[phrase]},b),"정상 그림·표 참조 과잉 차단: "+phrase)
    for slot,phrase in [("data","ChEMBL의 BRAF parent 화합물 CHEMBL5145"),("data","Murcko scaffold 다양성 상위 4개"),("generation","서로 다른 목적과 아키텍처를 가진 세 생성 실험을 수행하였다."),("analogues","도킹에 성공한 19개 연결성 기준 비교에서"),("target","chain B 272개, chain A 258개이다[12]."),("data","초기 완화 자료는 3,528행과 2,755개 구조이다[10].")]:
        require(statement_mismatches({slot:[phrase]}),"Medium 내용 오류 미검출: "+phrase)
    for phrase in ["이 생성 결과 및 프로젝트 실험 집계는 [16]에 연결한다.","확인되지 않은 치환기 이름이나 결합 위치는 추정하지 않는다.","pose 2의 더 음수인 값을 rank1 값으로 바꾸어 보고하지 않는다."]:
        require(explicit_instruction_leak(phrase),"Medium 지시문 미검출: "+phrase)
    require(not detail_coverage_issues(f,b) and len(detail_coverage_issues({},b))==34+len(science_coverage_issues({},b)),"필수 식별자 검사 실패")
    # 20쪽 보고서의 실제 오류와 정상 표현 회귀시험.
    bad20={"leads":["CHEMBL7312의 logS는 CHEMBL266979보다 높고(용해도 예측 우위), QED와 네 독성 양성 예측점수도 모두 CHEMBL266979보다 낮다."],"data":["적격 2,541건(910개 scaffold)을 얻었다."],"docking":["그 7개에 재준비를 적용해 7개 전부 GNINA 성공에 도달, 중간 누계 16개 성공/4개 잔여가 되었다."]}
    require({x["kind"] for x in comparison_direction_issues(bad20,b)}=={"lead_comparison_direction","scaffold_stage"},"20쪽 비교 방향/골격 연결 미검출")
    require(any(x["kind"]=="docking_retry_contradiction" for x in stage_role_issues(bad20,b)),"20쪽 재시도 모순 미검출")
    good20={"leads":["CHEMBL7312의 logS와 QED는 CHEMBL266979보다 높고 네 독성 양성 예측점수는 CHEMBL266979보다 낮다."],"data":["최종 1,200개/912개 골격과 도킹 전 적격 1,197개(910개 골격)."],"docking":["7개 모두 재준비에 성공했고 중간 누계 16개 성공/4개 잔여가 되었다."]}
    require(not comparison_direction_issues(good20,b) and not any(x["kind"]=="docking_retry_contradiction" for x in stage_role_issues(good20,b)),"정상 비교와 준비 성공 과잉 차단")
    require(not restored_result_coverage(f,b) and len(restored_result_coverage({},b))==6,"20쪽 연구 내용 누락/정상 근거 검사 실패")
    swapped20={"analogues":["affinity 개선 13행(12개 연결성), CNNaffinity 상승 8행(7개 연결성).","동일 실행 seed: CHEMBL7312 affinity -7.74104, CNN pose 0.8245; CHEMBL266979 affinity -6.84746, CNN pose 0.7212."]}
    require(len([x for x in restored_result_coverage(swapped20,b) if x["slot"]=="analogues"])==4,"지표·대조 ID 간 교차 전사 미검출")
    for sentence in ["초기 실패 기록은 삭제하지 않는다.","도킹 전 12/4/4 선정과 도킹 후 기준을 구분한다.","두 방향을 하나의 문장으로 묶어 모두 높다고 해석하면 안 된다."]:
        require(explicit_instruction_leak(sentence),"20쪽 작성 지시문 미검출")
    require(exhibit_reference_issues({"analogues":["동시 예측 상승 4행은 0015와 0016을 포함한다(그림 15, 그림 16)."]},b),"20쪽 그림 참조 오류 미검출")
    # 19쪽 결과에서 새로 발견된 실제 오류. 정상 동의 표현 및 기존 회귀시험도 유지.
    bad19={"conclusion":["ChEMBL 실측 IC50 자료에서 엄격 필터로 선별한 469개 개발 구조로 학습한 RF·GCN·ESOL MLP 중, 동일 held-out test45에서 RF가 더 양호했다."],"generation":["세 생성 실험으로 수행했으며, 각각 목적·아키텍처·입력이 다르다."],"docking":["완화 조건은 CEMBL266979, CEMBL7312와 CHEMBL6502가 통과했다."],"analogues":["M2M_CHEMBL7312_0010은 cyclopentane 고리 외측 에스터 측쇄가 furan 함유 방향족 측쇄로 크게 변경되었다.","M2M_CHEMBL266979_0002는 말단 메틸 에스터 측쇄의 Z 이중결합 이후 부분이 단축되어 acid 말단으로 변경되었다."]}
    require({x["kind"] for x in science_source_issues(bad19,b)}=={"model_data_assignment","architecture_assignment","chembl_id_spelling","analogue_structure_contradiction"},"19쪽 원본 대조 오류 미검출")
    require(not science_source_issues(f,b),"19쪽 정상 원본 설명 과잉 차단")
    require(not science_coverage_issues(f,b),"19쪽 구조/누락 검사 정상 본문 거부")
    require(any("0010" in x["facts"] for x in science_coverage_issues(bad19,b)),"0010 구조 설명 누락 미검출")
    require(not science_source_issues({"conclusion":["BRAF 활성 자료로 RF와 GCN을 학습했고 ESOL MLP는 별도 용해도 자료로 학습했다."]},b),"정상 분리 학습 차단")
    for sentence in ["3IDP를 wild-type 대조구조로 부르지 않는다.","계산 자원 선택도 모델 구성과 분리해 설명한다.","세 도킹 동시 개선 유사체의 구조 변화와 지표 상충을 각각 설명한다."]:
        require(explicit_instruction_leak(sentence),"19쪽 작성 지시문 미검출")
    require(not explicit_instruction_leak("3IDP는 이번 실험에서 WT 대조 구조로 사용되지 않았다."),"실제 연구 범위 과잉 차단")
    require(exhibit_reference_issues({"generation":["전체 세 생성 집합의 입체표기 합계는 152개이다(그림 11)."]},b),"19쪽 prior 그림 오기 미검출")
    # 23-page report: exact ID, method meaning and avoidable repetition; no layout change.
    bad23={"data":["선정 시 scaffold당 최대 2개, scaffold 간 최대 유사도 0.6, 난수 seed 42를 적용하였다."],"generation":["ChemL7312 유래 13개, CHEMBL266979 유래 7개."],"analogues":["rank1 affinity가 더 음수(음수 방향으로 더 큰 값, 즉 수치상 더 낮은 친화도)인 유사체가 8행이다."]}
    require({"pilot_similarity_reference","pilot_scaffold_quota","chembl_id_spelling","affinity_direction_meaning"}<={x["kind"] for x in science_source_issues(bad23,b)},"23쪽 학문적 오류 미검출")
    good23={"data":["ChEMBL 3,000개에서 Ro5 위반 수, ID 문자열 순으로 골격당 최대 2개를 골라 1,200개 라이브러리를 구성했다. 후보와 strict469 개발 분자의 최대 Morgan 유사도 0.6 이하 및 서로 다른 20개 골격을 도킹 대상으로 선정했다."],"generation":["CHEMBL7312 유래 13개, CHEMBL266979 유래 7개."],"analogues":["rank1 affinity 계산 점수가 더 음수일수록 계산상 유리한 방향이며 실측 친화도의 증명은 아니다."]}
    require(not science_source_issues(good23,b),"정상 실험 방법과 ID 과잉 차단")
    require(science_source_issues({"generation":["M2M_ChemL7312_0001"]},b),"유사체 전체 ID 오타 미검출")
    for sentence in ["세부 제외 사유를 정원·상한별로 분해하지 않는다.","두 방향을 하나로 묶어 모두 높다고 해석해서는 안 된다.","모든 절에서 일관되게 유지되어야 한다.","보고서 본문에서 짧게 언급하되 해시 문자열 전체는 저장소에 둔다.","그림만으로 대체하지 않는다.","이 해석은 압축 후에도 유지한다."]:
        require(explicit_instruction_leak(sentence),"23쪽 작성 지시문 미검출")
    for sentence in ["후보의 생물학적 활성을 입증하지 못했다.","세 유사체는 서로 다른 구조 변화를 보였다.","제외 사유별 세부 집계는 확인되지 않았다."]:
        require(not explicit_instruction_leak(sentence),"정상 학술 서술 차단")
    long23={"models":["RNN 생성 74개, train 293개, batch 32로 생성 58개, Mol2Mol 20개."],"generation":["RNN 생성 74개, train 293개, batch 32로 생성 58개, Mol2Mol 20개. 총계 152개, 연결성 150개."],"docking":["초기 13개 성공/7개 준비 실패, 중간 16개, 최종 20개, 100 poses."],"conclusion":["RNN prior 74개, TL 58개, Mol2Mol 20개, 합계 152개와 150개.","13개 성공/7개 실패, 16개, 20개 성공, 100 poses."],"target":["가"*17000]}
    require(len(redundant_catalog_issues(long23))==3,"23쪽 장문 상세 반복 미검출")
    long23["models"]=["RNN과 Transformer를 이용해 구조 탐색을 확장했다."]
    long23["conclusion"]=["두 후보의 예측과 도킹 결과는 서로 상충하며 실제 효능 확인이 필요하다."]
    require(not redundant_catalog_issues(long23),"글자 수만으로 차단하거나 정상 종합 결론 과잉 차단")
    require(exhibit_numbers("그림 1·2·3, 표 1·2·3","그림")=={1,2,3},"자료 번호 묶음 처리")
    # 다음 Medium 21쪽 보고서의 결론·표적·포즈·상충 해석 및 누락/참조 회귀시험.
    for slot,phrase in [
        ("conclusion","엄격한 필터로 확보한 469개 BRAF V600E 활성 구조에서 RF·GCN·ESOL MLP를 학습·평가했고"),
        ("data","독립 스크리닝 대상의 parent 표적 ID는 CHEMBL5145이며"),
        ("docking","전체 pose 수는 100개, 화합물당 rank1 pose는 20개이며"),
        ("analogues","모든 사례에서 활성·용해도 예측 방향이 도킹 방향과 일치하지 않는다.")]:
        require(statement_mismatches({slot:[phrase]}),"새 Medium 학술 오류 미검출: "+phrase)
    for slot,phrase in [
        ("conclusion","469개 BRAF V600E 활성 구조에서 RF·GCN을 학습하고, ESOL MLP는 별도 용해도 자료를 학습했다."),
        ("data","BRAF parent 표적 ID는 CHEMBL5145이며 독립 스크리닝 대상은 기존 측정 스냅샷과 비중복이다."),
        ("docking","화합물당 rank1 pose는 1개, 전체 20개이다."),
        ("analogues","0001의 logS는 상승했으나 모든 평가 지표가 일관되게 개선된 것은 아니다.")]:
        require(not statement_mismatches({slot:[phrase]}),"정상 과학적 표현 과잉 차단: "+phrase)
    for phrase in ["3IDP를 야생형 대조 구조로 부르지 않는다.","사전등록된 기준이라고 쓰지 않는다."]:
        require(explicit_instruction_leak(phrase),"새 Medium 지시문 미검출: "+phrase)
    for phrase in ["해당 임계값은 사후 탐색적 분류 기준이며 사전등록된 임상 판정선이 아니다.","3IDP는 이 실험의 대조 구조로 사용하지 않았다."]:
        require(not explicit_instruction_leak(phrase),"정상적인 연구 사실 과잉 차단: "+phrase)
    require(not exhibit_coverage_issues(f,b) and len(exhibit_coverage_issues({},b))==12,"관련 절 핵심 그림·표 참조 검사 실패")
    require(citation_style_review({"data":["자료 [16]와 결과 [16]. [1][13]"]}),"인용 문체 검토 후보 미검출")
    require(not citation_style_review({"data":["자료 [16], 단백질 [12] 및 구조 [13]."]}),"정상 인용 문체 과잉 검토")
    require(any(x["topic"]=="유사체 0010 구조 반복" for x in topic_repetition_candidates({"analogues":["0010은 별도 퓨란 치환 구조다.","0010의 퓨란은 단일결합으로 연결된다."]})),"같은 절의 구조 중복 검토 후보 미검출")
    # Latest Medium regression: wrong seed/chemistry, individual panel references, instructions, citations.
    for slot,phrase in [
        ("leads","이 구조에는 별도의 케톤, 메틸 에스터, 에터 작용기가 없고, 이중결합도 없다."),
        ("analogues","이들은 각각 다른 출발 구조에서 유래한다.")]:
        require(statement_mismatches({slot:[phrase]}),"새 학술 오류 미검출: "+phrase)
    require(not statement_mismatches({"leads":["별도의 케톤이나 메틸 에스터는 없고, 탄소–탄소 이중결합도 없다."],"analogues":["0001과 0010은 같은 seed에서 유래한다."]}),"정상 구조 표현 차단")
    for slot,phrase in [
        ("analogues","M2M_CHEMBL7312_0001은 측쇄를 바꿨다. 이 행의 구조 (그림 12, 그림 14)."),
        ("analogues","M2M_CHEMBL266979_0002의 이중결합이 이동했다 (그림 13, 그림 14)."),
        ("analogues","0008의 최소 affinity는 pose 2이다 (그림 14)."),
        ("generation","이는 prior 74개, TL 58개, Mol2Mol 20개의 단순 합과 일치한다 (그림 11)."),
        ("docking","GNINA 두 점수 비교와 2D 구조는 함께 제시한다 (그림 7).")]:
        require(exhibit_reference_issues({slot:[phrase]},b),"개별 그림 참조 오류 미검출: "+phrase)
    for slot,phrase in [
        ("analogues","0001의 구조는 그림 12, 지표 상충은 그림 16에 있다."),
        ("analogues","0001과 0010의 구조는 그림 12와 그림 14에 있다."),
        ("analogues","0008의 최소 affinity는 표 12에 있다."),
        ("generation","사전학습 RNN의 생성 구조 예시는 그림 11에 있다.")]:
        require(not exhibit_reference_issues({slot:[phrase]},b),"정상 그림 참조 차단: "+phrase)
    for phrase in ["실제 해시 문자열 전체는 저장소 감사 기록에 둔다.","본 프로젝트에서 수행하지 않은 강화학습이나 보상 최적화를 수행했다고 기술하지 않는다.","최종 보고서의 자동 표 13개·그림 16개·서지 16건, 본문 11pt·20쪽 이내 판정은 별도 검사 기록으로 확인한다."]:
        require(explicit_instruction_leak(phrase),"새 지시문 미검출: "+phrase)
    require(redundant_smiles_issues({"leads":["SMILES "+b["candidate_smiles"]["CHEMBL7312"]]},b),"전체 SMILES 중복 미검출")
    require(not redundant_smiles_issues({"leads":["측쇄 O–CH2–CH(OH)–CH2–NH와 [C@H] 표기는 구조 근거이다."]},b),"정상 구조 일부 설명 차단")
    test_cites=Document(); original="구조 [1] [13]. 입체표기 [C@H], 연구 [16]."
    pp=add_cited_paragraph(test_cites,original)
    require(pp.text==original and body_citations_superscript([pp]),"위첨자 인용 또는 원문 보존 실패")
    [r for r in pp.runs if r.font.superscript][0].font.superscript=False
    require(not body_citations_superscript([pp]),"위첨자 훼손 미검출")
    require(not core_coverage_issues(f,b) and len(core_coverage_issues({},b))==5,"필수 연구 사실 누락 회귀시험")
    require(statement_mismatches({"generation":["입체표기 기준 152개, 연결성 기준 150개이다. 이는 prior 74 + TL 58 + Mol2Mol 20의 합이다."]}),"연결성 집계 모호성 미검출")
    require(not statement_mismatches({"generation":["입체표기 기준 152개는 74+58+20의 합이고, 연결성 기준 150개는 중복 제거 결과이다."]}),"정상 집계 차단")
    require(statement_mismatches({"conclusion":["최신 독립 검산은 원본 파일·무결성 검사·Solar 작성 전 검사·GNINA 파일·포즈·Mol2Mol 검사 등 111건을 통과했다."]}),"111건 범위 혼합 미검출")
    require(not statement_mismatches({"conclusion":["최신 독립 파생 근거 검산은 111건 통과했다. Solar 작성 전 검사는 별도 이력이다."]}),"정상 검산 설명 차단")
    for phrase in ["각 모델의 입력과 출력, 선정 이유, 다른 모델과의 보완 관계, 실제 계산 환경을 함께 설명한다.","세 유사체의 구조 변화와 지표 상충을 각각 설명한다.","실제 해시 무결성 검증 사실은 저장소 기록에 둔다.","결론에서도 RF·GCN은 BRAF 개발 데이터, ESOL MLP는 별도 ESOL 데이터라는 차이를 유지한다."]:
        require(explicit_instruction_leak(phrase),"22쪽 보고서 작성 지시문 미검출")
    require(not explicit_instruction_leak("두 prior의 해시 무결성을 검증하였다. 예측값은 실측값이 아니다."),"정상 연구 사실 차단")
    overlap22={"conclusion":["RF fingerprint, GCN 그래프, ESOL MLP 기술자, ADMET-AI, GNINA, REINVENT4를 사용했다.","0001의 측쇄와 0002의 메틸 에스터, 0010의 퓨란을 비교했다."],"analogues":["0010은 AMES 및 hERG가 상승했다.","0010의 hERG와 DILI가 증가했다."]}
    require({"결론 모델별 입력·역할 재소개","결론 개별 유사체 구조 재소개","유사체 0010 독성 비교 반복"}<={x["topic"] for x in topic_repetition_candidates(overlap22)},"22쪽 반복 위치 미검출")
    overlap22["models"]=["RF fingerprint, GCN 그래프, ESOL MLP 기술자, ADMET-AI, GNINA, REINVENT4."]
    overlap22["analogues"].append("0001의 측쇄와 0002의 메틸 에스터, 0010의 퓨란을 비교했다.")
    require(len(redundant_catalog_issues(overlap22))==2,"담당 절 상세 재소개 검출 실패")
    overlap22["conclusion"]=["여섯 계산 요소가 상호 보완되었으나, 세 유사체에서 활성 예측과 도킹 점수의 개선은 일치하지 않았다."]
    require(not redundant_catalog_issues(overlap22),"정상 결론 종합 차단")
    require(not method_coverage_issues(f,b) and len(method_coverage_issues({},b))==4,"방법 세부 누락 회귀시험")
    require(explicit_instruction_locations({"leads":["원본 실험 결과와 대조했다. 두 화합물의 ID는 표 8에 자동 삽입된다. 실제 약효를 검증했다는 뜻은 아니다."]})[0]["matched_sentences"]==["두 화합물의 ID는 표 8에 자동 삽입된다."],"지시문 위치 오판")
    require(exhibit_reference_issues({"analogues":["GNN pIC50와 logS 동시 상승은 4행이다 (그림 15)."]},b),"예측·도킹 그림 혼동 미검출")
    require(not exhibit_reference_issues({"analogues":["rank1 affinity 및 CNN pose의 변화량은 그림 15에 나타난다."]},b),"정상 도킹 그림 차단")
    wrong8={"data":["비소분자 / 구조 문제 47개, BRAF 중복 134개, Ro5 위반 243개, 빈 골격 29개를 제외했다.","binding assay 조건을 적용하여 IC50 11,017행을 선택했다."],"models":["GNINA는 도킹 도구이다[8].","ADMET-AI는 추론 플랫폼이다[6][7].","REINVENT4는 Loeffler 등이 발표한 분자 생성 프레임워크이다[9]."],"analogues":["0010은 비방향족 7원소 탄산고리다."]}
    require(len(linked_fact_issues(wrong8,b))==7,"8번 보고서 원본 연결 오류 미검출")
    require(not linked_fact_issues({"data":["비소분자 47개, 구조 문제 134개, BRAF 중복 6개, Ro5 위반 2개 이상 243개, 빈 골격 29개를 제외했다."],"models":["GNINA는 도킹 도구이다[7].","ADMET-AI는 추론 플랫폼이다[6].","REINVENT4는 분자 생성 프레임워크이다[8]."],"analogues":["0010은 비방향족 7원자 탄소 고리다."]},b),"정상 원본 연결 차단")
    for sentence in ["원본 실험 결과와 대조하며 분석하였다.","실제 약효를 검증했다는 뜻은 아니다."]:
        require(not explicit_instruction_leak(sentence),"정상 문장 과잉 차단")
    for sentence in ["데이터 절에 각각의 규모와 목적을 간결하게 포함한다.","두 화합물의 ID는 표 8에 자동 삽입된다.","실제 해시 문자열 전체는 저장소 기록에 둔다."]:
        require(explicit_instruction_leak(sentence),"8번 보고서 지시문 검출 실패")
    # 최신 보고서의 실증 회귀: 숫자 자체가 맞아도 단계의 연결 오류를 검출.
    wrong_stage={"data":["적격 2,541건에서 비소분자 47건, 구조 문제 134건, 기존 BRAF 측정 화합물 중복 6건, Ro5 위반 2개 이상 243건, 빈 골격 29건을 제외하고 최종 1,200개 분자를 선정하였다."]}
    require(linked_fact_issues(wrong_stage,b),"적격 단계 오류 검출 실패")
    require(not linked_fact_issues({"data":["최초 3,000건에서 비소분자 47건, 구조 문제 134건, BRAF 중복 6건, Ro5 위반 2개 이상 243건, 빈 골격 29건을 제외해 적격 2,541건을 얻었다. 적격 2,541건에서 정렬 및 골격당 최대 2개 규칙으로 1,200개를 선정했다."]},b),"정상 필터 흐름 차단")
    require(review_items(wrong_stage,b),"원본 연결 오류 검토 위치 누락")
    require(statement_mismatches({"data":["모델 입력은 화합물의 구조와 변이 주석을 반영한 실측 활성값이다."]}),"입력/목표값 혼동 미검출")
    require(not statement_mismatches({"data":["분자 구조는 모델 입력이며 실측 pIC50는 학습 목표값이다. 변이 주석은 선별 조건이다."]}),"정상 입력/목표 설명 차단")
    require(not source_scope_coverage_issues(f,b) and len(source_scope_coverage_issues({},b))==6,"ADMET 범위·prior seed 누락 회귀시험")
    require(source_scope_coverage_issues({"generation":["PubChem prior 가중치를 전이학습했다. TL seed 42, Mol2Mol seed 42."]},b),"TL seed가 prior를 잘못 대체")
    require(any(x["slot"]=="generation" for x in source_scope_coverage_issues({"generation":["BRAF V600E train-only 전이학습은 PubChem RNN prior 가중치를 293개 SMILES로 2 epochs, batch 32, seed 42로 추가 학습하였다."]},b)),"TL 가중치 설명의 seed를 prior 샘플링으로 잘못 판정")
    require(b["method_evidence"]["rank1_extrema"]["affinity"]["id"].endswith("_0010") and b["method_evidence"]["rank1_extrema"]["cnn_pose"]["id"].endswith("_0002") and b["method_evidence"]["rank1_extrema"]["n"]==19,"전체 도킹 성공 집합 최대 개선 검산 실패")
    for sentence in ["CH(OH)의 탄소를 CH2 메틸렌으로 기술하지 않으며, 아민은 질소 작용기다.","실제 SHA-256 해시 문자열은 보고서 본문이 아닌 저장소 기록에 보존한다.","prior 74개와 TL 58개까지 모두 GNINA 도킹을 수행했다고 쓰지 않는다.","본문에서 pose 2의 더 음수인 affinity로 대체하지 않는다."]:
        require(explicit_instruction_leak(sentence),"최신 지시문 미검출: "+sentence)
    for sentence in ["CH(OH)는 메틴기이고 CH2는 메틸렌기이다.","prior와 TL에는 GNINA 도킹을 수행하지 않았다.","실제 약효를 검증했다는 뜻은 아니다.","두 가중치의 SHA-256 해시 검증을 별도로 수행하였다."]:
        require(not explicit_instruction_leak(sentence),"정상 연구 사실 과잉 차단: "+sentence)
    repeated={"data":["BRAF train 403, validation 21, test 45."],"models":["ESOL train 1,020, validation 60, test 36."],"generation":["prior 96→91→74, TL 80→77→58, Mol2Mol 96→80→20."],"conclusion":["RF 403/21/45, ESOL 1,020/60/36.","prior 96→91→74, TL 80→77→58, Mol2Mol 96→80→20."]}
    require(len(redundant_catalog_issues(repeated))==2,"실제 반복 카탈로그 미검출")
    repeated["conclusion"]=["RF와 GCN은 BRAF 활성, MLP는 별도 ESOL 용해도 자료 학습. 세 생성 실험으로 구조 탐색을 확장했다."]
    require(not redundant_catalog_issues(repeated),"정상 종합 결론 차단")
    # 올바른 부정 표현 및 정상 입체표기는 차단하지 않는다.
    if b["method_evidence"].get("docking_stages"):
        stage_bad={"docking":["초기 13개가 GNINA 이전에 준비 실패로 중단되었다."]}
        stage_good={"docking":["초기 13개 성공, 7개 준비 실패. 중간 누적 16개 성공, 4개 실패. 최종 20개 성공, 0개 실패."],"data":ledger_fixture["data"]}
        require(any(x["kind"]=="docking_stage_role" for x in stage_role_issues(stage_bad,b)),"초기 성공/실패 반전 탐지 실패")
        require(not stage_role_issues(stage_good,b),"정상 단계별 수치 과잉 차단")
    require(local_analogue_figure_issues({"analogues":["그림 12는 Mol2Mol rank1 도킹 변화량, 그림 16의 0001 구조 비교이다."]},b),"그림별 주제 교차 오류 미검출")
    require(not local_analogue_figure_issues({"analogues":["그림 15는 Mol2Mol rank1 도킹 변화량, 그림 16은 지표 상충을 보여준다. 그림 12의 0001 구조 비교이다."]},b),"정상 그림 참조 과잉 차단")
    require(explicit_instruction_leak("GCN의 낮은 성능을 가리지 않으며 결과를 설명한다.") and not explicit_instruction_leak("GCN의 낮은 성능은 외삽 불확실성을 시사한다."),"작성 지시/과학적 해석 구분 실패")
    good_prose={k:list(v) for k,v in f.items()}
    good_prose["analogues"].append("M2M_CHEMBL7312_0010은 융합 벤조퓨란이나 벤젠 고리가 아니다.")
    good_prose["leads"].append("입체표기 예: [C@H]1[C@H](O)CC(=O)[C@@H]1.")
    good_checks=prose_checks(good_prose,len(b["references"]),b["analogue_ids"])
    require(all(good_checks.values()),"정상 구조 및 인용 허용 회귀시험 실패: "+str(good_checks))
    require(wrong_0010_furan("0010은 벤조퓨란이다. 벤조퓨란이 아니다."),"긍정 오기와 부정 표현 혼재 검출 실패")
    good_prose["analogues"].extend(["0010은 융합 benzofuran이나 benzene 고리가 아니다.","0010은 benzofuran 구조가 아닌 비융합 furan 치환 구조이다."])
    good_prose["leads"].extend(["CHEMBL266979의 고리와 에스터 카보닐 사이에는 네 개의 메틸렌기가 존재한다.","CHEMBL266979의 Z 이중결합과 ester carbonyl 사이에 정확히 두 개의 methylene이 개재한다."])
    good_prose["conclusion"].append("예측값은 실측 활성과 무관한 것이 아니라 실험 자료로 학습한 회귀 결과이다.")
    require(all(prose_checks(good_prose,len(b["references"]),b["analogue_ids"]).values()),"정상 표현 과잉 차단")
    bad_side={k:list(v) for k,v in f.items()}
    bad_side["leads"].append("CHEMBL266979의 methyl ester 측쇄는 Z 이중결합을 포함하고 고리와 ester carbonyl 사이에 정확히 두 개의 methylene이 개재한다.")
    require(not prose_checks(bad_side,len(b["references"]))["266979 측쇄의 잘못된 CH2 추가 없음"],"측쇄 구간 혼동 회귀시험 실패")
    # 최근 보고서에서 재발한 기준 모델·누락·문체의 근거 전달 확인.
    require(any(row[0]=="ESOL 학습 평균 예측 기준 test MAE" and row[1]=="1.6374" for t in b["tables"] for row in t["rows"]),"ESOL 기준 모델 표 회귀시험 실패")
    require(any(row==["개발","strict V600E 행 / assay / 문헌","499 / 74 / 57"] for t in b["tables"] for row in t["rows"]),"strict 출처 집계 표 회귀시험 실패")
    require(any(x["slot"]=="target" and "V600E" in x["facts"] for x in b["focused_review"]),"타겟 발생 범위 검토 근거 누락")
    require(any(x["slot"]=="generation" and {"20701824","12","48"}<=set(x["anchors"]) for x in b["focused_review"]),"Mol2Mol 출처·제외 근거 누락")
    meta_review={k:list(v) for k,v in f.items()}
    meta_review["models"].append("모든 모델을 사용자 노트북에서 학습했다고 단정하지 않는다.")
    meta_review["target"].append("BRAF 변이 전체와 V600E 변이 유형의 빈도를 구분하지 않으며, 단백질 식별 출처와 구조 감사 기록을 인용한다.")
    meta_review["generation"].append("공식 체크포인트 출처를 본문에 간단히 언급한다.")
    require({x["slot"] for x in review_items(meta_review,b) if x.get("sentence_candidates")} >= {"models","target","generation"},"작성 지시문 검토 단서 회귀시험 실패")
    require(not prose_checks(meta_review,len(b["references"]),b["analogue_ids"])["명백한 보고서 작성 지시문 노출 없음"],"반복된 작성 지시문 검출 실패")
    for v in ["숨기지 않아야 할 예외로 0008을 설명한다.","14개도 미사용이었다고 설명하면 잘못이다.","전체 구간과 이중결합 이후 구간을 혼동하지 않는 것이 중요하다.","다른 아키텍처로 부풀리지 않는다.","생성 매니페스트가 성공으로 저장되었을 때에만 보고한다."]:
        require(explicit_instruction_leak(v),"명시적 지시문 검출 실패: "+v)
    for v in ["실측 활성 개선으로 단정하지 않는다.","도킹은 측정 결합 에너지가 아니다.","유사체의 준비 실패는 화학적 불가능성을 입증하지 않는다.","연구 범위에 포함되지 않은 실험은 수행하지 않았다."]:
        require(not explicit_instruction_leak(v),"정상 과학적 한계 과잉 차단: "+v)
    too_long={k:list(vs) for k,vs in f.items()};too_long["models"].append("가"*(BODY_REVIEW_THRESHOLD+1))
    require(prose_budget(too_long)["status"]=="REVIEW_REPETITION_AND_COVERAGE_NOT_AUTOMATIC_FAILURE","본문 분량 초과 검토 표시 실패")
    require(all(prose_checks(too_long,len(b["references"]),b["analogue_ids"]).values()),"글자 수 자체로 정상 본문을 차단함")
    require(prose_budget(f)["status"]=="WITHIN_GUIDANCE","정상 본문 분량 검토 실패")
    bad_meta={k:list(v) for k,v in f.items()}
    bad_meta["leads"].append("두 화합물의 2D 구조는 원본 SMILES와 함께 보고서에 자동 삽입된다.")
    require(not prose_checks(bad_meta,len(b["references"]))["명백한 보고서 작성 지시문 노출 없음"],"작성 지시문 회귀시험 실패")
    require(any(x["missing_numeric_or_version_hints"] for x in review_items(f,b)),"누락 검토 단서 회귀시험 실패")
    missing_replay={k:list(v) for k,v in f.items()};missing_replay["conclusion"]=f["conclusion"][:1]
    require(not prose_checks(missing_replay,len(b["references"]))["결론 실제 재학습 및 111개 검산 기재"],"재현성 누락 회귀시험 실패")
    # 21쪽 보고서의 정확한 실패 문구 + 정상 대안, 핵심 해석 삭제 회귀.
    require(statement_mismatches({"docking":["총 100개 poses(후보당 rank1 20개)를 확보하였다."]}),"후보당 rank1 오기 미검출")
    require(not statement_mismatches({"docking":["전체 100개 poses, 후보당 rank1 1개로 총 20개이다."]}),"정상 rank1 구분 차단")
    require(statement_mismatches({"analogues":["즉 affinity와 CNN pose가 가장 크게 개선된 반면 활성·용해도 예측은 불리해졌다."]}),"복수 지표 최대 개선 오류 미검출")
    require(statement_mismatches({"analogues":["이는 순위 기반 점수와 실제 최소 에너지의 차이를 보여주는 예외이다."]}),"계산 점수/실제 에너지 오류 미검출")
    require(not statement_mismatches({"analogues":["0008 pose2의 최소 affinity는 계산 점수이며 실제 결합 에너지가 아니다."]}),"정상 에너지 한계 차단")
    require(not protected_interpretation_issues(f,b),"정상 핵심 해석 차단")
    missing_interp={k:list(v) for k,v in f.items()}
    missing_interp["analogues"]=[v for v in f["analogues"] if "test MAE" not in v]
    require(any("동시 상승" in x["facts"] for x in protected_interpretation_issues(missing_interp,b)),"압축 중 MAE 해석 누락 미검출")
    require(prose_checks(missing_interp,len(b["references"]),b["analogue_ids"],b)["필수 표적 및 생성 가중치 식별자 기재"] is False,"핵심 해석 누락 build 관문 미검출")
    require(not prose_checks({"models":["CND pose"]},len(b["references"]))["기존 명백한 오타 없음"],"CNN pose 오타 미검출")
    require(not explicit_instruction_leak("실제 결합 에너지를 입증한 것은 아니다."),"정상 과학 한계 차단")
    require(page_status("Microsoft Word",20)=="PASS_WORD_PAGE_COUNT_ONLY" and page_status("Microsoft Word",21)=="REVISION_REQUIRED" and page_status("LibreOffice",17)=="PASS_COMPATIBILITY_MARGIN_ONLY" and page_status("LibreOffice",18)=="REVISION_REQUIRED" and page_status(None,None)=="UNVERIFIED","렌더러별 페이지 판정 회귀시험 실패")
    # Regression: a 19-page compatibility PDF cannot silently pass a DOCX submission.
    mixed={"status":"REVISION_REQUIRED","pdf":{"status":"PASS_PDF_PAGE_COUNT_ONLY"}}
    require(not submission_page_pass(mixed) and submission_page_pass(mixed,True),"DOCX/PDF 분리 페이지 관문 실패")
    require(not submission_page_pass({"status":"UNVERIFIED","pdf":{"status":"PASS_PDF_PAGE_COUNT_ONLY"}}),"Word 미확인 DOCX 통과")
    require(not measured_submission_over_limit({"renderer":"LibreOffice","pages":18,"status":"REVISION_REQUIRED"}),"호환 안전 목표를 실제 초과로 오판")
    require(not measured_submission_over_limit({"pages":None,"status":"UNVERIFIED"}),"미검증 상태를 실제 초과로 오판")
    require(measured_submission_over_limit({"pages":21,"status":"REVISION_REQUIRED"}),"실측 21쪽 초과 미검출")
    require(not measured_submission_over_limit({"pages":22,"pdf":{"status":"PASS_PDF_PAGE_COUNT_ONLY"}},True),"PDF 통과 후 DOCX 기준으로 압축")
    require(measured_submission_over_limit({"pages":18,"pdf":{"status":"REVISION_REQUIRED"}},True),"실측 PDF 초과 미검출")
    for ds in ("PASS_WORD_PAGE_COUNT_ONLY","PASS_COMPATIBILITY_MARGIN_ONLY"):
        require(submission_page_pass({"status":ds}) and submission_page_pass({"status":ds,"pdf":{"status":"PASS_PDF_PAGE_COUNT_ONLY"}}),"정상 페이지 통과 차단")
        require(not submission_page_pass({"status":ds,"pdf":{"status":"REVISION_REQUIRED"}}),"초과 PDF 통과")
    for slot,bad,good_text in [
        ("models","RF·GCN의 입력은 화합물 구조 표현과 변이 주석을 검토한 실측 pIC50이며, 유전체 자료가 아니다.","RF는 fingerprint, GCN은 분자 그래프를 입력으로 사용하고 실측 pIC50를 지도학습 목표값으로 사용하였다."),
        ("data","도킹 대상 선정은 GNN·MLP·ADMET·도킹 점수로 이루어지지 않았다.","도킹 전 대상은 GNN·MLP 예측과 골격 다양성 대조군으로 선정하였고 ADMET·도킹 점수는 이 단계에 사용하지 않았다."),
        ("conclusion","REINVENT4의 7개 탐색적 선정 기준은 임상 판정선이 아니다.","도킹 후 최종 우선 후보를 선정한 7개 탐색적 다중 지표 기준은 임상 판정선이 아니다."),
    ]:
        require(statement_mismatches({slot:[bad]}),"최신 세 학문적 오류 미검출: "+slot)
        require(not statement_mismatches({slot:[good_text]}),"정상 설명 차단: "+slot)
    for slot,bad,good_text in [
        ("target","BRAF V600E 변이는 전체 흑색종의 약 절반에서 검출되며 MAPK 경로를 활성화한다.","BRAF V600E는 대표적인 활성화 변이로 MAPK 경로를 활성화한다."),
        ("target","신규 화합물의 BRAF 저해 활성을 예측하거나 주장하지 않으며 탐색한다.","BRAF 저해 활성을 예측하되 실제 약효를 입증하지 않았다."),
        ("data","Lipinski Rule of Five 위반 2개 초과 243개를 제외했다.","Ro5 위반 2개 이상인 243개를 제외했다."),
        ("analogues","동시 유리한 두 지표에서 rank1 CNNaffinity가 더 높은 행은 13개이다.","성공 19행 전체에서 CNNaffinity가 상승한 13행과 두 도킹 지표 동시 개선 3행은 다른 집계이다."),
    ]:
        require(statement_mismatches({slot:[bad]}),"최신 보고서 오류 미검출: "+slot)
        require(not statement_mismatches({slot:[good_text]}),"정상 설명 차단: "+slot)
    for slot,bad,good_text in [
        ("leads","7312가 7312보다 높은 값이다.","CHEMBL7312가 CHEMBL266979보다 높은 logS를 보였다."),
        ("generation","19개 유사체와 동일 실행의 대조 2개를 GNINA 도킹에 투입하여 21개 성공, 준비 실패 1개를 얻었다.","유사체 20개와 대조 2개를 입력하여 19개 유사체와 대조 2개가 도킹에 성공했다."),
        ("analogues","rank-1 결합 에너지가 +6.64231이고 Δ결합에너지는 계산값이다.","rank-1 affinity가 +6.64231이고 실제 결합 에너지가 아니다."),
    ]:
        require(statement_mismatches({slot:[bad]}),"최신 보고서 비교·분모·점수 오기 미검출: "+slot)
        require(not statement_mismatches({slot:[good_text]}),"정상 비교·분모·점수 설명 차단: "+slot)
    # Replace the fixture's extrema statement with decimal-first natural wording.
    decimal_test={k:list(v) for k,v in f.items()}
    decimal_test["analogues"]=[v for v in decimal_test["analogues"] if not ("affinity 개선이 가장 크고" in v and "CNN pose 상승이 가장 크다" in v)]
    decimal_test["analogues"].append("전체 성공 19행 중 rank-1 affinity −1.5338 kcal/mol의 최대 개선은 M2M_CHEMBL7312_0010에서 나타났다. CNN pose +0.0597의 최대 상승은 M2M_CHEMBL266979_0002에서 나타났다.")
    extrema_errors=lambda body:[x for x in science_coverage_issues(body,b) if "최대 개선은" in x["facts"]]
    require(not extrema_errors(decimal_test),"정상 소수점 포함 최대 개선 설명 차단")
    wrong_decimal={k:list(v) for k,v in decimal_test.items()}
    wrong_decimal["analogues"][-1]=wrong_decimal["analogues"][-1].replace("최대 개선은 M2M_CHEMBL7312_0010","최대 개선은 M2M_CHEMBL266979_0002")
    require(any("affinity 최대 개선" in x["facts"] for x in extrema_errors(wrong_decimal)),"소수점 허용 후 잘못된 최대 개선 ID 미검출")
    require(statement_mismatches({"models":["양성 점수의 증가는 유해 방향을, 감소는 흡수 쪽 방향을 뜻할 수 있다."]}),"ADMET 방향 오류 미검출")
    require(statement_mismatches({"conclusion":["GNN pIC50 동시 상승 4행과 도킹 두 방향 동시 개선 3행의 교집합은 0이다."]}),"동시 상승 지표 누락 미검출")
    require(not statement_mismatches({"conclusion":["GNN 예측 pIC50와 MLP 예측 logS 동시 상승 4행과 도킹 두 방향 동시 개선 3행의 교집합은 0이다."]}),"정상 동시 상승 설명 차단")
    require(not statement_mismatches({"models":["독성 양성 예측점수의 감소는 해당 독성 클래스에 대한 낮은 예측점수를 의미하며 흡수와는 별개이다."]}),"정상 ADMET 해석 차단")
    require(explicit_instruction_leak("Mol2Mol 제외 개수는 evidence의 필수 원본 집계로 한 문장에 기재한다."),"실제 작성 지시문 미검출")
    from pypdf import PdfWriter
    for n in [20,21]:
        raw=work/f"render_fixture_{n}.pdf";saved=work/f"retained_fixture_{n}.pdf"
        writer=PdfWriter()
        for _ in range(n):writer.add_blank_page(width=595,height=842)
        writer.write(str(raw))
        pr_check=publish_pdf(raw,saved,"fixture",sha(p))
        require(pr_check["pages"]==n and (pr_check["status"]=="PASS_PDF_PAGE_COUNT_ONLY")== (n==20),"PDF 실제 페이지 제한 회귀시험 실패")
        require(saved.exists()==(n==20),"초과 PDF를 최종 파일로 저장함")
        if n==20:
            require(sha(saved)==sha(raw)==pr_check["pdf_sha256"],"PDF 바이트 검증 실패")
            try:publish_pdf(raw,saved,"fixture",sha(p))
            except FileExistsError:pass
            else:raise ValueError("기존 PDF 덮어쓰기 방지 실패")
    # 원격 접속 없이 SHA 일치/불일치 관문 동작을 검사한다.
    head="a"*40
    check_latest_main({"head_sha":head},head)
    try:check_latest_main({"head_sha":head},"b"*40)
    except ValueError as exc:require("STALE_CHECKOUT" in str(exc),"잘못된 SHA 오류")
    else:raise ValueError("오래된 checkout 검출 실패")
    encoding_results={}
    encoding_fixture=work/"encoding_fixture_not_report.json"
    for encoding in ["utf-8","utf-8-sig","utf-16"]:
        encoding_fixture.write_bytes(json.dumps(f,ensure_ascii=False).encode(encoding))
        encoding_results[encoding]=load_prose(encoding_fixture)==f
        require(encoding_results[encoding],"본문 JSON 인코딩 회귀시험 실패: "+encoding)
    stale=work/"solar_text.json"
    dump(stale,f)
    try:
        prepare(work)
    except ValueError as exc:
        require("기존 본문 발견" in str(exc),"예상하지 않은 준비 실패: "+str(exc))
    else:
        raise ValueError("기존 본문 재사용 방지 시험 실패")
    require(json.loads(stale.read_text(encoding="utf-8"))==f,"기존 본문 보존 실패")
    dump(work/"selftest.json",{"separate_process_evidence_roundtrip":True,"changed_evidence_rejected":True,"prose_encoding_roundtrip":encoding_results,"content_error_regressions_rejected":content_results,"correct_structure_prose_accepted":True,"wrong_sidechain_interval_rejected":True,"explicit_instruction_leak_rejected":True,"review_items_nonblocking":True,"body_budget_and_instruction_regressions":True,"body_budget_nonblocking":True,"renderer_specific_page_limits":True,"submission_format_page_gate_regression":True,"latest_24page_admet_joint_prediction_and_instruction_regressions":True,"latest_22page_input_label_pilot_and_selection_regressions":True,"latest_22page_frequency_filter_scope_prediction_and_data_coverage":True,"latest_decimal_extrema_and_candidate_comparison_regression":True,"pdf_page_limit_and_byte_preservation":True,"latest_report_error_regressions":True,"max_report_content_and_instruction_regressions":True,"topic_overlap_review_nonblocking":True,"latest_max_consistency_instruction_overlap_regressions":True,"latest_21page_statement_and_overlap_regressions":True,"source_transcription_and_meta_regressions":True,"latest_24page_coverage_and_meta_regressions":True,"latest_medium_content_reference_regressions":True,"latest_medium_21page_content_citation_regressions":True,"latest_medium_structure_reference_and_superscript_regressions":True,"latest_medium_22page_coverage_and_compression_regressions":True,"report8_linked_facts_and_methods_regressions":True,"latest_report_stage_scope_and_repetition_regressions":True,"protected_interpretation_and_rank1_regressions":True,"source_fact_contract_coverage_regressions":True,"latest_20page_source_link_regressions":True,"latest_19page_structure_and_model_source_regressions":True,"latest_23page_source_method_id_and_compression_regressions":True,"fact_contract_build_gate_regression":True,"report8_stage_seed_audit_and_semantics_regression":True,"figure_layout_preservation_regression":True,"stale_main_sha_rejected":True,"missing_replay_rejected":True,"stale_body_prepare_rejected_and_preserved":True,"missing_citation_checks":prose_checks(missing_cites,len(b["references"])),"bad_prose_checks":lint,"status":"PASS_TOOLING_ONLY","correct_fixture":good,"wrong_smiles_missing_figures":failed,"wrong_bibliography":bf,"wrong_caption":cf,"wrong_value":nf,"not_solar_report":True})
    print("PASS_TOOLING_ONLY",len(b["tables"]),"tables",len(b["figures"]),"figures",len(b["references"]),"references")
def page_status(renderer,pages):
    if not isinstance(pages,int) or pages<1:return "UNVERIFIED"
    if renderer=="Microsoft Word":return "PASS_WORD_PAGE_COUNT_ONLY" if pages<=20 else "REVISION_REQUIRED"
    return "PASS_COMPATIBILITY_MARGIN_ONLY" if pages<=17 else "REVISION_REQUIRED"

def submission_page_pass(result,pdf_only=False):
    """Default submission is DOCX; when PDF is also requested both must pass."""
    docx_ok=result["status"] in {"PASS_WORD_PAGE_COUNT_ONLY","PASS_COMPATIBILITY_MARGIN_ONLY"}
    pdf=result.get("pdf")
    pdf_ok=pdf is not None and pdf["status"]=="PASS_PDF_PAGE_COUNT_ONLY"
    return pdf_ok if pdf_only else docx_ok and (pdf is None or pdf_ok)

def pdf_pages(pdf):
    from pypdf import PdfReader
    from pypdf.errors import PdfReadError
    try:
        reader=PdfReader(str(pdf))
        require(not reader.is_encrypted,"PDF encrypted")
        pages=len(reader.pages)
    except PdfReadError as exc:raise ValueError("PDF read failed") from exc
    require(pages>0,"PDF has no pages")
    return pages

def publish_pdf(rendered,destination,renderer,docx_digest):
    # Same render file; no second writing/composing pass. Never overwrite earlier output.
    pages=pdf_pages(rendered)
    result={"status":"PASS_PDF_PAGE_COUNT_ONLY" if pages<=20 else "REVISION_REQUIRED","renderer":renderer,"pages":pages,"limit":20,"docx_sha256":docx_digest,"manual_visual_review_required":True}
    if pages<=20:
        destination.parent.mkdir(parents=True,exist_ok=True)
        with destination.open("xb") as target:
            with rendered.open("rb") as source:shutil.copyfileobj(source,target)
        require(sha(destination)==sha(rendered),"PDF copy hash mismatch")
        result.update({"pdf_sha256":sha(destination),"file_name":destination.name})
    return result

def measured_submission_over_limit(result,pdf_only=False):
    # Compatibility 18–20 pages are unsafe for a DOCX claim, not a measured >20 overflow.
    pages=result.get("pages")
    return ((not pdf_only and isinstance(pages,int) and pages>20)
            or result.get("pdf",{}).get("status")=="REVISION_REQUIRED")

def pagecheck(work,out,pdf_out=None,pdf_only=False):
    # 기존 DOCX 페이지 판정과 PDF 자체의 페이지 판정은 분리한다.
    audit=json.loads((work/"docx_audit.json").read_text(encoding="utf-8"))
    digest=sha(out)
    require(audit["status"]=="PASS_AUTOMATED_ASSETS_ONLY" and audit["docx_sha256"]==digest,"PAGECHECK: verify를 통과한 동일 DOCX만 검사할 수 있음")
    out=out.resolve(); renderer=None;pages=None;detail=[]
    if pdf_out is not None:
        pdf_out=pdf_out.resolve()
        require(pdf_out.suffix.lower()==".pdf" and not pdf_out.exists(),"PDF 출력 경로는 새 .pdf 파일이어야 함")
    pdf_result={"status":"UNVERIFIED","docx_sha256":digest} if pdf_out else None
    with tempfile.TemporaryDirectory(prefix="solar-pagecheck-") as tmp:
        folder=Path(tmp);profile=folder/"profile";word_pdf=folder/"word-render.pdf"
        if platform.system()=="Windows":
            shell=shutil.which("powershell.exe") or shutil.which("powershell") or shutil.which("pwsh")
            word_script=ROOT/"scripts/word_page_gate.ps1"
            if shell and word_script.is_file():
                try:
                    command=[shell,"-NoProfile","-NonInteractive","-File",str(word_script),"-Docx",str(out)]
                    if pdf_out:command.extend(["-Pdf",str(word_pdf)])
                    result=subprocess.run(command,capture_output=True,text=True,encoding="utf-8",errors="replace",timeout=240,check=False)
                    require(result.returncode==0,"Word gate exit "+str(result.returncode)+": "+(result.stderr.strip() or result.stdout.strip()))
                    word=json.loads(result.stdout.strip())
                    require(word.get("docx_sha256")==digest and sha(out)==digest,"Word DOCX hash mismatch")
                    count=word.get("pages")
                    require(type(count) is int and count>0,"Invalid Word page count")
                    renderer="Microsoft Word";pages=count
                    detail.append("WORD_VERSION="+str(word.get("version"))+"; PAGECOUNT="+str(count))
                    if word.get("pdf_error"):detail.append("Word PDF export unavailable: "+str(word["pdf_error"]))
                    if pdf_out and word.get("pdf_exported") and word_pdf.is_file():
                        measured=pdf_pages(word_pdf)
                        require(measured==count,"Word page count differs from exported PDF ("+str(count)+" vs "+str(measured)+")")
                        pdf_result=publish_pdf(word_pdf,pdf_out,"Microsoft Word",digest)
                except (OSError,ValueError,ImportError,subprocess.SubprocessError) as exc:detail.append("Word page count/PDF unavailable: "+str(exc))
            elif not shell:detail.append("PowerShell not found; Word COM not attempted")
            else:detail.append("Word page gate script missing")
        if pages is None or (pdf_out and pdf_result["status"]=="UNVERIFIED"):
            lo=shutil.which("soffice") or shutil.which("libreoffice")
            if not lo and platform.system()=="Windows":
                for base in [os.environ.get("ProgramFiles"),os.environ.get("ProgramFiles(x86)")]:
                    if base:
                        candidate=Path(base)/"LibreOffice/program/soffice.exe"
                        if candidate.is_file():lo=str(candidate);break
            if lo:
                try:
                    subprocess.run([lo,"--headless","-env:UserInstallation="+profile.as_uri(),"--convert-to","pdf","--outdir",str(folder),str(out)],check=True,capture_output=True,timeout=90)
                    pdf=folder/(out.stem+".pdf")
                    require(pdf.is_file(),"PDF render missing")
                    measured=pdf_pages(pdf)
                    if pages is None:renderer="LibreOffice";pages=measured
                    if pdf_out and pdf_result["status"]=="UNVERIFIED":pdf_result=publish_pdf(pdf,pdf_out,"LibreOffice",digest)
                except (OSError,ValueError,ImportError,subprocess.SubprocessError) as exc:detail.append("Compatibility render unavailable: "+str(exc))
    if not renderer:detail.append("No measured page count obtained. No DOCX page-count pass may be claimed.")
    result={"status":page_status(renderer,pages),"renderer":renderer,"pages":pages,"limit":20 if renderer=="Microsoft Word" else 17 if renderer else None,"docx_sha256":digest,"details":detail,"manual_visual_review_required":True,"word_page_count_verified":renderer=="Microsoft Word" and pages is not None}
    if pdf_out:result["pdf"]=pdf_result
    result["submission_format"]="PDF_ONLY" if pdf_only else "DOCX_AND_PDF" if pdf_out else "DOCX"
    result["submission_page_gate"]="PASS" if submission_page_pass(result,pdf_only) else "NOT_PASSED"
    if result["submission_page_gate"]=="NOT_PASSED" and not measured_submission_over_limit(result,pdf_only):
        result["revision_guidance"]="렌더러 미확인/변환 실패 또는 호환 렌더러 18–20쪽 안전 목표 미충족: 실제 20쪽 초과가 확인되지 않았으므로 본문을 줄이지 않는다. 검증된 DOCX를 보존하고 실제 오류와 미검증 상태를 안내한다. 정상 렌더러에서 동일 DOCX로 재검사한다."
    elif result["submission_page_gate"]=="NOT_PASSED":
        result["revision_guidance"]="제출 형식 페이지 판정 실패. 실제 제출 형식 초과인 경우에만 최대 2회 중복을 정리한다. 글자 수·budget은 참고 정보이며 압축 조건이 아니다. 같은 근거·본문과 repeated_sentences, topic_repetition_candidates를 확인한다. 담당 절의 고유 사실·구조·해석은 보존하며 중복 문장과 표 수치 재나열만 통합한다. 새 DOCX/PDF 경로로 build→verify→pagecheck를 실행한다. 2회 후 또는 고유 내용 삭제 없이 더 줄일 수 없으면 검증된 DOCX와 미통과 사유를 보존·안내하고 종료한다. 검사 코드 또는 원본을 변경하지 않는다."
    require(sha(out)==digest,"PAGECHECK: DOCX bytes changed")
    dump(work/"page_audit.json",result)
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument("mode",choices=["prepare","build","verify","selftest","pagecheck"]);p.add_argument("--work",type=Path,default=ROOT/"report/work");p.add_argument("--docx",type=Path,default=ROOT/"report/work/final.docx");p.add_argument("--pdf",type=Path,help="pagecheck only: save exact verified PDF render");p.add_argument("--pdf-only",action="store_true",help="pagecheck with --pdf: use only when PDF is the requested submission format");args=p.parse_args()
    require(args.pdf is None or args.mode=="pagecheck","--pdf is only valid with pagecheck")
    require(not args.pdf_only or (args.mode=="pagecheck" and args.pdf is not None),"--pdf-only requires pagecheck --pdf")
    if args.mode=="selftest":selftest(args.work);return
    if args.mode=="prepare":
        # 최신 remote main을 먼저 확인한다. 새 audit-only 커밋이 생겨도 이 실행의 검증된 SHA는 고정한다.
        remote_line=git_run("ls-remote","origin","refs/heads/main")
        remote=remote_line.split()[0] if remote_line else ""
        check_latest_main({"head_sha":git_run("rev-parse","HEAD")},remote)
        b=make_bundle();state=source_state(b)
        check_latest_main(state,remote)
        b=prepare(args.work)
        require(source_state(b)==state,"SOURCE_CHANGED: prepare 도중 근거 변경")
        dump(args.work/"run_source.json",{**state,"verified_main_sha":remote,"status":"CURRENT_MAIN_AT_PREPARE_NOT_FINAL_REPORT"})
        print(b["status"],len(b["figures"]),"figures");return
    b=load_prepared_bundle(args.work)
    record=validate_run_source(args.work,b)
    prose=load_prose(args.work/"solar_text.json")
    if args.mode=="pagecheck":
        result=pagecheck(args.work,args.docx,args.pdf,args.pdf_only);print(json.dumps(result,ensure_ascii=True,indent=2))
        if result["submission_page_gate"]!="PASS":sys.exit(1)
        return
    if args.mode=="build":
        checks=prose_checks(prose,len(b["references"]),b["analogue_ids"],b)
        # UTF-8 파일은 실제 명칭을 보존하고, 콘솔에서는 코드로 실패 항목을 확인할 수 있다.
        codes={name:f"PROSE_{i:02d}" for i,name in enumerate(checks,1)}
        dump(args.work/"prose_audit.json",{"checks":[{"code":codes[name],"name":name,"pass":ok} for name,ok in checks.items()],"fact_contract_audit":fact_contract_audit(prose,b),"budget":prose_budget(prose),"repeated_sentences":repeated_sentence_candidates(prose),"topic_repetition_candidates":topic_repetition_candidates(prose),"explicit_instruction_locations":explicit_instruction_locations(prose),"source_transcription_issues":source_transcription_issues(prose,b),"generation_coverage_issues":generation_coverage_issues(prose,b),"statement_mismatches":statement_mismatches(prose),"exhibit_reference_issues":exhibit_reference_issues(prose,b),"detail_coverage_issues":detail_coverage_issues(prose,b),"exhibit_coverage_issues":exhibit_coverage_issues(prose,b),"citation_style_review":citation_style_review(prose),"redundant_smiles_issues":redundant_smiles_issues(prose,b),"redundant_catalog_issues":redundant_catalog_issues(prose),"review_items":review_items(prose,b)})
        failed_codes=[codes[name] for name,ok in checks.items() if not ok]
        require(not failed_codes,"PROSE_CHECK_FAILED: "+", ".join(failed_codes)+"; read report/work/prose_audit.json (UTF-8), correct solar_text.json and retry build.")
        require(not args.docx.exists(),"기존 DOCX 보존: 새 --docx 경로 사용 또는 기존 파일을 백업")
        make_doc(b,prose,args.docx)
    result=verify(b,args.docx,prose);result["run_source"]=record;result["solar_text_sha256"]=sha(args.work/"solar_text.json");result["pipeline_sha256"]=sha(Path(__file__));result["skill_sha256"]=sha(ROOT/"skill/screening-report/SKILL.md");dump(args.work/"docx_audit.json",result);print(json.dumps(result,ensure_ascii=True,indent=2))
    if result["status"]=="FAIL":sys.exit(1)
if __name__=="__main__":main()


