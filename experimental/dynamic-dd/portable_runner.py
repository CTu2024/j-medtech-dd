"""Experimental provider-neutral DD runner. No network unless --smoke or --execute."""
import argparse, datetime, hashlib, json, os, pathlib, re, sys, time
from decimal import Decimal
from urllib.parse import urlsplit, quote
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler
from urllib.error import HTTPError
from runner import ROOT, CORE, Controller, Budget, Stop, load_config, validate_scope, read_usage

PROTOCOLS={'openai-compatible','anthropic','gemini'}
ROUTES=('standard','escalation')
MAX_RESPONSE=16*1024*1024

def require(condition,message):
    if not condition: raise ValueError(message)

def integer(value,name,minimum=0):
    require(type(value) is int and value>=minimum,'invalid '+name)
    return value

def config_hash(config):
    return hashlib.sha256(json.dumps(config,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def validate_rates(r):
    require(set(r)=={'input','cache_read','cache_write','output','as_of','source'},'invalid USD rate card')
    for k in ('input','cache_read','cache_write','output'):
        v=Decimal(str(r[k])); require(v.is_finite() and v>=0,'invalid USD rate')
    datetime.date.fromisoformat(r['as_of'])
    require(isinstance(r['source'],str) and r['source'].strip(),'rate source required')
    return r

def estimate_usd(p,data,usage,cache_reported):
    r=p.get('usd_rate_card')
    if not r: return None
    a,b,c,d=(Decimal(str(r[k])) for k in ('input','cache_read','cache_write','output'))
    if not cache_reported and (a!=b or (p['protocol']=='anthropic' and a!=c)): return None
    cached=usage['cached_input_tokens']; write=data['usage'].get('cache_creation_input_tokens',0) if p['protocol']=='anthropic' else 0
    require(type(write) is int and 0<=write<=usage['input_tokens']-cached,'invalid cache write tokens')
    return str(((usage['input_tokens']-cached-write)*a+cached*b+write*c+usage['output_tokens']*d)/Decimal(1000000))

def validate_config(c):
    require(set(c)=={'profiles','roles','specialists','limits','public_evidence_only','evaluation_only'},'unexpected configuration fields')
    require(c['public_evidence_only'] is True and c['evaluation_only'] is True,'pilot is public-evidence and evaluation-only')
    profiles=c['profiles']; require(isinstance(profiles,dict) and profiles,'profiles required')
    for name,p in profiles.items():
        require(re.fullmatch(r'[a-zA-Z0-9_-]{1,40}',name) is not None,'invalid profile ID')
        required={'protocol','base_url','model','reported_model','key_env','max_output_tokens','reserve_tokens','max_input_bytes','qualification','remote_approved','output_limit_field'}
        require(required<=set(p)<=required|{'usd_rate_card'},'invalid profile fields')
        if p.get('usd_rate_card') is not None: validate_rates(p['usd_rate_card'])
        require(p['protocol'] in PROTOCOLS,'unsupported protocol')
        require(all(isinstance(p[k],str) and p[k].strip() and not p[k].startswith('REPLACE') for k in ('base_url','model','reported_model')),'fill model and endpoint')
        u=urlsplit(p['base_url'])
        require(u.hostname and not(u.username or u.password or u.query or u.fragment),'invalid endpoint URL')
        local=u.hostname in ('127.0.0.1','::1','localhost')
        require(u.scheme=='https' or (u.scheme=='http' and local),'HTTPS required except loopback')
        require(type(p['remote_approved']) is bool and (local or p['remote_approved']),'approve exact remote endpoint')
        # Native adapters only forward credentials to their actual provider host.
        if p['protocol']=='anthropic': require(u.hostname=='api.anthropic.com' and u.scheme=='https' and u.path.rstrip('/')=='/v1' and u.port in (None,443),'Anthropic endpoint must be official')
        if p['protocol']=='gemini': require(u.hostname=='generativelanguage.googleapis.com' and u.scheme=='https' and u.path.rstrip('/')=='/v1beta' and u.port in (None,443),'Gemini endpoint must be official')
        env=p['key_env']; require(isinstance(env,str) and ((local and not env) or bool(re.fullmatch(r'[A-Z][A-Z0-9_]*',env))),'key_env must name an environment variable; only loopback may omit it')
        for k in ('max_output_tokens','reserve_tokens','max_input_bytes'): integer(p[k],k,1)
        require(p['reserve_tokens']>=p['max_output_tokens'],'reserve must include at least output allowance')
        require(p['output_limit_field'] in ({'max_tokens','max_completion_tokens'} if p['protocol']=='openai-compatible' else {'native'}),'invalid output limit field')
        q=p['qualification']; require(set(q)=={'level','status','reference'} and integer(q['level'],'qualification level',1)<=4 and q['status'] in ('evaluation-only','qualified') and isinstance(q['reference'],str) and q['reference'].strip(),'qualification record required')
        if q['status']=='qualified': require(not q['reference'].startswith('REPLACE'),'qualification evidence required')
    require(set(c['roles'])==set(CORE) and set(c['specialists'])==set(ROUTES),'role mappings incomplete')
    for mapping,level in ((c['roles'],4),(c['specialists'],3)):
        for profile in mapping.values():
            require(profile in profiles,'unknown profile')
            q=profiles[profile]['qualification']
            require(q['status']=='evaluation-only' or q['level']>=level,'qualified profile lacks required task level')
            # Unqualified models can be tested only; all outputs remain human-reviewed.
            if q['status']=='evaluation-only': require(q['level']>=level,'qualification target too low')
    require(set(c['limits'])=={'max_calls','max_specialists','token_budget','timeout_seconds'},'invalid limits')
    for k in c['limits']: integer(c['limits'][k],k,0 if k=='max_specialists' else 1)
    require(c['limits']['max_calls']>=6 and c['limits']['max_specialists']<=c['limits']['max_calls']-6,'reserve up to six core calls')
    return c

def make_policy(c):
    """Use same controller arithmetic, uniformly charging one unit per reported token."""
    p,_=load_config(); profiles=c['profiles']; lim=c['limits']
    def cfg(profile): return {'model':profile,'effort':'provider-default; not verified'}
    p['roles']={k:cfg(v) for k,v in c['roles'].items()}
    # Historical controller uses these route keys; adapter explains that they are NOT model names.
    p['specialist_models']={'sol':cfg(c['specialists']['standard']),'astra':cfg(c['specialists']['escalation'])}
    p['credits_per_million']={k:[1000000]*3 for k in profiles}
    p['limits']={'max_calls':lim['max_calls'],'max_specialists':lim['max_specialists'],'soft_credit_limit':lim['token_budget'],'reserve_by_model':{k:v['reserve_tokens'] for k,v in profiles.items()},'timeout_seconds':lim['timeout_seconds'],'max_revisions':1}
    p['note']='Portable token units only; not credits/currency. Provider billing unknown.'
    p['rates_as_of']=None; p['speed']='provider-default; not verified'; p['optional_models']={}
    budget=Budget(p)
    future=[p['roles'][r]['model'] for r in ('red-team','evidence-verifier','lead-dd','evidence-verifier','lead-dd','evidence-verifier')]
    require(sum(budget.reserve(m) for m in future)<=budget.cap,'budget cannot reserve six core turns')
    return p

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def request_spec(p,prompt,key):
    base=p['base_url'].rstrip('/'); protocol=p['protocol']; limit=p['max_output_tokens']; model=p['model']
    headers={'Content-Type':'application/json','Accept':'application/json'}
    if protocol=='openai-compatible':
        if key: headers['Authorization']='Bearer '+key
        return base+'/chat/completions',headers,{'model':model,'messages':[{'role':'user','content':prompt}],p['output_limit_field']:limit,'stream':False}
    if protocol=='anthropic':
        headers.update({'x-api-key':key,'anthropic-version':'2023-06-01'})
        return base+'/messages',headers,{'model':model,'max_tokens':limit,'messages':[{'role':'user','content':prompt}]}
    headers['x-goog-api-key']=key
    return base+'/models/'+quote(model,safe='')+':generateContent',headers,{'contents':[{'role':'user','parts':[{'text':prompt}]}],'generationConfig':{'maxOutputTokens':limit}}

def http_json(url,headers,body,timeout):
    opener=build_opener(ProxyHandler({}),NoRedirect())
    try:
        with opener.open(Request(url,json.dumps(body).encode(),headers,method='POST'),timeout=timeout) as response:
            raw=response.read(MAX_RESPONSE+1)
    except HTTPError as e:
        raise Stop('provider HTTP status '+str(e.code)+'; no retry') from None
    except Exception as e:
        raise Stop('provider connection failure: '+type(e).__name__+'; no retry') from None
    if len(raw)>MAX_RESPONSE: raise Stop('provider response exceeds limit')
    return json.loads(raw)

def normalize(p,data):
    """Strict token totals; cache breakdown is recorded as unknown if omitted."""
    def n(d,k,default=None):
        value=d.get(k,default)
        return integer(value,k)
    protocol=p['protocol']; cache_reported=False; reasoning=None
    if protocol=='openai-compatible':
        require(data.get('model')==p['reported_model'],'response model mismatch')
        choices=data['choices']; require(len(choices)==1 and choices[0]['finish_reason']=='stop','incomplete or nontext response')
        msg=choices[0]['message']; require(not msg.get('tool_calls') and not msg.get('refusal'),'tool call or refusal')
        body=msg['content']; u=data['usage']; inp=n(u,'prompt_tokens'); out=n(u,'completion_tokens')
        details=u.get('prompt_tokens_details') or {}; cache_reported='cached_tokens' in details; cached=n(details,'cached_tokens',0)
        rd=u.get('completion_tokens_details') or {}
        if 'reasoning_tokens' in rd: reasoning=n(rd,'reasoning_tokens')
        require(n(u,'total_tokens')==inp+out,'inconsistent usage total')
    elif protocol=='anthropic':
        require(data.get('model')==p['reported_model'],'response model mismatch')
        require(data.get('stop_reason')=='end_turn','incomplete or nontext response')
        parts=data['content']; require(parts and all(x.get('type') in ('text','thinking','redacted_thinking') for x in parts),'unexpected response block')
        body='\n'.join(x['text'] for x in parts if x['type']=='text')
        u=data['usage']; cache_reported='cache_read_input_tokens' in u and 'cache_creation_input_tokens' in u
        cached=n(u,'cache_read_input_tokens',0); inp=n(u,'input_tokens')+cached+n(u,'cache_creation_input_tokens',0); out=n(u,'output_tokens')
    else:
        require(data.get('modelVersion')==p['reported_model'],'response model mismatch')
        parts=data['candidates']; require(len(parts)==1 and parts[0]['finishReason']=='STOP','incomplete or nontext response')
        blocks=parts[0]['content']['parts']; require(blocks and all('text' in x for x in blocks),'unexpected response block')
        body='\n'.join(x['text'] for x in blocks if not x.get('thought'))
        u=data['usageMetadata']; inp=n(u,'promptTokenCount'); cache_reported='cachedContentTokenCount' in u; cached=n(u,'cachedContentTokenCount',0)
        reasoning=n(u,'thoughtsTokenCount',0); out=n(u,'candidatesTokenCount')+reasoning
        require(n(u,'toolUsePromptTokenCount',0)==0 and n(u,'totalTokenCount')==inp+out,'unexpected or inconsistent usage total')
    require(isinstance(body,str) and body.strip(),'no text answer')
    usage={'input_tokens':inp,'cached_input_tokens':cached,'output_tokens':out}
    if reasoning is not None: usage['reasoning_output_tokens']=reasoning
    usage=read_usage([{'type':'turn.completed','usage':usage}])
    return body,usage,cache_reported

class Adapter:
    def __init__(self,config,out,transport=http_json):
        self.c=config;self.out=out;self.transport=transport;self.records=[]
    def invoke(self,role,phase,prompt,cfg,n):
        name=cfg['model']; p=self.c['profiles'][name]; key=os.environ.get(p['key_env'],'') if p['key_env'] else ''
        require(not p['key_env'] or key,'configured environment credential missing')
        if phase!='smoke':
            prompt=('Portable routing: preferred_model values sol and astra are legacy route tokens ONLY; sol means standard configured specialist, astra means escalation configured specialist. Do not assume a GPT model. Justify escalation by material complexity or independent judgment.\n\n'+prompt)
        if len(prompt.encode())>p['max_input_bytes']: raise Stop('input exceeds approved byte ceiling')
        url,headers,body=request_spec(p,prompt,key)
        record={'turn':n,'role':role,'phase':phase,'profile':name,'protocol':p['protocol'],'requested_model':p['model'],'reported_model':None,'usage':None,'cache_breakdown_reported':None,'actual_cost':None}
        self.records.append(record); start=time.monotonic()
        d=self.out/f'provider-{n:02}';d.mkdir();(d/'prompt.txt').write_text(prompt)
        try:
            data=self.transport(url,headers,body,self.c['limits']['timeout_seconds'])
            (d/'response.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
            text,usage,cache=normalize(p,data)
            record.update(reported_model=data.get('modelVersion') if p['protocol']=='gemini' else data.get('model'),usage=dict(usage, cached_input_tokens=usage['cached_input_tokens'] if cache else None),cache_breakdown_reported=cache,estimated_usd=estimate_usd(p,data,usage,cache),usd_rate_card=p.get('usd_rate_card'))
            return text,usage
        finally:
            record['seconds']=round(time.monotonic()-start,3)
            (self.out/'provider-usage.json').write_text(json.dumps(self.records,indent=2))

def verify_smoke(receipt,c):
    require(receipt.get('config_sha256')==config_hash(c),'smoke configuration mismatch')
    require(receipt.get('status')=='PASS' and set(receipt.get('profiles',[]))==set(c['roles'].values())|set(c['specialists'].values()),'all selected profiles must pass smoke')
    require(receipt.get('actual_charge')=='unknown','invalid smoke record')

def portable_run(c,packet,assignment,scope,out,transport=http_json):
    policy=make_policy(c); _,domain=load_config(); adapter=Adapter(c,out,transport)
    controller=Controller(policy,domain,packet,assignment,out,adapter.invoke,ROOT,scope=scope)
    status=controller.run()
    summary_path=out/'summary.json'
    s=json.loads(summary_path.read_text())
    s['known_reported_tokens']=int(Decimal(s.pop('known_credit_equivalent')))
    for call in s['calls']:
        call['profile']=call.pop('requested_model')
        call['reported_token_units']=call.pop('credit_equivalent',None)
        # Do not suggest a measured provider cache breakdown when missing.
        usage=call.get('usage')
        if usage:
            rec=next((r for r in adapter.records if r['turn']==call['turn']),None)
            if rec and not rec['cache_breakdown_reported']: usage['cached_input_tokens']=None
    est=[r.get('estimated_usd') for r in adapter.records]
    s.update(known_estimated_usd=str(sum((Decimal(x) for x in est if x is not None),Decimal(0))) if any(x is not None for x in est) else None,usd_estimate_complete=bool(est) and len(est)==len(s['calls']) and all(x is not None for x in est),actual_cost=None,cost_note='Optional user-supplied rates, USD estimates only; token budget is not billing',qualification='evaluation only; no production clearance')
    summary_path.write_text(json.dumps(s,indent=2))
    return status

def smoke(c,out,transport=http_json):
    adapter=Adapter(c,out,transport); used=sorted(set(c['roles'].values())|set(c['specialists'].values())); passed=[]
    receipt={'config_sha256':config_hash(c),'status':'HOLD','profiles':passed,'actual_charge':'unknown','date':datetime.datetime.now(datetime.timezone.utc).isoformat()}
    try:
        for i,k in enumerate(used,1):
            text,usage=adapter.invoke('synthetic','smoke','Return only JSON {"probe":"ok"}. No tools or additional text.',{'model':k},i)
            require(json.loads(text)=={'probe':'ok'},'smoke output not expected JSON')
            require(usage['input_tokens']+usage['output_tokens']<=c['profiles'][k]['reserve_tokens'],'smoke exceeds configured profile reserve')
            passed.append(k)
        receipt['status']='PASS'
    except Exception as e:
        receipt['error']=str(e) if isinstance(e,(Stop,ValueError)) else type(e).__name__
    (out/'smoke-receipt.json').write_text(json.dumps(receipt,indent=2))
    return receipt['status']

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--config',type=pathlib.Path,required=True);ap.add_argument('--out',type=pathlib.Path,required=True)
    mode=ap.add_mutually_exclusive_group();mode.add_argument('--smoke',action='store_true');mode.add_argument('--execute',action='store_true')
    ap.add_argument('--approve',action='store_true',help='explicit approval for selected live operation');ap.add_argument('--packet',type=pathlib.Path);ap.add_argument('--assignment',type=pathlib.Path);ap.add_argument('--scope',type=pathlib.Path);ap.add_argument('--smoke-receipt',type=pathlib.Path)
    args=ap.parse_args(); c=validate_config(json.loads(args.config.read_text()));make_policy(c)
    require(not(args.smoke or args.execute) or args.approve,'live operation requires separate human approval')
    if args.execute:
        require(all([args.packet,args.assignment,args.scope,args.smoke_receipt]),'case inputs and smoke receipt required')
        packet=args.packet.read_text(); assignment=args.assignment.read_text();scope=validate_scope(json.loads(args.scope.read_text()),packet)
        require(scope['source_permission']=='public-only','portable pilot only permits public evidence')
        verify_smoke(json.loads(args.smoke_receipt.read_text()),c)
    out=args.out.resolve(); require(not out.is_relative_to(ROOT.parent.parent),'outputs must be outside repository pilot directory');out.mkdir(parents=True,exist_ok=False)
    (out/'portable-manifest.json').write_text(json.dumps({'configuration':c,'config_sha256':config_hash(c),'mode':'execute' if args.execute else 'smoke' if args.smoke else 'dry-run'},indent=2))
    if args.smoke: status=smoke(c,out)
    elif args.execute:
        (out/'case-manifest.json').write_text(json.dumps({'scope':scope,'packet_sha256':hashlib.sha256(args.packet.read_bytes()).hexdigest(),'assignment_sha256':hashlib.sha256(args.assignment.read_bytes()).hexdigest()},indent=2))
        status=portable_run(c,packet,assignment,scope,out)
    else: status='DRY RUN: no model calls'
    print(status)
    return 1 if status.startswith('HOLD') else 0
if __name__=='__main__':
    try: sys.exit(main())
    except (ValueError,Stop,KeyError,OSError,TypeError) as e: print('HOLD:',e,file=sys.stderr);sys.exit(1)
