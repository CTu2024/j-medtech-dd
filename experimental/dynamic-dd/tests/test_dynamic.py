import json, tempfile, unittest, pathlib,sys,copy
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from runner import *
class Scenario(unittest.TestCase):
 def setUp(self):
    self.p,self.d=load_config(ROOT);self.skill=self.d['specialist_skills'][0];self.packet='P1 trial packet. P2 quality report.'
 def req(self,**kw):
    r=dict(issue_id='R1',skill=self.skill,criterion='material_risk',materiality='critical',question='Check version comparability under P1.',locators=['P1'],impact='Could reverse next commitment',justification='Independent check of disputed evidence',preferred_model='sol');r.update(kw);return r
 def sim(self,responses=None,change=None,usage=None):
    responses=responses or {};policy=copy.deepcopy(self.p)
    if change:policy['limits'].update(change)
    calls=[]
    with tempfile.TemporaryDirectory() as dr:
     def invoke(role,phase,prompt,cfg,n):
        calls.append((role,phase,prompt,cfg))
        v=responses.get(phase,{});v=v.copy()
        base={'body':'SYNTHETIC software fixture only','requests':[],'verdict':'PASS' if phase in ('audit','final-audit') else 'NOTE'};base.update(v)
        u={'input_tokens':10000,'cached_input_tokens':1000,'output_tokens':100,'reasoning_output_tokens':20} if usage is None else usage(phase)
        return json.dumps(base),u
     c=Controller(policy,self.d,self.packet,'synthetic data',pathlib.Path(dr),invoke,ROOT)
     status=c.run();summary=json.loads((pathlib.Path(dr)/'summary.json').read_text())
     return status,c,calls,summary
 def test_low_risk(self):
    s,c,calls,_=self.sim();self.assertEqual(s,'REVIEW_REQUIRED');self.assertEqual(c.specialists,0);self.assertEqual(len(calls),4);self.assertNotIn('Prior work products',calls[0][2]);self.assertNotIn('Prior work products',calls[1][2])
 def test_one_risk(self):
    s,c,calls,_=self.sim({'red-first':{'requests':[self.req()]}});self.assertEqual(s,'REVIEW_REQUIRED');self.assertEqual(c.specialists,1);self.assertEqual(len(calls),5);self.assertNotIn('Prior work products',next(p for r,ph,p,cfg in calls if r=='specialist'))
 def test_two_distinct_parallel(self):
    s,c,calls,_=self.sim({'red-first':{'requests':[self.req(criterion='parallel_investigation'),self.req(issue_id='R2',question='Investigate P2 lot history.',locators=['P2'],criterion='parallel_investigation')]}});self.assertEqual(s,'REVIEW_REQUIRED');self.assertEqual(c.specialists,2)
 def test_duplicate(self):
    s,c,_,_=self.sim({'red-first':{'requests':[self.req()]},'verifier-first':{'requests':[self.req(issue_id='R2')]}});self.assertEqual(c.specialists,1);self.assertEqual(c.decisions[1]['status'],'DUPLICATE')
 def test_nonmaterial_upgraded(self):
    s,c,_,_=self.sim({'red-first':{'requests':[self.req(materiality='nonmaterial')]},'lead-dd':{'requests':[]},'draft':{'requests':[self.req(materiality='critical')]}});self.assertEqual(c.specialists,1);self.assertEqual(s,'REVIEW_REQUIRED')
 def test_budget_deferral(self):
    s,c,_,_=self.sim({'red-first':{'requests':[self.req(preferred_model='astra')]}},change={'soft_credit_limit':18});self.assertTrue(s.startswith('HOLD'));self.assertEqual(c.specialists,0);self.assertTrue(c.blocking)
 def test_missing_source(self):
    s,c,_,_=self.sim({'red-first':{'requests':[self.req(locators=['MISSING: unpublished clinical report'])]}});self.assertTrue(s.startswith('HOLD'));self.assertEqual(c.specialists,0)
 def test_nonmaterial_no_cost(self):
    s,c,_,_=self.sim({'red-first':{'requests':[self.req(materiality='nonmaterial')]}});self.assertEqual(s,'REVIEW_REQUIRED');self.assertEqual(c.specialists,0)
 def test_revise(self):
    s,c,calls,_=self.sim({'audit':{'verdict':'REVISE'}});self.assertEqual(s,'REVIEW_REQUIRED');self.assertEqual(len(calls),6)
 def test_late_escalation(self):
    s,c,calls,_=self.sim({'audit':{'verdict':'REVISE','requests':[self.req()]}});self.assertEqual(s,'REVIEW_REQUIRED');self.assertEqual(c.specialists,1);self.assertEqual(len(calls),7)
 def test_final_block(self):
    s,c,_,_=self.sim({'audit':{'verdict':'REVISE'},'final-audit':{'verdict':'BLOCK'}});self.assertTrue(s.startswith('HOLD'))
 def test_missing_usage(self):
    s,c,calls,summary=self.sim(usage=lambda _:None);self.assertTrue(s.startswith('HOLD'));self.assertTrue(summary['usage_unknown']);self.assertEqual(len(calls),1)
 def test_invalid_source(self):
    s,c,_,_=self.sim({'red-first':{'requests':[self.req(locators=['fake-source'])]}});self.assertTrue(s.startswith('HOLD'));self.assertEqual(c.specialists,0)
 def test_invalid_skill(self):
    s,c,_,_=self.sim({'red-first':{'requests':[self.req(skill='unknown')]}});self.assertTrue(s.startswith('HOLD'))
 def test_cap(self):
    s,c,_,_=self.sim({'red-first':{'requests':[self.req(),self.req(issue_id='R2',question='Other question')] }},change={'max_specialists':1});self.assertEqual(c.specialists,1);self.assertTrue(s.startswith('HOLD'))
 def test_late_request_hold(self):
    s,c,_,_=self.sim({'audit':{'verdict':'REVISE'},'final-audit':{'requests':[self.req()]}});self.assertTrue(s.startswith('HOLD'))
 def test_post_call_overage(self):
    s,c,calls,_=self.sim(usage=lambda _:{'input_tokens':1000000,'cached_input_tokens':0,'output_tokens':0});self.assertTrue(s.startswith('HOLD'));self.assertEqual(len(calls),1)
 def test_rates(self):
    self.assertEqual(credits({'input_tokens':19247,'cached_input_tokens':11008,'output_tokens':5},[200,10,1000]),Decimal('1.76288'))
 def test_preserved_roles(self):
    m=json.loads((ROOT/'config/original-role-manifest.json').read_text())
    for name,v in m.items():
      p=ROOT/'.agents/skills'/v['skill']/'references'/name;self.assertEqual(digest(p.read_bytes()),v['sha256'])
if __name__=='__main__':unittest.main()
