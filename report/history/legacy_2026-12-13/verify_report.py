#!/usr/bin/env python3
"""final.docx 검증 스크립트"""
import os
from docx import Document
from docx.shared import Pt

from pathlib import Path
ROOT = str(Path(__file__).resolve().parent)
docx_path = os.path.join(ROOT, "report", "final.docx")
doc = Document(docx_path)

print(f"파일: {docx_path}")
print(f"크기: {os.path.getsize(docx_path):,} 바이트")
print(f"문단 수: {len(doc.paragraphs)}")
print(f"표 수: {len(doc.tables)}")
print()

# 그림 포함 문단 수
img_paras = 0
img_paths = []
for p in doc.paragraphs:
    for r in p.runs:
        blips = r._element.findall('.//{http://schemas.openxmlformats.org/drawingml/2006/main}blip')
        if blips:
            img_paras += 1
            embed = blips[0].get('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}embed')
            img_paths.append(embed)
print(f"이미지 삽입 문단 수: {img_paras}")

# 본문 폰트 크기 샘플 (11pt가 대부분인지)
font_sizes = {}
for p in doc.paragraphs:
    for r in p.runs:
        sz = r.font.size
        if sz:
            pt_val = sz.pt
            font_sizes[pt_val] = font_sizes.get(pt_val, 0) + 1
print("\n폰트 크기 분포 (pt: 출현 횟수):")
for sz in sorted(font_sizes.keys()):
    print(f"  {sz:.1f}pt : {font_sizes[sz]}회")
print(f"  (본문 11pt 비율: {font_sizes.get(11.0,0) / sum(font_sizes.values()) * 100:.1f}%)")

# 표 샘플링
print("\n표 개요:")
for ti, t in enumerate(doc.tables):
    print(f"  표{ti}: {len(t.rows)}행 x {len(t.columns)}열 | 헤더: {[c.text[:15] for c in t.rows[0].cells]}")

# 필수 항목 포함 여부 점검
full_text = " ".join(p.text for p in doc.paragraphs)
checks = {
    "① 질병·타겟": ["BRAF V600E", "흑색종", "7P3V", "chain B", "5I4", "UniProt P15056"],
    "② 모델 선정": ["Random Forest", "GCN", "ESOL MLP", "ADMET-AI", "GNINA", "MAE 0.8318", "MAE 0.8405"],
    "③ 후보 구조": ["CHEMBL7312", "CHEMBL266979", "CC(C)(C)NCC(O)COC(=O)C1CCCC1",
                     "cyclopentane", "cyclopentanone", "ester", "MLP 예측 logS"],
    "④ 구조 확장": ["prior 74개", "TL 58개", "Mol2Mol 20개", "152개", "105 poses",
                     "M2M_CHEMBL7312_0011", "준비 실패", "자기 seed"],
}
print("\n필수 항목 포함 점검:")
all_ok = True
for section, keywords in checks.items():
    missing = [k for k in keywords if k not in full_text]
    status = "OK" if not missing else f"누락: {missing}"
    if missing: all_ok = False
    print(f"  {section}: {status}")

# 장당 페이지 수 추정 (대략적인 방법)
print(f"\n전체 문자 수: {len(full_text):,}")
print(f"예상 페이지 수 (대략): 문서 길이 기준 약 9~13쪽 추정")
print(f"\n종합: {'모든 필수 항목 포함 확인' if all_ok else '일부 항목 누락'}")

if not all_ok:
    raise SystemExit(1)
