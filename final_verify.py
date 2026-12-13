#!/usr/bin/env python3
"""최종 보고서 종합 검증"""
import os, fitz
from docx import Document

from pathlib import Path
ROOT = str(Path(__file__).resolve().parent)
R = os.path.join(ROOT, "report")
DOCX = os.path.join(R, "final.docx")
PDF = os.path.join(R, "final.pdf")

print("=" * 60)
print("BRAF V600E 최종 보고서 검증")
print("=" * 60)

# 파일 존재 확인
for f in [DOCX, PDF, os.path.join(R, "REPORT_COVERAGE_AUDIT.md")]:
    print(f"[{'OK' if os.path.exists(f) else 'MISSING'}] {f} ({os.path.getsize(f):,} 바이트)" if os.path.exists(f) else f"[MISSING] {f}")

# DOCX 검증
doc = Document(DOCX)
print(f"\n[DOCX] 문단: {len(doc.paragraphs)}개, 표: {len(doc.tables)}개, 크기: {os.path.getsize(DOCX):,} 바이트")

# 폰트 크기 분포
fs = {}
for p in doc.paragraphs:
    for r in p.runs:
        if r.font.size:
            fs[r.font.size.pt] = fs.get(r.font.size.pt, 0) + 1
print("[DOCX] 폰트 크기 분포:", {k: fs[k] for k in sorted(fs.keys())})

# PDF 검증
pdf = fitz.open(PDF)
print(f"\n[PDF] 페이지 수: {pdf.page_count} (최대 20쪽 → {'OK' if pdf.page_count <= 20 else '초과!'})")
print(f"[PDF] 크기: {os.path.getsize(PDF):,} 바이트")

# PDF 첫 페이지 텍스트 확인
print("\n[PDF] 첫 페이지 텍스트 (표지):")
print(pdf[0].get_text()[:300])

# PDF 전체 텍스트에서 핵심 수치 확인
full = "".join(pdf[i].get_text() for i in range(pdf.page_count))
checks = [
    ("BRAF V600E", "질병·타겟"),
    ("7P3V", "PDB 코드"),
    ("chain B", "사슬"),
    ("5I4", "리간드"),
    ("0.407596", "RMSD"),
    ("0.8318", "RF MAE"),
    ("0.8405", "GNN MAE"),
    ("0.8729", "ESOL MAE"),
    ("104", "ADMET 열 수"),
    ("1,200", "스크리닝 입력"),
    ("2,541", "적격 구조"),
    ("3,000", "API 수집"),
    ("912", "scaffold 수"),
    ("CHEMBL7312", "후보 1"),
    ("CHEMBL266979", "후보 2"),
    ("CC(C)(C)NCC(O)COC(=O)C1CCCC1", "CHEMBL7312 SMILES"),
    ("cyclopentane", "CHEMBL7312 고리"),
    ("cyclopentanone", "CHEMBL266979 고리"),
    ("prior 74", "prior 생성"),
    ("58개", "TL 생성"),
    ("Mol2Mol", "Mol2Mol"),
    ("20개", "Mol2Mol 유사체"),
    ("152", "전체 생성 합계"),
    ("105", "Mol2Mol poses"),
    ("M2M_CHEMBL7312_0011", "준비 실패"),
    ("+6.64231", "양수 rank-1"),
    ("준비 실패", "실패 기록"),
    ("교집합은 0", "교집합"),
    ("탐색적", "flag 유형"),
    ("약물 유사성", "QED 설명"),
    ("domain shift", "ESOL 한계"),
    ("외삽", "외삽 위험"),
]
print("\n[수치·핵심어 검증]")
all_ok = True
for kw, desc in checks:
    ok = kw in full
    if not ok: all_ok = False
    print(f"  [{'OK' if ok else 'MISSING'}] {desc}: '{kw}'")

print(f"\n{'모든 핵심 수치·핵심어 확인' if all_ok else '일부 누락!'}")
pdf.close()

if not all_ok:
    raise SystemExit(1)
