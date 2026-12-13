#!/usr/bin/env python3
"""
BRAF V600E Deep Learning Final Project — Solar Pro4 Report Generator
저장소 실제 데이터를 참조하여 report/final.docx를 생성한다.
생성형 AI로 수치·구조를 만들어내지 않으며, 존재하는 파일·수치만 사용한다.
"""

import os, json, csv, hashlib
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

from pathlib import Path
ROOT = str(Path(__file__).resolve().parent)
REPORT_DIR = os.path.join(ROOT, "report")
FIGURES_SPLIT_DIR = os.path.join(REPORT_DIR, "figures_split")
os.makedirs(FIGURES_SPLIT_DIR, exist_ok=True)

# ------------------------------------------------------------------ helpers
def pt(n): return Pt(n)

def set_para_font(para, size_pt=11, bold=False, color=None, name="Malgun Gothic"):
    for run in para.runs:
        run.font.size = pt(size_pt)
        run.font.bold = bold
        run.font.name = name
        rPr = run._element.get_or_add_rPr()
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:eastAsia'), name)
        rPr.insert(0, rFonts)
        if color:
            run.font.color.rgb = color

def add_para(doc, text, size=11, bold=False, align=None, space_before=0, space_after=4, color=None, indent=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    if align: p.alignment = align
    if indent is not None: p.paragraph_format.left_indent = Inches(indent)
    run = p.add_run(text)
    run.font.size = pt(size)
    run.font.bold = bold
    run.font.name = "Malgun Gothic"
    rPr = run._element.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:eastAsia'), "Malgun Gothic")
    rPr.insert(0, rFonts)
    if color:
        run.font.color.rgb = color
    return p

def add_heading1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.font.size = pt(12)
    run.font.bold = True
    run.font.name = "Malgun Gothic"
    rPr = run._element.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:eastAsia'), "Malgun Gothic")
    rPr.insert(0, rFonts)
    return p

def add_heading2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    run = p.add_run(text)
    run.font.size = pt(11)
    run.font.bold = True
    run.font.name = "Malgun Gothic"
    rPr = run._element.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:eastAsia'), "Malgun Gothic")
    rPr.insert(0, rFonts)
    return p

def add_body(doc, text, size=11, space_after=4, indent=None):
    return add_para(doc, text, size=size, space_after=space_after, indent=indent)

def add_figure(doc, img_path, caption_src, width_in=5.8, fig_num=None):
    """그림 삽입 + 9pt 회색 출처 캡션"""
    if not os.path.exists(img_path):
        add_body(doc, f"[그림 파일 없음: {img_path}]", size=10, space_after=2)
        return
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    run_img = p_img.add_run()
    run_img.add_picture(img_path, width=Inches(width_in))
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(1)
    cap.paragraph_format.space_after = Pt(6)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = cap.add_run(caption_src)
    r.font.size = pt(9)
    r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    r.font.name = "Malgun Gothic"
    rPr = r._element.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:eastAsia'), "Malgun Gothic")
    rPr.insert(0, rFonts)

def add_table_caption(doc, text, num=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text)
    r.font.size = pt(10)
    r.font.bold = True
    r.font.name = "Malgun Gothic"
    rPr = r._element.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:eastAsia'), "Malgun Gothic")
    rPr.insert(0, rFonts)

def add_table_src(doc, src_text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(src_text)
    r.font.size = pt(9)
    r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    r.font.name = "Malgun Gothic"
    rPr = r._element.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:eastAsia'), "Malgun Gothic")
    rPr.insert(0, rFonts)

def make_table(doc, headers, rows, col_widths=None, font_size=9.5):
    """9.5pt 표 생성"""
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    # 헤더
    hdr_cells = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr_cells[i].text = ""
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.font.size = pt(font_size)
        r.font.bold = True
        r.font.name = "Malgun Gothic"
        rPr = r._element.get_or_add_rPr()
        rFonts = OxmlElement('w:rFonts')
        rFonts.set(qn('w:eastAsia'), "Malgun Gothic")
        rPr.insert(0, rFonts)
        # 헤더 배경색
        shading = OxmlElement('w:shd')
        shading.set(qn('w:val'), 'clear')
        shading.set(qn('w:color'), 'auto')
        shading.set(qn('w:fill'), 'D9E1F2')
        hdr_cells[i]._tc.get_or_add_tcPr().append(shading)
    # 본문
    for ri, row in enumerate(rows):
        cells = t.rows[ri + 1].cells
        for ci, val in enumerate(row):
            cells[ci].text = ""
            p = cells[ci].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            if ci == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(str(val))
            r.font.size = pt(font_size)
            r.font.name = "Malgun Gothic"
            rPr = r._element.get_or_add_rPr()
            rFonts = OxmlElement('w:rFonts')
            rFonts.set(qn('w:eastAsia'), "Malgun Gothic")
            rPr.insert(0, rFonts)
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in t.rows:
                row.cells[i].width = Inches(w)
    return t

def split_vertical_grid(src_path, out_base, rows=4, cols=2):
    """세로형 2×4 격자 PNG를 상·하 2×2로 분할. 반환: [(파일경로, 캡션문자열)]"""
    im = Image.open(src_path)
    w, h = im.size
    row_h = h // rows
    out = []
    # 위쪽 2행
    top = im.crop((0, 0, w, row_h * 2))
    top_path = f"{out_base}_top2x2.png"
    top.save(top_path)
    out.append((top_path, f"상단 2행 (원본 {os.path.basename(src_path)} 상단 2행 분할)"))
    # 아래쪽 2행
    bot = im.crop((0, row_h * 2, w, h))
    bot_path = f"{out_base}_bot2x2.png"
    bot.save(bot_path)
    out.append((bot_path, f"하단 2행 (원본 {os.path.basename(src_path)} 하단 2행 분할)"))
    return out


# ============================================================ 문서 생성
doc = Document()

# 페이지 여백 설정
for section in doc.sections:
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)

# 기본 스타일
style = doc.styles['Normal']
style.font.name = "Malgun Gothic"
style.font.size = pt(11)
rPr = style.element.get_or_add_rPr()
rFonts = OxmlElement('w:rFonts')
rFonts.set(qn('w:eastAsia'), "Malgun Gothic")
rPr.insert(0, rFonts)

# ----------------------------------------------------------- 표지
add_para(doc, "", space_after=30)
add_para(doc, "BRAF V600E 변이 양성 흑색종의 계산 기반 가상 스크리닝",
         size=18, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
add_para(doc, "다중 모델 가상 스크리닝을 통한 신약 후보 물질 탐색 및\nREINVENT4 기반 분자 구조 확장 연구",
         size=13, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=20)
add_para(doc, "딥러닝 기말 프로젝트 최종 보고서",
         size=12, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=30)
add_para(doc,
         "대상 질환: BRAF V600E 변이 양성 흑색종\n"
         "타겟 단백질: 인간 BRAF (UniProt P15056), PDB 7P3V chain B · 기준 리간드 5I4\n"
         "사용 모델: Random Forest · GCN GNN · ESOL MLP · ADMET-AI v2.0.1 · GNINA v1.3.3 · REINVENT4",
         size=10, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
add_para(doc,
         "근거 저장소: https://github.com/elsana0822-max/DeeplearningFinal\n"
         "보고서 작성 모델: Solar Pro4\n"
         "작성 정보: 본문에 인용된 모든 수치·구조·그림은 위 저장소의 실제 실험 결과 파일에 근거함",
         size=10, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6,
         color=RGBColor(0x44, 0x44, 0x44))

doc.add_page_break()

# ============================================================ §1. 질병·타겟 선정
add_heading1(doc, "1. 질병 및 타겟 단백질 선정")

add_heading2(doc, "1.1 대상 질환과 표적의 관계")
add_body(doc,
    "본 프로젝트의 계산 스크리닝 대상은 BRAF V600E 변이 양성 흑색종(melanoma)이다. "
    "흑색종은 멜라닌 세포에서 기원하는 피부암으로, 그중 BRAF V600E 변이는 세포 내 신호 전달 경로인 "
    "BRAF–MEK–MAPK 연쇄를 구성적으로 활성화하여 종양 증식을 촉진한다. 미국 국립암연구소(NCI)의 "
    "흑색종 치료 정보(PDQ)는 BRAF 변이 양성 환자군에 대한 BRAF 억제제와 MEK 억제제의 표적 치료 맥락을 "
    "기술하며, 야생형 BRAF 흑색종에 동일 해석을 적용하지 않는다 "
    "(NCI Melanoma Treatment PDQ, https://www.cancer.gov/types/skin/hp/melanoma-treatment-pdq, "
    "2026-12-07 확인).")
add_body(doc,
    "이 프로젝트는 변이 양성 흑색종 전체를 대표하거나 모든 BRAF 변이 질환을 포괄하는 연구가 아니다. "
    "대상은 BRAF V600E 변이에 한정하며, 기존 치료제보다 우수하거나 변이 선택성을 입증했다는 결론을 "
    "도출하지 않는다. 프로젝트가 다루는 연구 질문은 서로 다른 계산 모델의 예측과 실제 도킹 결과를 이용해 "
    "추가 검토할 구조를 추릴 수 있는가이다.")

add_heading2(doc, "1.2 표적 선정 이유 — 활성 자료와 공결정 구조의 동시 활용 가능성")
add_body(doc,
    "BRAF V600E를 표적으로 선정한 실용적 이유는 두 가지 계산 축—분자 기반 활성 예측과 수용체 기반 "
    "구조 평가—을 동일한 후보 화합물에서 연결할 수 있기 때문이다. ChEMBL 데이터베이스에서 BRAF parent "
    "target CHEMBL5145의 활성 자료를 검토하면, V600E 변이 근거가 있는 IC50 측정값이 존재하며, 이를 "
    "엄격 필터로 정리했을 때 469개 고유 구조의 학습·개발 세트가 확보된다. 동시에 PDB에는 BRAF V600E와 "
    "저분자 리간드가 공결정된 실험 구조가 존재해, 리간드 결합 포켓을 정의하고 기준 리간드 재도킹으로 "
    "도킹 절차를 점검할 수 있다.")
add_body(doc,
    "즉, (i) 분자 구조만으로 활성을 예측하는 그래프 신경망·Random Forest 모델의 학습·검증과 "
    "(ii) 수용체 좌표와 리간드 구조를 사용하는 GNINA 도킹을 동일한 후보군에서 수행할 수 있는 과제 "
    "대상이라는 점이 실제 선정 이유다. 이는 모든 가능한 단백질 표적 중 최적이라는 비교 결과가 아니라, "
    "본 프로젝트에서 두 접근 축을 함께 적용할 수 있는 조건을 갖추었다는 설명이다.")

add_heading2(doc, "1.3 PDB 7P3V chain B와 기준 리간드 5I4 선정 근거")
add_body(doc,
    "PDB 7P3V는 BRAF V600E와 저분자 억제제 5I4의 공결정 복합체로, X선 해상도 2.37 Å으로 보고되어 있다 "
    "(Schneider et al., J. Med. Chem. 65, 1552–1566, 2022; DOI 10.1021/acs.jmedchem.1c01354; "
    "RCSB https://www.rcsb.org/structure/7P3V, 2026-12-07 확인). "
    "이 구조는 두 개의 단백질 사슬(chain A·B)과 리간드 5I4를 포함하며, 본 프로젝트는 그중 chain B를 "
    "수용체로 사용한다.")
add_body(doc,
    "Chain B 선택 근거는 저장소 원본 구조 감사에 기록되어 있다. "
    "experiment/source_codex37/structure_chain_audit.csv에서 chain B는 residue 600이 GLU로 모델링된 "
    "272개 모델링 잔기, chain A는 258개 모델링 잔기이며 residue 600 좌표가 없음을 확인했다. "
    "Residue 600의 변이 상태(V600E)가 반영된 사슬이 chain B이며, 5I4 리간드 좌표도 이 사슬 기준으로 "
    " 정의됩니다. 따라서 탐색 포켓과 기준 재도킹을 chain B와 5I4로 설정한 과정을 보고서에 명시한다.")
add_body(doc,
    "PDB 코드·사슬·리간드·해상도·참고문헌은 다음과 같다.")
make_table(doc,
    ["항목", "값"],
    [
        ["질병 범위", "BRAF V600E 변이 양성 흑색종"],
        ["단백질", "인간 serine/threonine-protein kinase BRAF (UniProt P15056)"],
        ["활성 자료 parent target ID", "CHEMBL5145 (ID 자체가 V600E 특이적이라는 뜻은 아님)"],
        ["구조", "PDB 7P3V, X선 2.37 Å, BRAF V600E–5I4 복합체"],
        ["사용 사슬·리간드", "auth chain B, 리간드 5I4, auth seq ID 801"],
        ["구조 논문", "Schneider et al., J. Med. Chem. 65 (2022), 1552–1566"],
        ["해상도", "2.37 Å (구조 품질 참고값; 모든 도킹 포즈 신뢰성을 개별 보장하지는 않음)"],
    ],
    col_widths=[2.2, 4.0])
add_table_src(doc, "출처: experiment/source_codex37/structure_chain_audit.csv, structure_audit.json; "
    "RCSB 7P3V; NCI Melanoma Treatment PDQ; Schneider et al. (2022)")

add_body(doc,
    "기준 리간드 5I4의 재도킹 검증 결과, GNINA v1.3.3, seed 42, exhaustiveness 8, num_modes 5, "
    "cnn_scoring rescore 조건에서 top-1 RMSD는 0.407596 Å으로, 프로젝트 규칙(≤2 Å)을 충족했다. "
    "이 RMSD는 기준 리간드 5I4에 대해서만 적용되며, 다른 화합물과의 RMSD 비교나 이번 Mol2Mol 실행에서 "
    "새로 얻은 값으로 전용하지 않는다. 7P3V의 고정 수용체 가정, 프로톤화 상태 미열거, 단일 컨포머 사용은 "
    "도킹 모델의 한계다. 3IDP를 야생형 대조 구조로 부르지 않는다.")

doc.add_page_break()

# ============================================================ §2. 가상 스크리닝 모델 선정
add_heading1(doc, "2. Virtual Screening 모델 선정과 실제 결과")

add_heading2(doc, "2.1 모델 선정 개요")
add_body(doc,
    "본 프로젝트는 약물 후보 선별을 단일 모델에 의존하지 않고, 서로 다른 입력과 출력을 가진 여섯 개 모델 "
    "계열을 단계별로 조합했다. 모델 선정의 핵심 원칙은 (i) 각 모델이 담당하는 질문(활성·용해도·ADMET·"
    "결합 기하)이 다르고, (ii) 가능한 범위에서 같은 데이터 분할을 공유해 성능을 비교하며, "
    "(iii) Windows 16 GB RAM 노트북의 계산 자원 제약을 고려해 작업을 CPU·원격 CPU·Colab GPU에 분담하는 "
    "것이다.")
add_body(doc,
    "모델 다양성의 점수는 모델 수의 단순 집계가 아니라, 아키텍처·입력·출력·역할·계산 자원·검증 결과와 "
    "한계가 모두 기록되었는지에 따라 평가된다. 아래 표에 각 구성요소의 실제 입력·출력·선정 이유·실제 검증 "
    "결과를 요약한다.")

add_heading2(doc, "2.2 모델별 실제 입력·출력·성능·역할")
make_table(doc,
    ["역할", "실제 모델", "입력 → 출력", "데이터·분할", "실제 검증 결과", "선정 이유·한계"],
    [
        ["활성 기준\n(고전 ML)",
         "Random Forest\n(Morgan r=2, 2048비트, 300 trees)",
         "분자 구조 → pIC50 예측",
         "strict 469,\nscaffold 분할\ntrain403/val21/test45",
         "test45 MAE 0.8318\npIC50, R² 0.3447",
         "계산 부담 작은 고전 ML 기준. GNN과 동일 분할에서 비교하기 위해 포함. 딥러닝 아님."],
        ["타겟 활성\n(GNN)",
         "2-layer GCNConv\n64 hidden, mean pool",
         "분자 그래프 → pIC50 예측",
         "strict 469,\n동일 test45",
         "test45 MAE 0.8405\npIC50, R² 0.2468\n(RF보다 MAE 높음)",
         "원자·결합 연결 정보를 사용하는 그래프 모델. 구조 기반 순위화 역할. RF보다 오차가 낮아지지 않았음."],
        ["용해도",
         "ESOL MLP\n6-32-16-1 ReLU",
         "6개 RDKit 물성 → logS",
         "ESOL 1116 QC\ntest36",
         "test MAE 0.8729 logS\nR² 0.7606\n(BRAF logS는 예측값)",
         "활성 외 물성 축 제공. CPU로 실행 가능. ESOL→BRAF 영역 이동(domain shift)이 큼."],
        ["ADMET\n(외부 사전학습)",
         "ADMET-AI v2.0.1\n(사전학습 property 예측)",
         "분자 구조 → 104개 물성·독성·ADME 출력",
         "strict469 및\n신규1200 실제 inference",
         "469·1200 모두\n결측 0, 104열 출력\n(52개는 DrugBank percentile)",
         "활성·용해도 외 위험·흡수 정보 보완. 104열을 104개 독립 모델로 세지 않음. endpoint별 해석 방향 다름."],
        ["결합 평가\n(도킹)",
         "GNINA v1.3.3\n(경험적 affinity +\nCNN pose rescoring)",
         "수용체 PDB +\n리간드 SDF → 포즈·점수",
         "7P3V chain B,\n5I4 포켓,\n20개 후보,\n새 Mol2Mol 22입력",
         "기준 5I4 재도킹\nRMSD 0.4076 Å;\n기존20/20 성공·100poses;\n새 실행 19유사체+2대조\n성공·1실패·105poses",
         "분자만 입력하는 활성 모델과 다른 구조 기반 근거 제공. 점수는 실측 결합 에너지 아님."],
        ["구조 생성\n(탐색 확장)",
         "REINVENT4 RNN\n(공식 v4.8, prior/\nTL/Mol2Mol)",
         "사전학습 prior 또는\nseed SMILES → 신규 SMILES",
         "prior: 비조건부\nTL: BRAF train 293개\nMol2Mol: CHEMBL7312·266979",
         "prior 74개/72 scaff.\nTL 58개/56 scaff.\nMol2Mol 20개/14 scaff.\n후속 GNN·MLP·ADMET 완료",
         "스크리닝 평가에서 나아가 생성으로 화학 공간 확장. prior·TL·Mol2Mol은 목적과 입력 다름. RL·실측 활성 아님."],
    ],
    col_widths=[0.75, 1.1, 1.0, 0.9, 1.3, 1.15])
add_table_src(doc, "출처: experiment/results/strict_v600e_rf/rf_baseline_metrics.json; "
    "experiment/results/gnn_strict_v600e/gnn_metrics.json; "
    "experiment/results/solubility_mlp/solubility_mlp_metrics.json; "
    "experiment/results/admet_ai/; experiment/results/gnina_redocking/; "
    "experiment/results/gnina_candidates_20/; "
    "experiment/results/mol2mol_gnina_22/validation/audit.json; "
    "experiment/results/reinvent4_cpu/generation_qc_manifest.json; "
    "experiment/results/reinvent4_tl_cpu/generation_qc_manifest.json; "
    "experiment/results/reinvent4_lead_mol2mol/mol2mol_generation_manifest.json")

add_heading2(doc, "2.3 RF와 GNN의 동일 테스트 집합 비교")
add_body(doc,
    "동일 scaffold 분할 테스트 45개 화합물에서 RF와 GCN GNN의 pIC50 예측 성능을 비교했다. "
    "RF MAE 0.8318 pIC50, GNN MAE 0.8405 pIC50로, GNN이 RF보다 낮은 오차(더 좋은 성능)를 얻지 못했다. "
    "차이(GNN MAE − RF MAE)는 +0.0087 pIC50이다. R²도 RF 0.3447 대비 GNN 0.2468로 GNN이 낮다.")
make_table(doc,
    ["모델", "test n", "MAE (pIC50)", "RMSE (pIC50)", "R²", "비고"],
    [
        ["Random Forest (Morgan r2, 2048비트)", "45", "0.8318", "0.9959", "0.3447", "고전 ML 기준, 딥러닝 아님"],
        ["GCN GNN (2-layer, mean pool)", "45", "0.8405", "1.0677", "0.2468", "RF보다 MAE 높음(차이 +0.0087)"],
        ["차이 (GNN − RF)", "—", "+0.0087", "—", "—", "GNN이 RF를 이기지 못함; 숨기지 않음"],
    ],
    col_widths=[2.3, 0.5, 0.9, 0.9, 0.6, 1.6])
add_table_src(doc, "출처: experiment/results/strict_v600e_rf/rf_baseline_metrics.json; "
    "experiment/results/gnn_strict_v600e/gnn_metrics.json")

add_body(doc,
    "GNN이 RF보다 성능이 낮은 이유로는 (i) 469개라는 적은 학습 분자 수, (ii) assay 조건이 다양한 자료에서 "
    "나온 pIC50 값의 이질성, (iii) 학습 분자 집합과 신규 스크리닝 후보 간 화학 공간 외삽(개발 세트 대비 "
    "최대 Morgan 유사도 약 0.15)이 크게 작용하는 점을 들 수 있다. GNN의 예측 pIC50 값(예: CHEMBL7312 "
    "10.14, CHEMBL266979 10.22)은 실측 활성이 아니라 모델 출력이며, 낮은 구조 유사도로 인한 외삽 위험을 "
    "함께 보고한다.")
add_figure(doc,
    os.path.join(ROOT, "experiment", "figures", "rf_vs_gnn_pIC50_mae.png"),
    "그림 1. RF vs GCN GNN test45 pIC50 성능 비교 (MAE·R²). "
    "GNN이 RF보다 낮은 오차를 얻지 못했음. "
    "출처: experiment/figures/rf_vs_gnn_pIC50_mae.png")

add_heading2(doc, "2.4 용해도 모델(ESOL MLP)과 ADMET-AI의 역할")
add_body(doc,
    "ESOL MLP는 DeepChem Delaney 데이터셋(ESOL, 1116개 QC 구조)으로 학습한 6-32-16-1 ReLU 회귀 모델이다. "
    "test36 MAE 0.8729 logS, R² 0.7606의 성능을 보였으나, ESOL 학습 화합물군과 BRAF 후보 화합물군 사이의 "
    "영역 이동(domain shift)이 커서 MLP의 logS 예측이 BRAF 실제 용해도를 정확히 반영한다고 보장할 수 없다. "
    "BRAF 후보 및 신규 스크리닝 라이브러리의 logS는 모두 예측값이며 실측값이 아니다.")
make_table(doc,
    ["ESOL MLP 성능", "train (n=1020)", "validation (n=60)", "test (n=36)"],
    [
        ["MAE (logS)", "0.6315", "0.7846", "0.8729"],
        ["R²", "0.8487", "0.6953", "0.7606"],
    ],
    col_widths=[1.6, 1.5, 1.5, 1.5])
add_table_src(doc, "출처: experiment/results/solubility_mlp/solubility_mlp_metrics.json; "
    "ESOL 원본: https://raw.githubusercontent.com/deepchem/deepchem/master/datasets/delaney-processed.csv")

add_body(doc,
    "ADMET-AI v2.0.1은 사전학습된 다중 물성·독성·ADME 예측 시스템으로, 본 프로젝트에서 strict 469개와 "
    "신규 1,200개 스크리닝 라이브러리에 실제 inference를 수행했다. 출력은 총 104개 열이며, 이 중 약 절반은 "
    "DrugBank 승인 약물 대비 백분위(percentile) 값이다. 따라서 104개 열을 104개의 독립 모델로 세지 않는다. "
    "AMES, hERG, DILI, ClinTox는 모델의 양성 클래스 예측 점수(positive class score)로, 실제 독성이나 안전성 "
    "측정이 아니다. 서로 다른 endpoint의 점수를 합산해 검증되지 않은 종합 안전성 점수를 만들지 않는다.")

add_heading2(doc, "2.5 계산 자원 분담")
add_body(doc,
    "사용자 노트북은 Windows 16 GB RAM 환경이다. GNINA의 CUDA Linux 바이너리와 강의자료에서 언급된 "
    "약 22 GB Docker 이미지를 로컬에 강제 설치하지 않았다. 실험별 적절한 수행 위치는 다음과 같다.")
make_table(doc,
    ["작업 유형", "수행 위치", "이유"],
    [
        ["ChEMBL API 수집·RDKit 전처리·Ro5/scaffold 필터·RF·MLP 학습·시각화·검산",
         "GitHub Actions 호스팅 CPU / 로컬 CPU",
         "저부하 작업으로 CPU에서 실행 가능"],
        ["GNN(GCN) 학습", "Colab 또는 호스팅 CPU",
         "중간 규모; 모델 체크포인트·seed 기록"],
        ["GNINA 도킹 (CUDA)", "Colab 호스팅 GPU (Tesla T4)",
         "GNINA 큰 CUDA 바이너리; 로컬 Docker 불필요"],
        ["ADMET-AI 대량 inference", "GitHub Actions CPU 원격 실행",
         "15배치 분할 실행; pretrained 모델 사용"],
        ["REINVENT4 생성 (CPU)", "GitHub Actions 호스팅 CPU",
         "공식 RNN checkpoint 사용; GPU 미사용의 시간 한계 기록"],
    ],
    col_widths=[2.1, 1.7, 2.4])
add_table_src(doc, "출처: docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md; "
    "github.com/elsana0822-max/DeeplearningFinal/actions")

doc.add_page_break()

# ============================================================ §3. 스크리닝 축소 과정과 최종 후보
add_heading1(doc, "3. Candidate Screening 축소 과정과 최종 검토 후보")

add_heading2(doc, "3.1 ChEMBL 자료 수집 및 필터 — 엄격한 BRAF V600E 개발 세트")
add_body(doc,
    "BRAF V600E 활성 모델 학습에는 ChEMBL37의 BRAF parent target CHEMBL5145 활성 자료를 사용했다. "
    "전체적으로 IC50 11,017행에서 시작해, V600E 변이 근거가 있는 assay description을 엄격 기준으로 심사하여 "
    "499개 assay 행을 확보했고, 교차 assay 간 pIC50 차이가 1 log를 초과하는 이질 구조 3개를 제외해 "
    "최종 469개 고유 구조의 개발 세트를 구성했다(train 403 / validation 21 / test 45, scaffold 분할).")
make_table(doc,
    ["단계", "행/구조 수", "내용"],
    [
        ["ChEMBL37 BRAF parent activity", "25,898 rows", "CHEMBL5145 전체 활성 자료"],
        ["IC50 행", "11,017 rows", "IC50 측정값 있는 행"],
        ["V600E 근거 엄격 심사", "499 rows / 472 구조", "assay description에 V600E 근거 명시"],
        ["assay 수준 중재 + cross-assay 이질 제외", "469 구조", "교차 pIC50 차이 1 log 초과 3개 제외"],
        ["scaffold 분할", "train403 / val21 / test45", "188 Murcko scaffolds"],
    ],
    col_widths=[2.4, 1.3, 2.5])
add_table_src(doc, "출처: experiment/source_codex37/ic50_v600e_candidates.csv; "
    "v600e_assay_level_preliminary.csv; audit_summary.json; "
    "experiment/results/strict_v600e_rf/rf_baseline_metrics.json (split_counts)")

add_body(doc,
    "이 469개 구조는 학습·평가용 개발 세트이며, 이후 신규 스크리닝 입력 1,200개와는 역할이 다르다. "
    "469개에 포함된 화합물을 신규 hit로 부르지 않는다.")

add_heading2(doc, "3.2 독립 스크리닝 라이브러리 — ChEMBL 일반 분자 API 첫 3,000건")
add_body(doc,
    "신규 가상 스크리닝 입력은 ChEMBL 일반 분자 API의 첫 6개 연속 페이지(각 500건, offset "
    "0/500/1000/1500/2000/2500)에서 수집한 3,000개 화합물에서 출발했다 "
    "(https://www.ebi.ac.uk/chembl/api/data/molecule, 당시 기본 정렬). "
    "이는 약 292만 개 전체 ChEMBL 화합물 중 무작위·층화·활성순 표본이 아니며, 편향된 제한 표본임을 "
    "연구방법란에 명시한다. 당시 원본 3,000행 전체 스냅샷은 보존되지 않았고, 최종 1,200개 입력과 집계만 "
    "보존되어 있어 재호출로 동일 3,000행을 보장하지 못한다.")
add_body(doc,
    "3,000은 최초 계산 범위를 정한 값으로, 교수님 지정값이거나 16 GB 메모리의 물리적 상한이 아니다. "
    "실제 수집은 원격 CPU에서 수행했다.")
make_table(doc,
    ["ChEMBL API 3,000건 처리 단계", "개수", "설명"],
    [
        ["API 첫 6페이지 × 500건 (기본 정렬)", "3,000", "offset 0·500·1000·1500·2000·2500"],
        ["비소분자 유형 제외 (None 포함 허용 후)", "−47", "유형 필터"],
        ["구조 문제 제외", "−134", "RDKit 허용 원소·단일 유효 구조"],
        ["기존 BRAF 중복 제외", "−6", "469 개발 세트 ID와 중복"],
        ["Lipinski Ro5 위반 >1 제외", "−243", "Ro5 위반 수 기준"],
        ["빈 scaffold 제외", "−29", "Murcko scaffold 없는 구조"],
        ["적격 구조", "2,541", "위에 해당하지 않는 구조"],
        ["Ro5 위반 수·ChEMBL ID 문자열 정렬, scaffold당 최대 2, 전체 1200 상한 적용", "1,200 / 912 scaffold", "최종 스크리닝 입력"],
    ],
    col_widths=[2.6, 0.9, 2.7])
add_table_src(doc, "출처: docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md; "
    "src/build_candidate_library.py; "
    "experiment/screening/independent_chembl/candidate_library.csv; library_manifest.json")
add_figure(doc,
    os.path.join(ROOT, "experiment", "figures", "chembl_strict_filter_funnel.png"),
    "그림 2. ChEMBL 엄격 BRAF V600E 자료 수집·필터 과정. "
    "출처: experiment/figures/chembl_strict_filter_funnel.png")

add_body(doc,
    "적격 2,541개에서 최종 1,200개로 줄일 때 scaffold 정원(scaffold당 최대 2개)과 전체 1,200 상한을 "
    "적용했다. 2,541 → 1,200에서 제외된 1,341개를 scaffold 정원과 전체 상한으로 임의로 분해하지 않는다. "
    "최종 1,200개/912개 scaffold를 전체 ChEMBL의 대표 표본으로 표현하지 않는다.")

add_heading2(doc, "3.3 1,200 → 도킹 대상 20개 선별")
add_body(doc,
    "1,200개 스크리닝 입력에 기존 GNN(pIC50 예측), MLP(logS 예측), ADMET-AI(104열)를 실제 적용했다. "
    "GNINA 도킹 대상 20개 화합물은 scaffold 다양성을 고려해 다음 기준으로 선정했다.")
make_table(doc,
    ["선정 축", "개수", "기준"],
    [
        ["GNN 예측활성 상위", "12", "GNN 예측 pIC50 기준 높은 12개 scaffold"],
        ["MLP 예측용해도 상위", "4", "MLP 예측 logS 기준 높은 4개 scaffold"],
        ["scaffold 다양성 대조군", "4", "위 두 축과 겹치지 않는 scaffold 4개"],
    ],
    col_widths=[1.8, 0.6, 3.8])
add_table_src(doc, "출처: experiment/screening/independent_chembl/gnina_pilot/pilot_manifest.json; "
    "src/ 스크립트")

add_body(doc,
    "선정된 20개 화합물은 모두 신규 구조의 타겟 활성 실측이 아니라, 모델의 예측값과 GNINA 도킹 점수를 "
    "평가한 계산상 시험군이다. 초기 Colab 실행에서 13개 도킹 성공, 7개 RDKit 3D MMFF/UFF 최적화가 "
    "최대 300회 반복에서 미수렴하여 GNINA 이전에 실패했다. Colab 재시도에서 그 7개만 ETKDGv3 / "
    "MMFF 2,000회 반복으로 재준비하여 7개 전부 GNINA 도킹에 성공했고, 최종 20개 전부 성공·100개 실제 "
    "포즈를 얻었다. 초기 실패 기록은 없애지 않는다.")
add_figure(doc,
    os.path.join(ROOT, "experiment", "figures", "gnina_redocking_pose_rmsd.png"),
    "그림 3. 기준 리간드 5I4 GNINA 재도킹 RMSD (top-1 0.4076 Å). "
    "출처: experiment/figures/gnina_redocking_pose_rmsd.png")

add_heading2(doc, "3.4 20개 → 우선 검토 2개: 탐색적 분류 규칙과 민감도")
add_body(doc,
    "20개 화합물의 GNN pIC50, MLP logS, ADMET 13개 주요 지표, GNINA 실제 rank-1 affinity·CNN pose score를 "
    "연결한 통합표(pilot_20_complete_multimodel_after_retry.csv)를 바탕으로, 다음 7개 탐색적 분류 flag를 "
    "적용했다. 모든 flag가 충족되면 BALANCED_FOLLOWUP_PRIORITY로 분류한다. "
    "이 flag들은 실험적으로 보정된 절대 통과선이나 사전등록된 임상 판정선이 아니며, 저장된 결과에 적용한 "
    "탐색적 분류 규칙이다.")
make_table(doc,
    ["탐색적 flag", "충족 조건", "주의"],
    [
        ["GNINA 경험적 affinity", "≤ −6.5 kcal/mol", "Vina 계열 추정 점수, 실측 결합 에너지 아님"],
        ["CNN pose score", "≥ 0.70", "GNINA pose 품질 지표, 측정값 아님"],
        ["ESOL MLP 예측 logS", "≥ −5.0", "BRAF 영역 실제 용해도 오차 보정 안 됨"],
        ["AMES·hERG·DILI·ClinTox", "각 < 0.50", "모델 양성 클래스 점수, 실제 독성 판정 아님"],
        ["구조 경고", "PAINS=0, BRENK≤1", "구조적 주의 표시만으로 탈락 확정하지 않음"],
        ["QED", "≥ 0.35", "RDKit 약물 유사성 기술자, 약물 효능 아님"],
        ["Ro5 위반", "≤ 1", "약물 유사성 참고 규칙, 예외 존재"],
    ],
    col_widths=[1.4, 1.6, 2.2])
add_table_src(doc, "출처: docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md; "
    "experiment/screening/independent_chembl/gnina_pilot/final_selection/20_compounds_evidence_flags.csv")

add_body(doc,
    "기본 조건(7개 flag 모두 충족)에서는 정확히 2개 화합물만 모든 기준을 통과했다: CHEMBL7312, "
    "CHEMBL266979. 임계값 민감도 시험(동일한 20개, 원본 데이터 그대로)에서는:")
make_table(doc,
    ["조건", "affinity", "pose", "logS", "독성 점수", "통과 개수", "해당 화합물"],
    [
        ["엄격", "≤ −7.0", "≥ 0.75", "≥ −4.5", "각 < 0.45", "1개", "CHEMBL266979"],
        ["기본", "≤ −6.5", "≥ 0.70", "≥ −5.0", "각 < 0.50", "2개", "CHEMBL7312, CHEMBL266979"],
        ["완화", "≤ −6.0", "≥ 0.65", "≥ −5.5", "각 < 0.55", "3개", "CHEMBL7312, CHEMBL266979, CHEMBL6502"],
    ],
    col_widths=[0.7, 0.8, 0.8, 0.8, 1.0, 0.6, 1.6])
add_table_src(doc, "출처: experiment/screening/independent_chembl/gnina_pilot/final_selection/cutoff_sensitivity.csv")

add_body(doc,
    "이 보정은 임계값 민감도를 보여주는 계산이며, 임상 기준을 새로 발견했다는 주장이 아니다. "
    "CHEMBL6435는 GNINA affinity −8.82084 kcal/mol로 가장 음수이나 CNN pose 0.45689, logS −5.8196, "
    "hERG 0.7664, QED 0.2407로 여러 지표 사이 상충을 보여주는 비교 사례다. Vina 계열 점수가 가장 낮은 "
    "물질을 자동 채택하지 않는다.")

doc.add_page_break()

# ============================================================ §4. 최종 후보의 구조
add_heading1(doc, "4. 최종 후보 물질의 구조와 선정 과정")

add_heading2(doc, "4.1 최종 두 후보의 예측 지표 비교")
add_body(doc,
    "CHEMBL7312와 CHEMBL266979의 저장 SMILES와 다중 모델 예측·실제 도킹 결과를 아래 표에 정리한다. "
    "두 화합물 모두 미지정 입체중심이 1개 있으며, 개발 세트 469개 대비 최대 Morgan 유사도가 약 0.15로 "
    "GNN 외삽이 매우 크다. 강한 GNN pIC50 예측은 실측 활성과 무관하다.")
make_table(doc,
    ["지표", "CHEMBL7312", "CHEMBL266979", "단위/참고"],
    [
        ["SMILES (canonical)", "CC(C)(C)NCC(O)COC(=O)C1CCCC1", "CCCCC(C)(O)C/C=C/[C@H]1[C@H](O)CC(=O)[C@@H]1CC/C=C\\CCC(=O)OC", "저장값"],
        ["분자량 (Da)", "243.347", "380.525", "RDKit"],
        ["GNN 예측 pIC50", "10.1425", "10.2170", "예측값, 실측 아님"],
        ["ESOL MLP 예측 logS", "−2.2065", "−4.2647", "예측값, 실측 아님"],
        ["GNINA rank-1 affinity", "−6.8475", "−7.7410", "kcal/mol, 추정 점수"],
        ["GNINA rank-1 CNN pose", "0.7212", "0.8245", "pose 품질 지표"],
        ["hERG (ADMET-AI)", "0.2493", "0.3816", "양성 클래스 점수"],
        ["DILI (ADMET-AI)", "0.0219", "0.0974", "양성 클래스 점수"],
        ["AMES (ADMET-AI)", "0.0709", "0.3312", "양성 클래스 점수"],
        ["QED", "0.7179", "0.3981", "약물 유사성 기술자"],
        ["PAINS / BRENK", "0 / 0", "0 / 1", "구조 경고"],
        ["미지정 입체중심 수", "1", "1", "원본 SMILES 기준"],
        ["최대 Morgan 유사도 (469 개발 세트)", "0.1494", "0.1414", "외삽 위험 큼"],
        ["5I4와 4 Å 접촉 잔기 (공통 수)", "11 (공통 9)", "15 (공통 14)", "기하학적 접촉, H-bond 아님"],
    ],
    col_widths=[1.9, 1.2, 1.2, 1.0])
add_table_src(doc, "출처: experiment/screening/independent_chembl/gnina_pilot/final_selection/balanced_followup_shortlist.csv; "
    "pilot_20_complete_multimodel_after_retry.csv; "
    "experiment/screening/independent_chembl/gnina_pilot/final_selection/gnina_top1_contact_geometry.csv; "
    "experiment/screening/independent_chembl/gnina_pilot/final_selection/structure_evidence/structure_details.json")

add_figure(doc,
    os.path.join(ROOT, "experiment", "screening", "independent_chembl", "gnina_pilot",
                 "final_selection", "priority_2D_structures.png"),
    "그림 4. CHEMBL7312(왼쪽)와 CHEMBL266979(오른쪽)의 2D 구조. "
    "출처: experiment/screening/independent_chembl/gnina_pilot/final_selection/priority_2D_structures.png")

add_figure(doc,
    os.path.join(ROOT, "experiment", "screening", "independent_chembl", "gnina_pilot",
                 "final_selection", "gnina_two_score_comparison.png"),
    "그림 5. CHEMBL7312·CHEMBL266979의 GNINA rank-1 affinity 및 CNN pose score 비교. "
    "출처: experiment/screening/independent_chembl/gnina_pilot/final_selection/gnina_two_score_comparison.png")

add_body(doc,
    "두 후보는 서로 다른 측면에서 검토 우선순위로 삼았다. CHEMBL7312는 낮은 분자량(243.3 Da), "
    "상대적으로 유리한 예측 logS(−2.21), 높은 QED(0.718), 낮은 hERG/DILI/AMES 양성 점수, "
    "PAINS 0·BRENK 0이라는 물성·ADMET 균형 측면에서 1차 후속 검토 후보로 표기한다. "
    "도킹 측면에서는 rank-1 affinity −6.8475 kcal/mol, CNN pose 0.7212로 중간 정도다.")
add_body(doc,
    "CHEMBL266979는 GNINA rank-1 affinity −7.7410 kcal/mol, CNN pose 0.8245로 두 도킹 지표 모두 "
    "CHEMBL7312보다 유리하고, 5I4 공결정 리간드의 19개 heavy-atom 접촉 잔기 중 14개와 4 Å 이내 기하학적 "
    "접촉이 겹친다(Jaccard 0.700). 그러나 분자량이 더 크고(380.5 Da), 예측 logS −4.26로 낮으며, "
    "QED 0.398, BRENK 경고 1개가 있다. 이 화합물을 도킹·포즈 측면의 대안 후보로 표기한다.")
add_body(doc,
    "두 화합물 중 하나를 임상적으로 '최종 신약'으로 선언하지 않는다. 강한 GNN pIC50 예측은 실측활성과 "
    "무관하고, 469개 개발 세트와의 구조적 유사도가 약 0.15로 매우 낮아 외삽 위험이 크다. "
    "접촉 잔기 수는 실제 수소결합·결합 자유에너지·활성/선택성의 증거가 아니다.")

add_heading2(doc, "4.2 CHEMBL7312의 분자 구조 설명")
add_body(doc,
    "CHEMBL7312의 분자식은 C₁₃H₂₅NO₃, 분자량 243.347 Da이다. 저장소 원본 SMILES "
    "CC(C)(C)NCC(O)COC(=O)C1CCCC1을 RDKit으로 해석한 결과, 다섯 탄소로 이루어진 포화 cyclopentane "
    "고리가 고리 밖 carbonyl 탄소에 연결되어 있다. 전체 연결 순서는 "
    "cyclopentane–C(=O)–O–CH₂–CH(OH)–CH₂–NH–C(CH₃)₃이다. "
    "즉 cyclopentanecarboxylate 부분과 세 탄소의 아미노알코올 사슬을 에스터(ester) 1개가 연결하고, "
    "사슬 끝의 2차 아민(secondary amine)에는 tert-butyl기가 붙어 있다.")
add_body(doc,
    "구조에서 확인되는 작용기는 에스터 1개, 2차 알코올 1개, 2차 아민 1개, tert-butyl 1개이며, "
    "방향족 고리와 C=C 이중결합은 없다. OH를 가진 사슬 탄소(원자 인덱스 6)는 입체중심이나 원본 SMILES는 "
    "그 배치(CIP)를 지정하지 않는다(미지정 입체중심 1개). HBD 2, HBA 4, 회전 가능 결합 5개(RDKit Strict), "
    "중심 고리 1개(포화 cyclopentane), 방향족 고리 0개다.")
add_body(doc,
    "이 구조는 비교 대상보다 작고 회전 가능 결합이 적으며 아민·알코올·에스터를 함께 가진다. "
    "그러나 이 구조 차이만으로 더 잘 녹거나 더 강하게 결합한다고 확정하지 않는다. "
    "용해도·활성·독성 결과는 해당 모델의 별도 예측값을 인용하며, 작용기의 존재를 BRAF 결합 기전이나 "
    "약효 증거로 바꾸지 않는다.")

add_heading2(doc, "4.3 CHEMBL266979의 분자 구조 설명")
add_body(doc,
    "CHEMBL266979의 분자식은 C₂₂H₃₆O₅, 분자량 380.525 Da이다. 저장소 원본 SMILES "
    "CCCCC(C)(O)C/C=C/[C@H]1[C@H](O)CC(=O)[C@@H]1CC/C=C\\CCC(=O)OC를 RDKit으로 해석한 결과, "
    "중심은 비방향족 5원 cyclopentanone 고리(고리 안 케톤 1개)이며, 고리 탄소 하나에 2차 알코올이 있다.")
add_body(doc,
    "인접한 두 고리 탄소에서 서로 다른 긴 측쇄가 뻗는다. 한쪽 측쇄는 "
    "고리–CH=CH–CH₂–C(OH)(CH₃)–CH₂–CH₂–CH₂–CH₃으로 이어지며, 이 C=C는 E 입체배치, "
    "가지친 OH 탄소의 알코올은 3차 알코올(tertiary alcohol)이다. "
    "다른 쪽 측쇄는 고리–CH₂–CH₂–CH=CH–CH₂–CH₂–C(=O)–O–CH₃으로 이어지는 methyl ester 말단 사슬이며, "
    "이 C=C는 Z 입체배치다. 전체 구조에서 고리 케톤 1개, 에스터(methyl ester) 1개, 알코올 2개(2차 1·3차 1), "
    "C=C 이중결합 2개(E 1·Z 1)가 확인된다. 질소와 방향족 고리는 없다.")
add_body(doc,
    "원본 SMILES에는 고리의 사면체 입체중심 3개(원자 인덱스 10·11·16, CIP R·R·R)가 지정되어 있고, "
    "가지친 3차 알코올 탄소의 입체배치는 미지정이다(입체중심 총 4개 중 지정 3·미지정 1). "
    "HBD 2, HBA 5, 회전 가능 결합 12개(RDKit Strict), 중심 고리 1개(cyclopentanone), 방향족 고리 0개다.")
add_body(doc,
    "CHEMBL7312보다 분자량이 더 크고 회전 가능 결합이 많으며 긴 탄소 사슬을 갖는다는 점이 구조 비교의 "
    "근거다. 두 OH와 carbonyl들이 존재하지만, 이것만으로 높은 용해도·선택성·안전성을 보장하지 않는다. "
    "긴 측쇄의 존재와 도킹 점수 차이를 인과적 구조활성관계(SAR)로 단정하지 않는다. "
    "원자 인덱스는 RDKit 원본 SMILES 기준 0-based 인덱스이므로 IUPAC 위치 번호로 쓰지 않는다.")

doc.add_page_break()

# ============================================================ §5. 분자 구조 탐색 확장 (REINVENT4)
add_heading1(doc, "5. REINVENT4를 이용한 분자 구조 탐색 확장")

add_heading2(doc, "5.1 세 생성 실험의 구분")
add_body(doc,
    "교수님 과제의 REINVENT 활용 의도는 기존 ChEMBL 리스트 밖 분자 구조 생성뿐 아니라, "
    "virtual screening으로 선별한 구조를 출발점으로 다양한 구조를 만들어 추가 화학 공간을 탐색하는 것이다. "
    "이를 위해 본 프로젝트는 REINVENT4의 세 가지 생성 실험을 실제로 수행했으며, 각 실험은 입력·목적·출력이 "
    "다르다.")

make_table(doc,
    ["실험", "출발점·입력", "생성 방식", "실제 출력 → 필터", "후속 평가 범위"],
    [
        ["① 사전학습 prior RNN\n(비조건부)",
         "PubChem pretrained prior\n(공식 checkpoint)",
         "비조건부 샘플링;\nBRAF 전이학습 아님",
         "96 요청 → 91 출력 →\n74개 고유 구조 / 72 scaffold",
         "GNN·MLP·ADMET(104열)\n완료; GNINA 미실시"],
        ["② BRAF train-only\n전이학습 RNN",
         "공식 prior →\nBRAF strict train 분할\npIC50≥7인 293개 SMILES",
         "같은 RNN 아키텍처\n2 epochs, batch 32,\nseed 42",
         "80 요청 → 77 출력 →\n58개 구조 / 56 scaffold",
         "GNN·MLP 완료;\nADMET·GNINA 미실시"],
        ["③ 두 최종 후보 직접 입력\nMol2Mol (조건부)",
         "CHEMBL7312·CHEMBL266979\ncanonical SMILES 직접 입력",
         "REINVENT4 Mol2Mol\n조건부 유사체 생성;\nseed당 48 요청",
         "80 출력 → 20개 유사체\n/ 14 scaffolds\n(7312 유래 13, 266979 유래 7)",
         "GNN·MLP·ADMET 완료;\nGNINA: 유사체 19+대조 2\n성공·1실패·105 poses"],
    ],
    col_widths=[1.0, 1.1, 0.85, 1.1, 1.05])
add_table_src(doc, "출처: experiment/results/reinvent4_cpu/generation_qc_manifest.json; "
    "experiment/results/reinvent4_tl_cpu/generation_qc_manifest.json; "
    "experiment/results/reinvent4_lead_mol2mol/mol2mol_generation_manifest.json; "
    "experiment/results/mol2mol_gnina_22/validation/audit.json")

add_body(doc,
    "세 생성 실험은 같은 REINVENT4 RNN 계열의 서로 다른 작업 모드이며, 서로 다른 딥러닝 생성 아키텍처 "
    "세 개로 부풀리지 않는다. 다만 단순 비조건부 생성(prior), BRAF 활성 데이터 기반 전이학습(TL), "
    "최종 선별 후보를 직접 입력한 조건부 생성(Mol2Mol)으로 화학 공간 확장 방법을 비교했다는 점에서 "
    "가산점 맥락에서 설명한다. 전이학습은 소량의 활성 관련 분자 구조 분포에 편향을 주었을 뿐이며, "
    "생성된 58개가 실제 BRAF 저해 활성을 갖는다는 확인이 없다.")

add_heading2(doc, "5.2 사전학습 prior RNN — 비조건부 생성 74개")
add_body(doc,
    "공식 REINVENT4 v4.8(MolecularAI/REINVENT4, git commit 80a8d21aefd9c0d3ec806377522effb30cfca12a)의 "
    "PubChem pretrained prior(checkpoint SHA256 fe8cd1678452ad292a8f93e97cb19a85959b729e17113e157180d5e69ae89ef3, "
    "Zenodo 20701824)를 사용해 CPU에서 seed 42로 비조건부 샘플링을 수행했다. "
    "96 요청에서 91개 SMILES 출력, RDKit 유효성·중복·기존 BRAF 469·1,200 라이브러리와의 중복 제외, "
    "Lipinski Ro5 ≤1, 비어 있지 않은 Murcko scaffold, scaffold당 최대 2개 조건 적용 후 "
    "74개 고유 구조/72 scaffold가 남았다. 이 74개는 비조건부 생성물이며 BRAF 타겟 조건부 생성이나 "
    "강화 학습과 무관하다.")
add_body(doc,
    "생성된 74개 구조 전부에 기존 BRAF GCN/GNN과 ESOL MLP 체크포인트를 재사용해 활동·logS 예측을 수행했고 "
    "(탐색적 pIC50 범위 7.2845–10.4511, logS −6.8941–−1.4107), ADMET-AI v2.0.1로 74개×104 특성 추론"
    "(결측 0)을 완료했다. 현재 이 74개에는 실제 GNINA 도킹이 없다. 예측은 실측 IC50·logS·독성이 아니다.")

add_figure(doc,
    os.path.join(ROOT, "experiment", "results", "reinvent4_cpu", "figures",
                 "reinvent4_eight_diverse_generated_2D.png"),
    "그림 6. REINVENT4 prior로 생성된 대표 8개 구조의 2D 격자 (원본 940×1220, 2열×4행). "
    "상단 2행·하단 2행으로 분할해 사용. "
    "출처: experiment/results/reinvent4_cpu/figures/reinvent4_eight_diverse_generated_2D.png")
add_figure(doc,
    os.path.join(ROOT, "experiment", "results", "reinvent4_cpu", "figures",
                 "reinvent4_generated_activity_solubility.png"),
    "그림 7. REINVENT4 prior 생성 74개의 GNN 예측 pIC50 vs MLP 예측 logS 산포. "
    "출처: experiment/results/reinvent4_cpu/figures/reinvent4_generated_activity_solubility.png")

add_heading2(doc, "5.3 BRAF train-only 전이학습 RNN — 58개 생성")
add_body(doc,
    "공식 prior에서 BRAF V600E strict assay의 train 분할(469개 중 403개) 안 pIC50 ≥ 7인 293개 SMILES로 "
    "같은 REINVENT4 RNN 가중치를 2 epochs, batch size 32, seed 42로 조정했다. "
    "Validation 14개, held-out test 45개는 학습에 사용하지 않았다 "
    "(adapted agent SHA256 76377b3a89c3e5170af99cde7ca2468488fd1eff9826050f67264964f2cf3dad).")
add_body(doc,
    "이 전이학습 agent에서 80 요청 → 77개 SMILES 출력 → RDKit/QC 필터 후 58개 고유 구조/56 scaffold가 "
    "남았다(Ro5 위반 18, acyclic 1 제외). 이후 기존 BRAF GNN·ESOL MLP로 58개 전부를 예측했다 "
    "(pIC50 7.278–9.023, logS −6.831–−2.336). "
    "전이학습 생성 58개에는 현재 GNN·MLP까지만 수행했고 ADMET·GNINA 또는 습식 실험은 실행하지 않았다. "
    "이 58개는 최종 두 후보에서 직접 파생한 집합이 아니며, prior 74개와 함께 생성형 구조의 탐색 범위를 "
    "보여주는 별도 집합이다. "
    "두 집합 모두 실제 BRAF 억제 활성 증명이 없다.")

add_heading2(doc, "5.4 두 최종 후보 직접 입력 Mol2Mol — 20개 유사체 생성 및 후속 도킹")
add_body(doc,
    "가상 스크리닝 최종 두 후보 CHEMBL7312와 CHEMBL266979의 canonical SMILES를 직접 입력으로 사용해, "
    "REINVENT4 공식 Mol2Mol prior(Zenodo 20701824, "
    "pubchem_ecfp4_with_count_with_rank_reinvent4_dict_voc.prior, SHA256 "
    "3bdf03adb4e77f21a1d344adcb8b2e18f06004cf9b9f276e412c5a7c4468ea31)에서 조건부 유사체 생성을 수행했다. "
    "CPU, seed 42, multinomial, temperature 1.0, randomize_smiles=true, seed당 48 요청(총 96)으로 "
    "실제 80개 SMILES가 출력되었다.")
add_body(doc,
    "후처리 필터(RDKit 단일 유효 구조, strict BRAF 469·기존 ChEMBL 1200·이전 REINVENT prior 74·"
    "BRAF TL 58·seed 2개와 정확한 canonical SMILES 중복 제외, Ro5 ≤1, 비어 있지 않은 Murcko scaffold, "
    "원래 자기 seed 대비 Morgan radius2/2048bits Tanimoto 0.35 이상 1.0 미만, scaffold당 최대 2개, "
    "프로젝트 기존 구조 중복 제외)를 적용하여 20개 신규 유사체(14개 Murcko scaffold)를 확보했다 "
    "(CHEMBL7312 유래 13, CHEMBL266979 유래 7). 80개 중 12개는 유사도 창 밖, 48개는 scaffold 할당량 "
    "초과로 제외되었다.")
add_figure(doc,
    os.path.join(ROOT, "experiment", "results", "reinvent4_lead_mol2mol", "report_figures",
                 "mol2mol_2_seeds_6_analogue_2D.png"),
    "그림 8. 두 seed(CHEMBL7312·CHEMBL266979)와 대표 유사체 6개의 2D 격자 "
    "(원본 1000×1400, 2열×4행). 상단 2행: CHEMBL7312 seed + 유사체, "
    "하단 2행: CHEMBL266979 seed + 유사체로 분할. "
    "출처: experiment/results/reinvent4_lead_mol2mol/report_figures/mol2mol_2_seeds_6_analogue_2D.png")

add_body(doc,
    "Mol2Mol 생성 20개는 입체표기 포함 canonical SMILES 기준 20개, 입체표기를 제거한 연결성 기준 18개, "
    "Murcko scaffold 기준 14개다. 0003/0012는 같은 연결성에서 반대 입체표기, 0015/0016은 같은 연결성에서 "
    "입체 미지정/지정 차이이므로 '20개 서로 다른 골격'으로 쓰지 않는다. "
    "prior 74개 + TL 58개 + Mol2Mol 20개 합계는 입체표기 기준 152개/연결성 기준 150개이며, "
    "이는 프로젝트 내부 중복 제외 기준에서의 수일 뿐 전 세계 문헌·특허에서의 신규성 검증이 아니다.")

add_heading2(doc, "5.5 Mol2Mol 유사체 후속 평가 — GNN·MLP·ADMET 및 GNINA 도킹")
add_body(doc,
    "Mol2Mol 생성 20개 각각에 기존 BRAF GNN·ESOL MLP·ADMET-AI v2.0.1(104열, 결측 0)을 실제로 적용하여 "
    "예측을 완료했다. 자기 seed 대비 GNN 예측 pIC50가 높은 9행, MLP 예측 logS가 높은 6행, "
    "두 예측 모두 높은 4행(연결성 기준 3개)이 있었다. 4행의 pIC50 예측 차이는 0.032–0.096이며, "
    "기존 GNN test MAE 약 0.84는 전체 시험 집합 오차 크기의 참고값일 뿐 개별 예측의 신뢰구간이나 "
    "두 예측 차이의 통계적 유의성 임계값이 아니다. 별도 불확실성 검정이나 생물학적 검증을 하지 않았으므로 "
    "실제 약효 개선으로 주장하지 않는다.")
make_table(doc,
    ["예측 비교 (20개 Mol2Mol 유사체)", "자기 seed보다 높은 행 수", "연결성 기준", "참고"],
    [
        ["GNN 예측 pIC50 상승", "9행", "—", "test MAE 약 0.84; 개별 신뢰구간 아님"],
        ["MLP 예측 logS 상승", "6행", "—", "ESOL→BRAF domain shift 존재"],
        ["두 예측 동시 상승", "4행", "3 연결성", "pIC50 차이 0.032–0.096"],
        ["두 예측 동시 상승 ∩ 도킹 두 방향 동시 개선", "0", "0", "교집합 없음; 결론 도출 금지"],
    ],
    col_widths=[1.8, 1.0, 0.8, 2.0])
add_table_src(doc, "출처: experiment/results/reinvent4_lead_mol2mol/current_evidence/audit.json; "
    "experiment/results/reinvent4_lead_mol2mol/report_figures/mol2mol_20_vs_own_seed_predicted_deltas.csv")

add_body(doc,
    "ADMET 양성 점수 비교에서는 20개 유사체 각각의 AMES·hERG·DILI·ClinTox 점수 변화를 자기 seed와 "
    "비교했다. hERG는 7개 유사체에서 낮아지고 13개에서 높아졌으며(Δ 최대 +0.490), "
    "ClinTox는 6개 낮아지고 14개에서 높아졌다(Δ 최대 +0.090). "
    "양성 점수 감소를 실제 독성 감소나 안전성 입증으로 해석하지 않으며, 서로 다른 endpoint 점수를 "
    "합산해 검증되지 않은 안전성 종합점수를 만들지 않는다.")
make_table(doc,
    ["ADMET endpoint", "자기 seed보다 낮은 행", "높은 행", "Δ 최소", "Δ 최대"],
    [
        ["AMES", "10", "10", "−0.1883", "+0.1771"],
        ["hERG", "7", "13", "−0.2730", "+0.4903"],
        ["DILI", "8", "12", "−0.0397", "+0.2234"],
        ["ClinTox", "6", "14", "−0.0370", "+0.0899"],
    ],
    col_widths=[1.3, 1.1, 0.8, 1.0, 1.0])
add_table_src(doc, "출처: experiment/results/reinvent4_lead_mol2mol/current_evidence/audit.json "
    "(ADMET_endpoint_comparisons)")

add_heading2(doc, "5.6 Mol2Mol GNINA 도킹 — 실제 결과와 자기 seed 비교")
add_body(doc,
    "2026-12-07 Colab(Tesla T4, RDKit 2026.09.3, GNINA v1.3.3)에서 Mol2Mol 생성 20개 유사체와 "
    "같은 실행의 출발 구조 대조 2개(CHEMBL7312·CHEMBL266979)를 7P3V chain B·5I4 포켓에 실제 도킹했다. "
    "입력 22개 모두를 시도했고, 결과는 유사체 19개 + 대조 2개 도킹 성공, 유사체 1개 준비 실패, "
    "GNINA 단계 실패 0, 미시도 0, 실제 105 poses(유사체 95 + 대조 10)이다. "
    "실패 1개(M2M_CHEMBL7312_0011)는 원래 입체표기를 보존한 여섯 번의 ETKDGv3 임베딩 시도에서 "
    "MMFF/UFF 미수렴으로 준비 단계에서 실패했다. 이는 GNINA 실행 전 실패이며, 화합물의 화학적 존재 "
    "불가능성을 증명하지 않는다. 실패 행과 점수 공란은 삭제하고 0으로 채우지 않는다.")
make_table(doc,
    ["구분", "입력", "도킹 성공", "준비 실패", "GNINA 실패", "미시도", "실제 poses"],
    [
        ["Mol2Mol 유사체", "20", "19", "1", "0", "0", "95"],
        ["같은 실행 출발 구조 대조", "2", "2", "0", "0", "0", "10"],
        ["합계", "22", "21", "1", "0", "0", "105"],
    ],
    col_widths=[1.4, 0.5, 0.7, 0.7, 0.7, 0.6, 0.85])
add_table_src(doc, "출처: experiment/results/mol2mol_gnina_22/validation/audit.json; "
    "experiment/results/mol2mol_gnina_22/analysis/summary.json")
add_figure(doc,
    os.path.join(ROOT, "experiment", "results", "mol2mol_gnina_22", "analysis", "figures",
                 "mol2mol_rank1_docking_deltas.png"),
    "그림 9. Mol2Mol 유사체 19개의 자기 seed 대비 GNINA rank-1 affinity·CNN pose 변화. "
    "출처: experiment/results/mol2mol_gnina_22/analysis/figures/mol2mol_rank1_docking_deltas.png")

add_body(doc,
    "도킹 비교의 분모는 성공한 유사체 19행(연결성 17개)이며, 같은 실행의 자기 출발 구조 대조 점수를 "
    "기준으로 한다. 과거 기록이 수치상 같더라도 새 명령·로그·SDF가 존재하는 이번 대조를 출처로 사용한다. "
    "자기 seed 대비 rank-1 affinity가 더 음수인 것(더 좋은 방향)은 8행(연결성 7개), "
    "rank-1 CNN pose score가 높은 것은 3행(연결성 3개), 두 방향 모두 해당하는 것은 3행(연결성 3개)이다. "
    "별도 지표인 CNN affinity가 높은 것은 13행(연결성 12개)으로, 각 방향을 별도로 보고하며 원시 점수를 "
    "합산하지 않는다.")
make_table(doc,
    ["도킹 비교 (성공 유사체 19행, 연결성 17개)", "행 수", "연결성 수"],
    [
        ["rank-1 affinity 더 음수 (자기 seed보다 개선 방향)", "8", "7"],
        ["rank-1 CNN pose score 더 높음", "3", "3"],
        ["두 방향 모두 해당", "3", "3"],
        ["rank-1 CNN affinity 더 높음 (별도 지표)", "13", "12"],
    ],
    col_widths=[2.6, 0.7, 0.9])
add_table_src(doc, "출처: experiment/results/mol2mol_gnina_22/analysis/summary.json "
    "(same_run_rank1_comparison)")

add_body(doc,
    "두 도킹 방향이 모두 자기 seed보다 좋은 3개는 M2M_CHEMBL7312_0001, M2M_CHEMBL266979_0002, "
    "M2M_CHEMBL7312_0010이며, 이 3개는 모두 자기 seed보다 GNN 예측 pIC50가 낮다. "
    "한편 기존 GNN·MLP 예측이 동시에 높은 4행(0004·0006·0015·0016, 연결성 3개)과 위 도킹 두 방향 "
    "동시 개선 3행의 교집합은 0이다.")
make_table(doc,
    ["유사체", "Δrank-1 affinity\n(kcal/mol)", "ΔCNN pose", "ΔGNN pIC50\n예측", "ΔMLP logS\n예측", "주요 주의"],
    [
        ["M2M_CHEMBL7312_0001", "−0.4405", "+0.0261", "−0.8900", "+0.2235", "hERG↓이나 AMES·DILI·ClinTox↑; 독성 상충"],
        ["M2M_CHEMBL266979_0002", "−0.0957", "+0.0597", "−0.0421", "−0.1012", "4개 독성 점수↓이나 BRENK 2개; logS↓"],
        ["M2M_CHEMBL7312_0010", "−1.5338", "+0.0383", "−1.0033", "−1.5054", "hERG 0.249→0.717; 다른 독성도↑; logS·GNN↓"],
    ],
    col_widths=[1.3, 0.85, 0.7, 0.8, 0.8, 1.55])
add_table_src(doc, "출처: experiment/results/mol2mol_gnina_22/analysis/three_docking_improved_tradeoffs.csv; "
    "analysis/summary.json (three_docking_direction_examples)")
add_figure(doc,
    os.path.join(ROOT, "experiment", "results", "mol2mol_gnina_22", "analysis", "figures",
                 "mol2mol_three_docking_improved_tradeoffs.png"),
    "그림 10. 도킹 두 방향 동시 개선 3개 유사체의 GNN·logS·ADMET 지표 변화. "
    "출처: experiment/results/mol2mol_gnina_22/analysis/figures/mol2mol_three_docking_improved_tradeoffs.png")

add_body(doc,
    "예외 사례: M2M_CHEMBL7312_0008의 rank-1 affinity는 +6.64231 kcal/mol(양수)이며, "
    "동일 분자의 최소 affinity −7.57984 kcal/mol은 pose 2에 있다. 더 좋은 pose 값으로 rank-1을 교체하지 "
    "않고 원본 rank-1을 유지한다. rank-1이 최소 affinity pose가 아닐 수 있음을 보고한다. "
    "이 10개 유사체는 rank-1과 최소 affinity가 다르다.")
add_body(doc,
    "도킹 비교 결과는 모두 단일 준비 구조·단일 실행의 탐색적 계산이며, 통계적 유의성이나 실제 약효·"
    "안전성 개선을 입증하지 않는다. 양성자화 상태·호변이성질체·미지정 입체중심의 전체 열거 실험도 아니다. "
    "기존 독립 ChEMBL 후보 20개/100poses와 이번 19유사체+2대조/105poses는 별도 실험이며, "
    "두 대조가 기존 집합에도 있으므로 단순히 41개 독립 후보라고 합산하지 않는다. "
    "prior 74개와 TL 58개에는 실제 GNINA가 없으며, 그 사실을 Mol2Mol 19개 도킹 성공과 구분한다.")

doc.add_page_break()

# ============================================================ §6. 한계와 결론
add_heading1(doc, "6. 과학적 한계와 결론")

add_heading2(doc, "6.1 자료·방법 한계")
add_body(doc,
    "본 프로젝트의 ChEMBL 스크리닝 라이브러리는 약 292만 개 ChEMBL 화합물 중 API 첫 6개 연속 페이지"
    "(각 500건, 기본 정렬)에서 수집한 편향된 제한 표본이다. 무작위·층화·활성순 표본이 아니며, "
    "전체 ChEMBL을 전수 탐색한 것이 아니다. 당시 원본 3,000행 전체는 보존되지 않아 동일 표본 재호출이 "
    "보장되지 않는다.")
add_body(doc,
    "BRAF 활성 모델 학습 자료 469개는 엄격한 V600E 변이 근거 심사로 수집했으나, "
    "499개 엄격 assay 행 중 343개의 assay description이 'unknown origin' 등으로 assay 이질성을 내포한다. "
    "개발 세트와 신규 스크리닝 후보 간 화학 공간이 크게 달라(GNN test MAE 약 0.84 pIC50, "
    "개발 세트 대비 최대 Morgan 유사도 약 0.15), 모델 예측값의 외삽 위험이 크다.")
add_body(doc,
    "ESOL MLP의 logS 예측은 ESOL 학습 영역과 BRAF 후보 영역 사이의 domain shift로 인해 BRAF 실제 "
    "용해도를 정확히 반영한다고 보장할 수 없으며, ADMET-AI의 분류 점수는 실측 독성·안전성 측정이 아니다. "
    "GNINA의 경험적 affinity와 CNN pose score는 추정 점수·pose 품질 지표이며 실측 결합 자유에너지가 아니다. "
    "고정 수용체·단일 컨포머·미지정 입체중심·protonation/tautomer 미열거가 도킹 모델의 한계다.")

add_heading2(doc, "6.2 생성 결과 해석 경계")
add_body(doc,
    "REINVENT4 prior 74개, BRAF train-only TL 58개, Mol2Mol 20개는 모두 생성 모델 출력이며, "
    "생성물의 실측 BRAF V600E 저해 활성·표적 조건부 RL·임상시험 검증이 수행되지 않았다. "
    "생성물의 BRAF 억제 능력이나 생체 안전성을 입증하지 않는다. "
    "Mol2Mol 20개 중 19개가 실제 GNINA 도킹에 성공했으나, 실측 활성은 여전히 없다.")
add_body(doc,
    "Mol2Mol 도킹에서 자기 seed보다 affinity와 CNN pose가 동시에 좋은 방향인 3개가 발견되었으나, "
    "이 3개는 모두 GNN 예측 pIC50가 낮고 ADMET·logS와 상충이 있다. "
    "교집합 0이라는 사실을 여러 평가가 같은 후보를 지지한다는 결론으로 바꾸지 않는다. "
    "서로 다른 모델의 원시 점수를 합산하지 않으며, 전체 지표가 모두 개선됐다고 결론내리지 않는다.")

add_heading2(doc, "6.3 결론")
add_body(doc,
    "본 프로젝트는 BRAF V600E 변이 양성 흑색종을 대상으로, Random Forest(GNN 비교용 고전 ML), "
    "GCN GNN, ESOL MLP, ADMET-AI v2.0.1, GNINA v1.3.3, REINVENT4의 여섯 모델 계열을 단계적으로 조합해 "
    "계산 기반 가상 스크리닝을 수행했다. ChEMBL API 첫 3,000건 제한 표본에서 1,200개 스크리닝 입력을 "
    "구성하고, 기존 GNN·MLP·ADMET 예측과 scaffold 다양성을 고려해 20개 도킹 후보를 선정, "
    "GNINA로 20개 전부 도킹 성공·100poses를 얻었다.")
add_body(doc,
    "20개 후보의 다중 모델 출력을 탐색적 7개 flag와 임계값 민감도로 평가하여, "
    "CHEMBL7312(물성·ADMET 균형)와 CHEMBL266979(도킹·포즈 측면)를 계산상 우선 검토 후보로 추렸다. "
    "두 후보의 실제 2D 구조와 작용기·입체화학을 RDKit으로 검증하고, 각 모델의 예측값과 실제 도킹 점수를 "
    "구분해 보고했다. 두 화합물은 실험적으로 검증된 약효·안전성이나 임상적 유효성을 주장하지 않는다.")
add_body(doc,
    "REINVENT4로는 (i) 비조건부 prior 생성 74개, (ii) BRAF train-only 전이학습 생성 58개, "
    "(iii) 최종 두 후보를 직접 입력한 Mol2Mol 조건부 생성 20개의 세 가지 구조 생성 실험을 수행했고, "
    "Mol2Mol 유사체 19개 + 대조 2개의 실제 GNINA 도킹(105 poses)과 자기 seed 비교를 완료했다. "
    "준비 실패 1건과 M2M_CHEMBL7312_0008의 양수 rank-1 affinity 등 예외도 그대로 보고했다. "
    "이를 통해 선별 구조를 출발점으로 한 추가 화학 공간 탐색과 동일 기준 후속 비교를 연결했으며, "
    "생성 성공과 약효 검증을 구분했다.")
add_body(doc,
    "본 연구의 의미는 실제 모델·산출물·검산된 데이터를 바탕으로 계산 스크리닝과 생성 확장을 연결했다는 데 "
    "있으며, 제시된 후보들은 추가 실험 검증이 필요한 계산상 우선 검토 대상이다.")

doc.add_page_break()

# ============================================================ 참고문헌
add_heading1(doc, "참고문헌 및 출처")
refs = [
    "NCI Melanoma Treatment (PDQ). https://www.cancer.gov/types/skin/hp/melanoma-treatment-pdq (2026-12-07 확인).",
    "RCSB PDB 7P3V. https://www.rcsb.org/structure/7P3V (2026-12-07 확인).",
    "Schneider et al., J. Med. Chem. 65, 1552–1566 (2022). DOI 10.1021/acs.jmedchem.1c01354.",
    "UniProt P15056 (human BRAF). https://www.uniprot.org/uniprotkb/P15056/entry (2026-12-07 확인).",
    "ChEMBL. https://www.ebi.ac.uk/chembl/explore/compounds/ ; API https://www.ebi.ac.uk/chembl/api/data/molecule.",
    "GNINA v1.3.3. https://github.com/gnina/gnina.",
    "REINVENT4. MolecularAI/REINVENT4, git commit 80a8d21aefd9c0d3ec806377522effb30cfca12a. "
    "https://github.com/MolecularAI/REINVENT4 ; pretrained prior Zenodo 20701824.",
    "ADMET-AI v2.0.1. https://admet.ai.greenstonebio.com/.",
    "DeepChem ESOL (Delaney) 데이터셋. "
    "https://raw.githubusercontent.com/deepchem/deepchem/master/datasets/delaney-processed.csv.",
    "Random Forest·GCN GNN·ESOL MLP 실험: experiment/results/strict_v600e_rf/, "
    "experiment/results/gnn_strict_v600e/, experiment/results/solubility_mlp/.",
    "ADMET-AI 실험: experiment/results/admet_ai/.",
    "GNINA 도킹: experiment/results/gnina_redocking/, experiment/results/gnina_candidates_20/, "
    "experiment/results/mol2mol_gnina_22/.",
    "REINVENT4 prior·TL·Mol2Mol: experiment/results/reinvent4_cpu/, "
    "experiment/results/reinvent4_tl_cpu/, experiment/results/reinvent4_lead_mol2mol/.",
    "최종 후보 구조 근거: experiment/screening/independent_chembl/gnina_pilot/final_selection/structure_evidence/.",
    "모델 다양성·자원 근거: docs/MODEL_DIVERSITY_RESOURCE_EVIDENCE_2026-12-05.md.",
    "최종 후보 선정 근거: docs/FINAL_COMPUTATIONAL_SHORTLIST_2026-12-05.md.",
    "Mol2Mol 생성 근거: docs/REINVENT4_LEAD_SEEDED_MOL2MOL_REPORT_EVIDENCE_2026-12-05.md.",
    "Mol2Mol GNINA 실제 결과: docs/MOL2MOL_GNINA_RESULTS_2026-12-07.md.",
    "현재 상태: docs/RESUME_STATE_2026-12-07.json; "
    "experiment/results/final_submission_precheck/READINESS_STATUS.json.",
    "ChEMBL 표본 근거: docs/CHEMBL_3000_SAMPLING_REPORT_EVIDENCE_2026-12-05.md.",
]
for i, r in enumerate(refs, 1):
    add_body(doc, f"[{i}] {r}", size=9.5, space_after=2)

# ----------------------------------------------------------- 저장
docx_path = os.path.join(REPORT_DIR, "final.docx")
doc.save(docx_path)
print(f"DOCX 저장 완료: {docx_path}")
print(f"파일 크기: {os.path.getsize(docx_path):,} 바이트")
