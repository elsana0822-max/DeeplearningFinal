# Repository instructions — report generation

When asked to write or regenerate the Deep Learning final report:

1. Work from a fresh clone of the canonical repository (https://github.com/elsana0822-max/DeeplearningFinal) on main. If a clone was obtained during this session, explicitly read this file and that checkout's `skill/screening-report/SKILL.md` from disk. Do not use an installed/cached copy of the skill or a handoff ZIP as the current source. Always use the same checkout root for every command.
2. Follow the local Skill's official `python scripts/solar_report_pipeline.py prepare` → newly authored `report/work/solar_text.json` → `build` → `verify`. Read its referenced evidence. The prepare-generated `report/work/run_source.json` must exist and record the checked main commit. A missing receipt or a failed check means stop and fix the actual error, not switch tools.
3. The model writes the new scholarly body. The official pipeline alone inserts the actual tables, PNGs and references. Do not use legacy root builders/verifiers, archived files, previous JSON, or an alternative DOCX generator. Do not edit the pipeline, the evidence, or tests to force a pass.
4. Verify the exact DOCX being delivered (including a copy if saved elsewhere); compare its SHA-256 with `report/work/docx_audit.json` and the source receipt. Confirm the actual render: 11 pt, at most 20 pages including references. If rendering is unavailable or a requirement fails, state that the report is not fully verified. Never claim completion from a selftest, a previous audit, or a different file.

The current Skill is the sole detailed authoring guide; source experiments are already stored. Reporting does not require training models, re-collecting ChEMBL, or GPU docking. For unrelated experiment tasks, follow the relevant research documentation instead.
