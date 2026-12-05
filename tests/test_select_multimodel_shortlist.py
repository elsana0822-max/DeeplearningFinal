"""Synthetic boundary tests; these are NOT research data."""
import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from select_multimodel_shortlist import evidence_flags,RULES

class ShortlistFlagsTests(unittest.TestCase):
    def setUp(self):
        self.row={
           "gnina_rank1_affinity_kcal_mol":-7.2,
           "gnina_rank1_cnn_pose_score":0.8,
           "ESOL_MLP_predicted_logS":-4.1,
           "ADMET_AI__AMES":0.15, "ADMET_AI__hERG":0.2,
           "ADMET_AI__DILI":0.3, "ADMET_AI__ClinTox":0.2,
           "ADMET_AI__BRENK_alert":1, "ADMET_AI__PAINS_alert":0,
           "ADMET_AI__QED":0.5, "ro5_violations":0,
        }
    def test_balanced_example(self):
        self.assertTrue(all(evidence_flags(self.row,RULES).values()))
    def test_pose_only_warning(self):
        self.row["gnina_rank1_cnn_pose_score"]=0.4
        self.assertFalse(evidence_flags(self.row,RULES)["pose"])
        self.assertTrue(evidence_flags(self.row,RULES)["affinity"])
    def test_high_hERG_warning(self):
        self.row["ADMET_AI__hERG"]=0.81
        self.assertFalse(evidence_flags(self.row,RULES)["admet_risk"])
    def test_stricter_solubility_warning(self):
        self.row["ESOL_MLP_predicted_logS"]=-6.
        self.assertFalse(evidence_flags(self.row,RULES)["solubility"])
    def test_structural_alert_warning(self):
        self.row["ADMET_AI__BRENK_alert"]=3
        self.assertFalse(evidence_flags(self.row,RULES)["structural_alerts"])

if __name__=="__main__": unittest.main()
