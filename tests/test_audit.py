"""Tests use SYNTHETIC fixtures only; not actual ChEMBL experiment data."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from audit_chembl import variant_bucket,audit_activity

class TestVariantAudit(unittest.TestCase):
    def test_v600e_explicit(self):
        self.assertEqual(variant_bucket({"assay_variant_mutation":"V600E"},{}),"V600E_CONFIRMED")
    def test_description_only_not_confirmed(self):
        self.assertEqual(variant_bucket({"assay_description":"BRAF V600E inhibition"},{}),"V600E_DESCRIPTION_ONLY")
    def test_wildtype_not_mutant(self):
        self.assertEqual(variant_bucket({"assay_variant_mutation":"WT",
                                        "assay_description":"BRAF V600E"},{}),"WT_EXPLICIT")
    def test_missing_variant_unknown(self):
        self.assertEqual(variant_bucket({},{}),"VARIANT_UNRESOLVED")
    def test_preliminary_and_pic50(self):
        row=audit_activity({"activity_id":1,"assay_chembl_id":"TEST",
            "molecule_chembl_id":"TESTM","assay_variant_mutation":"V600E",
            "assay_type":"B","confidence_score":9,"standard_relation":"=",
            "standard_units":"nM","standard_value":"10","canonical_smiles":"CCO"},{})
        self.assertEqual(row["status"],"PASS_PRELIMINARY")
        self.assertAlmostEqual(row["pIC50"],8)
    def test_censored_excluded(self):
        row=audit_activity({"assay_variant_mutation":"V600E","assay_type":"B",
            "confidence_score":9,"standard_relation":">","standard_units":"nM",
            "standard_value":"10","canonical_smiles":"CCO"},{})
        self.assertEqual(row["status"],"EXCLUDE_OR_REVIEW")
    def test_variant_metadata_priority(self):
        self.assertEqual(variant_bucket({"assay_variant_mutation":"V600K",
            "assay_description":"BRAF V600E mentioned elsewhere"},{}),"OTHER_VARIANT")

if __name__=="__main__":
    unittest.main()
