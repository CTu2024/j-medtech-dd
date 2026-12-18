import copy,json,pathlib,sys,tempfile,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from portable_runner import *
def conf(protocol='openai-compatible'):
    c=json.loads((ROOT/'config/portable.example.json').read_text()); p=c['profiles']['my_model']; p.update(model='demo',reported_model='demo')
    if protocol=='anthropic':p.update(protocol=protocol,base_url='https://api.anthropic.com/v1',key_env='TEST_KEY',remote_approved=True,output_limit_field='native')
    if protocol=='gemini':p.update(protocol=protocol,base_url='https://generativelanguage.googleapis.com/v1beta',key_env='TEST_KEY',remote_approved=True,output_limit_field='native')
    return c
def payload(protocol='openai-compatible',body='{"probe":"ok"}'):
    if protocol=='anthropic':return {'model':'demo','stop_reason':'end_turn','content':[{'type':'text','text':body}],'usage':{'input_tokens':90,'cache_read_input_tokens':10,'cache_creation_input_tokens':20,'output_tokens':12}}
    if protocol=='gemini':return {'modelVersion':'demo','candidates':[{'finishReason':'STOP','content':{'parts':[{'text':body}]}}],'usageMetadata':{'promptTokenCount':100,'cachedContentTokenCount':10,'candidatesTokenCount':12,'thoughtsTokenCount':8,'totalTokenCount':120}}
    return {'model':'demo','choices':[{'finish_reason':'stop','message':{'content':body}}],'usage':{'prompt_tokens':100,'completion_tokens':12,'total_tokens':112,'prompt_tokens_details':{'cached_tokens':10}}}
class Portable(unittest.TestCase):
    def test_protocols_normalize(self):
        for proto,expected in [('openai-compatible',(100,10,12)),('anthropic',(120,10,12)),('gemini',(100,10,20))]:
            p=validate_config(conf(proto))['profiles']['my_model']; _,u,cache=normalize(p,payload(proto));self.assertEqual(tuple(u[k] for k in ('input_tokens','cached_input_tokens','output_tokens')),expected);self.assertTrue(cache)
    def test_requests(self):
        for proto,suffix in [('openai-compatible','chat/completions'),('anthropic','messages'),('gemini','models/demo:generateContent')]:
            p=conf(proto)['profiles']['my_model'];url,h,b=request_spec(p,'test','temporary');self.assertTrue(url.endswith(suffix));self.assertNotIn('temporary',url);self.assertNotIn('tools',b)
    def test_remote_http_block(self):
        c=conf(); c['profiles']['my_model']['base_url']='http://example.org/v1'
        with self.assertRaises(ValueError):validate_config(c)
    def test_unapproved_remote_block(self):
        c=conf(); c['profiles']['my_model']['base_url']='https://example.org/v1'
        with self.assertRaises(ValueError):validate_config(c)
    def test_native_endpoint_block(self):
        c=conf('anthropic'); c['profiles']['my_model']['base_url']='https://example.org/v1'
        with self.assertRaises(ValueError):validate_config(c)
    def test_wrong_model_block(self):
        d=payload();d['model']='other'
        with self.assertRaises(ValueError):normalize(conf()['profiles']['my_model'],d)
    def test_missing_usage(self):
        d=payload(); del d['usage']
        with self.assertRaises(KeyError):normalize(conf()['profiles']['my_model'],d)
    def test_inconsistent_usage(self):
        d=payload('gemini');d['usageMetadata']['totalTokenCount']=121
        with self.assertRaises(ValueError):normalize(conf('gemini')['profiles']['my_model'],d)
    def test_truncation(self):
        d=payload();d['choices'][0]['finish_reason']='length'
        with self.assertRaises(ValueError):normalize(conf()['profiles']['my_model'],d)
    def test_cache_unknown(self):
        d=payload();del d['usage']['prompt_tokens_details'];_,_,reported=normalize(conf()['profiles']['my_model'],d);self.assertFalse(reported)
    def test_unqualified_level(self):
        c=conf();c['profiles']['my_model']['qualification']['level']=2
        with self.assertRaises(ValueError):validate_config(c)
    def test_budget_reserve(self):
        c=conf();c['limits']['token_budget']=179999
        with self.assertRaises(ValueError):make_policy(validate_config(c))
    def test_smoke_receipt(self):
        c=validate_config(conf())
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t);self.assertEqual(smoke(c,p,lambda *a:payload()),'PASS');r=json.loads((p/'smoke-receipt.json').read_text());verify_smoke(r,c);c['limits']['token_budget']+=1
            with self.assertRaises(ValueError):verify_smoke(r,c)
    def test_smoke_stop(self):
        c=validate_config(conf())
        with tempfile.TemporaryDirectory() as t:
            p=pathlib.Path(t);self.assertEqual(smoke(c,p,lambda *a:{}),'HOLD')
    def test_full_controller_fixture(self):
        c=validate_config(conf());calls=[]
        def invoke(url,headers,body,timeout):
            calls.append(body); phase=len(calls); return payload(body=json.dumps({'body':'Synthetic only','requests':[],'verdict':'PASS' if phase==4 else 'NOTE'}))
        scope={'case_id':'SYNTHETIC','cutoff':'2026-12-18','decision':'test','source_permission':'public-only','scope_confirmed':True,'assets':[dict(product_version='V1',indication='test',territory='Japan',claimed_stage='unknown',modality='unknown')]}
        with tempfile.TemporaryDirectory() as t:
            out=pathlib.Path(t);self.assertEqual(portable_run(c,'S01 synthetic','fixture',scope,out,invoke),'REVIEW_REQUIRED');s=json.loads((out/'summary.json').read_text());self.assertEqual(s['known_reported_tokens'],448);self.assertNotIn('known_credit_equivalent',s);self.assertEqual(len(calls),4);self.assertNotIn('Prior work products',calls[0]['messages'][0]['content']);self.assertNotIn('Prior work products',calls[1]['messages'][0]['content'])
    def test_usd_cache_billing(self):
        p=conf('anthropic')['profiles']['my_model']; p['usd_rate_card']=dict(input=10,cache_read=1,cache_write=20,output=50,as_of='2026-12-18',source='synthetic test only')
        data=payload('anthropic'); _,u,cache=normalize(p,data)
        self.assertEqual(estimate_usd(p,data,u,cache),'0.00191')
        self.assertIsNone(estimate_usd(p,data,u,False))
    def test_usd_missing_rates(self):
        p=conf()['profiles']['my_model']; data=payload();_,u,cache=normalize(p,data);self.assertIsNone(estimate_usd(p,data,u,cache))
    def test_failure_stops_no_retry(self):
        c=validate_config(conf());calls=[]
        def invoke(*args): calls.append(1);return {}
        with tempfile.TemporaryDirectory() as t:
            out=pathlib.Path(t);self.assertTrue(portable_run(c,'S01 synthetic','fixture',None,out,invoke).startswith('HOLD'));self.assertEqual(len(calls),1);s=json.loads((out/'summary.json').read_text());self.assertTrue(s['usage_unknown'])
if __name__=='__main__':unittest.main()
