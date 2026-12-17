"""Only SYNTHETIC fixtures. No ChEMBL chemical assay or activity data."""
import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from rdkit_screening_pilot import evaluate, run, sample_rows


class ScreeningPilotTests(unittest.TestCase):
    def test_invalid_smiles(self):
        result, selected = evaluate([{"molecule_id": "x", "smiles": "invalid@"}])
        self.assertEqual(result[0]["exclusion_reason"], "invalid_smiles")
        self.assertFalse(selected)

    def test_missing_smiles(self):
        result, selected = evaluate([{"molecule_id": "x", "smiles": ""}])
        self.assertEqual(result[0]["exclusion_reason"], "missing_smiles")
        self.assertFalse(selected)

    def test_salt_mixture_requires_standardization(self):
        audit, _ = evaluate([{"molecule_id": "x", "smiles": "CCO.[Na+]"}])
        self.assertEqual(audit[0]["exclusion_reason"], "multiple_fragments_needs_standardization")

    def test_scaffold_representatives(self):
        rows = [{"molecule_id": "a", "smiles": "Cc1ccccc1"},
                {"molecule_id": "b", "smiles": "CCc1ccccc1"},
                {"molecule_id": "c", "smiles": "Oc1ccccc1"}]
        audit, selected = evaluate(rows, per_scaffold=2)
        self.assertEqual(len(selected), 2)
        self.assertEqual({r["scaffold_smiles"] for r in selected}, {"c1ccccc1"})
        self.assertEqual(sum(r["exclusion_reason"] == "scaffold_representative_limit" for r in audit), 1)

    def test_duplicate_ids_and_canonical(self):
        rows = [{"molecule_id": "A", "smiles": "CCO"},
                {"molecule_id": "B", "smiles": "OCC"},
                {"molecule_id": "A", "smiles": "CCN"}]
        audit, selected = evaluate(rows)
        self.assertEqual(len(selected), 1)
        self.assertEqual({r["exclusion_reason"] for r in audit[1:]},
                         {"duplicate_canonical_smiles", "duplicate_input_id"})

    def test_hash_sample_deterministic(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.csv"
            with path.open("w", newline="") as fp:
                w = csv.DictWriter(fp, fieldnames=["id", "smiles"])
                w.writeheader()
                w.writerows({"id": str(i), "smiles": "CCO"} for i in range(25))
            first, n, _ = sample_rows(path, "id", "smiles", 8, "seed")
            second, _, _ = sample_rows(path, "id", "smiles", 8, "seed")
            self.assertEqual(first, second)
            self.assertEqual(n, 25)
            self.assertEqual(len(first), 8)

    def test_missing_input_is_hard_error(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaises(FileNotFoundError):
                run(root / "absent.csv", root / "out", "id", "smi", 2, "seed", 3)
            self.assertFalse((root / "out").exists())

    def test_real_pipeline_logic_on_synthetic_csv(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            path = root / "input.csv"
            with path.open("w", newline="") as fp:
                w = csv.DictWriter(fp, fieldnames=["id", "smi"])
                w.writeheader()
                w.writerows([{"id": "M1", "smi": "Cc1ccccc1"},
                             {"id": "M2", "smi": "CCO"},
                             {"id": "M3", "smi": "invalid@"}])
            result = run(path, root / "out", "id", "smi", 0, "fixed", 3)
            self.assertEqual(result["source_rows"], 3)
            self.assertEqual(result["selected_rows"], 2)
            self.assertTrue((root / "out" / "structure_audit.csv").is_file())
            self.assertEqual(json.loads((root / "out" / "screening_summary.json").read_text())["status"],
                             "COMPLETE_STRUCTURAL_PREFILTER_ONLY")


if __name__ == "__main__":
    unittest.main()
