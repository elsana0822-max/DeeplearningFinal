"""Synthetic QC unit tests. NOT ChEMBL measurement results."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from chemical_qc import featurize_one

class ChemistryQCTests(unittest.TestCase):
    def test_ring(self):
        item, err = featurize_one("CC(=O)Oc1ccccc1C(=O)O")
        self.assertIsNone(err)
        self.assertEqual(item["ro5_violations"], 0)
        self.assertTrue(item["scaffold"])
    def test_acyclic(self):
        item, err = featurize_one("CCO")
        self.assertIsNone(err)
        self.assertEqual(item["acyclic"], 1)
    def test_multiple_fragments(self):
        _, err = featurize_one("CCO.[Na+]")
        self.assertEqual(err, "multiple_fragments")
    def test_invalid_smiles(self):
        _, err = featurize_one("C1CC")
        self.assertEqual(err, "invalid_smiles")

if __name__ == "__main__":
    unittest.main()
