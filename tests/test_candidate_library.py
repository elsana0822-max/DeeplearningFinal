"""Synthetic fixtures only; never report these tests as actual chemical screening."""
from pathlib import Path
import sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from build_candidate_library import canonicalize,props,screen_records
class CandidateLibraryTests(unittest.TestCase):
    def test_canonical(self):
        self.assertEqual(canonicalize('c1ccccc1')[1],'c1ccccc1')
        self.assertIsNone(canonicalize('[Na+].CC(=O)[O-]'))
        self.assertIsNone(canonicalize('INVALID'))
    def test_ro5(self):
        self.assertEqual(props(canonicalize('CCO')[0])['ro5_violations'],0)
    def test_exclusion_and_scaffolds(self):
        data=[{'molecule_chembl_id':'CHEMBLTEST1','molecule_type':'Small molecule','molecule_structures':{'canonical_smiles':'Cc1ccccc1'}},
        {'molecule_chembl_id':'CHEMBLTEST2','molecule_type':'Small molecule','molecule_structures':{'canonical_smiles':'CCc1ccccc1'}},
        {'molecule_chembl_id':'CHEMBLTEST3','molecule_type':'Small molecule','molecule_structures':{'canonical_smiles':'Clc1ccccc1'}},
        {'molecule_chembl_id':'CHEMBLTEST4','molecule_type':'Small molecule','molecule_structures':{'canonical_smiles':'c1ccncc1'}}]
        selected,counts=screen_records(data,{'CHEMBLTEST3'},{'c1ccncc1'},max_representatives=1,max_candidates=100)
        self.assertEqual(len(selected),1)
        self.assertEqual(selected[0]['molecule_chembl_id'],'CHEMBLTEST1')
        self.assertEqual(counts['known_braf_tested_exclusion'],2)
    def test_no_labels(self):
        selected,_=screen_records([{'molecule_chembl_id':'X','molecule_structures':{'canonical_smiles':'c1ccccc1'}}],set(),set())
        self.assertNotIn('predicted_pIC50',selected[0])
if __name__=='__main__':unittest.main()