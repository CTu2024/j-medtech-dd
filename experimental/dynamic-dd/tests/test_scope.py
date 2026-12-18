import pathlib,sys,unittest,copy
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from runner import *
class ScopeTests(unittest.TestCase):
 def setUp(self):
  self.packet='P1 authorized source. P2 other study.'
  self.s={'case_id':'synthetic','cutoff':'2021-08-01','decision':'screen','source_permission':'public-only','scope_confirmed':True,'assets':[{'product_version':'V1','indication':'X','territory':'JP','claimed_stage':'unknown','modality':'unknown'}]}
 def test_scope_confirmed(self):self.assertEqual(validate_scope(self.s,self.packet),self.s)
 def test_scope_false(self):
  self.s['scope_confirmed']=False
  with self.assertRaises(ValueError):validate_scope(self.s,self.packet)
 def test_scope_bad_date(self):
  self.s['cutoff']='2021-02-30'
  with self.assertRaises(ValueError):validate_scope(self.s,self.packet)
 def test_scope_windows(self):
  self.s['source_windows']={'P1':[0,21]}
  validate_scope(self.s,self.packet)
  sub,kind=specialist_packet(self.packet,{'locators':['P1']},self.s)
  self.assertNotIn('P2',sub);self.assertEqual(kind,'indexed-scoped-excerpts')
 def test_window_label(self):
  self.s['source_windows']={'P2':[0,21]}
  with self.assertRaises(ValueError):validate_scope(self.s,self.packet)
 def test_mixed_windows_fallback(self):
  self.s['source_windows']={'P1':[0,21]}
  p,k=specialist_packet(self.packet,{'locators':['P1','P2']},self.s);self.assertEqual(p,self.packet);self.assertEqual(k,'full-authorized-packet')
