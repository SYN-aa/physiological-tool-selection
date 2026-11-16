"""Retrospective MEP revision analyses. Original P6/P9/P10 artifacts are read-only.

No model training, test-set threshold selection, hardware-energy measurement,
or confirmatory validation is performed by this analysis.
"""
from pathlib import Path
import os, sys, json, hashlib, ast, math, csv, datetime, warnings
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'): os.environ[k]='4'
import numpy as np
import pandas as pd
from local_paths import ROOT, SOURCE, DATA, OUT, FROZEN_CACHE, PROTOCOL_PATH, AF_BASELINE
CODE=SOURCE/'02_Code/physiological_tool_selection'
sys.path.insert(0,str(CODE))
OUT.mkdir(parents=True, exist_ok=True)
SEED=20260921

def js(path,data):
    Path(path).write_text(json.dumps(data,indent=2,ensure_ascii=False,default=lambda x:x.item() if isinstance(x,np.generic) else str(x),allow_nan=True),encoding='utf-8')

def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()

def window_key(row): return f"{row['subject']}|{row['record']}|{float(row['start_seconds']):.6f}"
def hash_score(key,seed=SEED): return int(hashlib.sha256(f'{seed}|MEP|{key}'.encode()).hexdigest()[:16],16)/2**64

def equal_person_weights(frame):
    n=frame.groupby('subject').subject.transform('size').to_numpy()
    return 1/(frame.subject.nunique()*n)

class CheckpointState:
    """State holder for trusted local sklearn checkpoint parameter extraction."""
    def __setstate__(self,state): self.__dict__.update(state)

def load_parameter_model(directory):
    # Inference uses only the frozen scaler/linear coefficients. Do not import or
    # retrain a different sklearn estimator to disguise a version mismatch.
    import joblib.numpy_pickle,inspect
    class ParametersUnpickler(joblib.numpy_pickle.NumpyUnpickler):
        def find_class(self,module,name):
            if (module=='pmtools.models' and name=='ClassicalModel') or module.startswith('sklearn.'):
                return CheckpointState
            return super().find_class(module,name)
    path=Path(directory)/'model.joblib'
    with path.open('rb') as f:
        kw={'mmap_mode':None}
        if 'ensure_native_byte_order' in inspect.signature(ParametersUnpickler).parameters:kw['ensure_native_byte_order']=True
        state=ParametersUnpickler(str(path),f,**kw).load()
    class LinearInference:
        def predict(self,X):
            z=(np.asarray(X)-state.scaler.mean_)/state.scaler.scale_
            logits=z@state.model.coef_.T+state.model.intercept_
            return 1/(1+np.exp(-logits.reshape(-1)))
    return LinearInference()

def person_quantile(values,subjects,fraction=.2):
    values=np.asarray(values);subjects=np.asarray(subjects);order=np.argsort(values,kind='stable')
    _,inverse,counts=np.unique(subjects,return_inverse=True,return_counts=True)
    weights=1/(len(counts)*counts[inverse]); j=min(np.searchsorted(np.cumsum(weights[order]),fraction-1e-12),len(order)-1)
    return float(values[order[j]])

def select_rule(frame,kind,target,seed=SEED,boundary=None):
    # No reference labels or secondary outputs are accessed here.
    p=frame.primary_probability.to_numpy(); q=frame.primary_quality.to_numpy()
    valid=np.isfinite(p)
    ties=np.array([hash_score(k,seed) for k in frame.window_key])
    scores={'uncertainty':1-abs(2*p-1),'quality':1-q,'random':ties}[kind]
    if boundary is None:
        ids=np.flatnonzero(valid); order=ids[np.lexsort((-ties[ids],-scores[ids]))]
        cumulative=np.r_[0,np.cumsum(equal_person_weights(frame)[order])]
        k=int(np.argmin(abs(cumulative-target)))
        if k==0: boundary={'none':True}
        elif k==len(order): boundary={'all':True}
        else: boundary={'score':float(scores[order[k-1]]),'tie':float(ties[order[k-1]])}
    if boundary.get('none'): selected=np.zeros(len(frame),bool)
    elif boundary.get('all'): selected=valid
    else: selected=valid&((scores>boundary['score'])|((scores==boundary['score'])&(ties>=boundary['tie'])))
    return selected,boundary

def quantile(p,y,alpha=.1):
    finite=np.isfinite(p);scores=np.sort(np.where(y[finite]==1,1-p[finite],p[finite]))
    rank=math.ceil((len(scores)+1)*(1-alpha))
    return (float(scores[rank-1]) if rank<=len(scores) else float('inf')),rank,len(scores)

def execute(frame,calls,c,pq,sq,no_conformal=False):
    """Offline replay. Callback use is masked by calls; trigger sees primary state only."""
    p=frame.primary_probability.to_numpy().copy(); q=frame.primary_quality.to_numpy()
    avail=np.isfinite(p); calls=np.asarray(calls,bool)&avail
    secondary_p=frame.secondary_probability.to_numpy(); secondary_q=frame.secondary_quality.to_numpy()
    final=p.copy(); final[calls]=(secondary_p[calls]+q[calls]*p[calls])/(1+q[calls])
    qpass=np.where(calls,secondary_q>=sq,q>=pq)
    valid=np.isfinite(final); sets=(final<=c).astype(int)+2*((1-final)<=c).astype(int)
    sets[~valid]=0
    if no_conformal: sets=np.where(valid,np.where(final>=.5,2,1),0)
    report=valid&qpass&np.isin(sets,[1,2]); pred=np.where(sets==2,1,0)
    y=frame.label.to_numpy(); wrong=report&(pred!=y)
    cost=np.where(avail,115,0)+calls.astype(int)*305
    assert np.all(cost<=420)
    return dict(final=final,sets=sets,report=report,wrong=wrong,calls=calls,cost=cost/100,
                covered=np.where(y==1,(sets&2)>0,(sets&1)>0))

def person_metrics(frame,res,strategy):
    z=pd.DataFrame(dict(subject=frame.subject.to_numpy(),label=frame.label.to_numpy(),
        report=res['report'].astype(float),wrong=res['wrong'].astype(float),
        loss=res['wrong'].astype(float)+.2*(~res['report']),call=res['calls'].astype(float),
        cost=res['cost'],coverage=res['covered'].astype(float)))
    result=z.groupby('subject',sort=True).mean().reset_index()
    result['risk']=result.wrong/result.report.replace(0,np.nan)
    result['strategy']=strategy
    return result

def balanced(values,labels):
    if not np.isfinite(values[labels==0]).any() or not np.isfinite(values[labels==1]).any(): return float('nan')
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        return .5*np.nanmean(values[labels==0])+.5*np.nanmean(values[labels==1])

def bootstrap_summary(persons):
    ids=sorted(persons.subject.unique()); first=persons.drop_duplicates('subject').set_index('subject').loc[ids]
    lab=first.label.to_numpy().astype(int); rng=np.random.default_rng(SEED)
    neg=np.flatnonzero(lab==0);pos=np.flatnonzero(lab==1)
    draws=np.concatenate([rng.choice(neg,(10000,len(neg))),rng.choice(pos,(10000,len(pos)))],axis=1)
    summary=[]; all_loss={}
    for name,g in persons.groupby('strategy',sort=False):
        g=g.set_index('subject').loc[ids]; row={'strategy':name,'n':len(g),'risk_people':int(g.risk.notna().sum())}
        for metric in ['loss','report','risk','call','cost','coverage','wrong']:
            v=g[metric].to_numpy();vv=v[draws]
            with warnings.catch_warnings():
                warnings.simplefilter('ignore',RuntimeWarning)
                b=.5*np.nanmean(vv[:,:len(neg)],axis=1)+.5*np.nanmean(vv[:,len(neg):],axis=1)
            b=b[np.isfinite(b)];row[metric]=balanced(v,lab)
            row[metric+'_lo']=float(np.quantile(b,.025)) if len(b)>=9500 else np.nan
            row[metric+'_hi']=float(np.quantile(b,.975)) if len(b)>=9500 else np.nan
        all_loss[name]=g.loss.to_numpy();summary.append(row)
    contrasts=[]
    for name,v in all_loss.items():
        if name=='original_adaptive':continue
        d=all_loss['original_adaptive']-v; b=d[draws].mean(axis=1)
        contrasts.append(dict(left='original_adaptive',right=name,metric='decision_loss',estimate=float(d.mean()),
            low=float(np.quantile(b,.025)),high=float(np.quantile(b,.975)),n=len(ids),bootstrap_replicates=10000,
            analysis='retrospective exploratory; no refitting; intervals not multiplicity-adjusted'))
    return pd.DataFrame(summary),pd.DataFrame(contrasts)

def build_cache():
    from pmtools.protocol import FrozenDesign
    from pmtools.schema import Signal
    from pmtools.signals import base_features,UnavailableSignal
    design=FrozenDesign(); original=AF_BASELINE
    primary=load_parameter_model(original/'models/primary'); secondary=load_parameter_model(original/'models/secondary')
    idx=pd.read_csv(SOURCE/'03_Data/qualified_indices/P3/window_eligibility.csv',dtype={'caseid':str,'subjectid':str})
    rows=[];audit=[]
    for i,person in enumerate(design.tasks['af_afl']):
        group=idx[(idx.subjectid==person['source_subject'])&idx.technical_qualified.astype(str).str.lower().eq('true')]
        for case,g in group.groupby('caseid',sort=True):
            path=DATA/'vitaldb_af_afl_p3_v1/prepared_native_windows'/(case+'.npz')
            with np.load(path,allow_pickle=False) as z:
                starts=z['starts'];ecg=z['ecg'];ppg=z['ppg'];ef=1/float(z['ecg_dt']);pf=1/float(z['ppg_dt'])
                assert str(z['subjectid'].item())==person['source_subject'] and int(z['label'])==person['label']
                assert len(starts)==len(g) and set(starts)==set(g.start_seconds) and len(set(starts))==len(starts)
                assert ecg.shape[0]==ppg.shape[0]==len(starts)
                assert ecg.shape[1]/ef==ppg.shape[1]/pf==10
                primary_x=[];secondary_x=[];validp=[];valids=[]
                for a,b in zip(ppg,ecg):
                    assert np.isfinite(a).all() and np.isfinite(b).all()
                    try: x=base_features(Signal(a,pf,'arbitrary_unit'),'BVP');validp.append(True)
                    except UnavailableSignal:x=np.zeros(15);validp.append(False)
                    try: s=base_features(Signal(b,ef,'source_unit'),'ECG');valids.append(True)
                    except UnavailableSignal:s=np.zeros(15);valids.append(False)
                    primary_x.append(x);secondary_x.append(s)
                X=np.array(primary_x);S=np.array(secondary_x)
                p=primary.predict(X);s=secondary.predict(S);p[~np.array(validp)]=np.nan;s[~np.array(valids)]=np.nan
                def q_from(x,valid):
                    stability=np.where(x[:,9]*10>=2,np.clip(1-x[:,11]/.5,0,1),0)
                    q=np.clip((.3*x[:,7]+.2*(1-x[:,8])+.25*stability+.15*x[:,13])/.9,0,1)
                    return np.where(valid,q,0)
                q=q_from(X,validp);sq=q_from(S,valids);qspec=np.where(validp,np.clip((.3*X[:,7]+.2*(1-X[:,8]))/.5,0,1),0)
                for j,start in enumerate(starts):
                    row=dict(subject=person['subject'],record=str(case),start_seconds=float(start),end_seconds=float(start+10),
                        role=person['role'],label=int(person['label']),primary_probability=p[j],primary_quality=q[j],
                        secondary_probability=s[j],secondary_quality=sq[j],spectral_quality=qspec[j])
                    row['window_key']=window_key(row);rows.append(row)
                audit.append(dict(record=str(case),subject=person['subject'],role=person['role'],windows=len(starts),
                    ecg_hz=ef,ppg_hz=pf,finite=True,index_matched=True,sha256=sha(path)))
        if i%10==0:print('AF_RAW_FEATURES',i+1,'of',len(design.tasks['af_afl']),flush=True)
    df=pd.DataFrame(rows).sort_values(['subject','record','start_seconds']).reset_index(drop=True)
    assert not df.window_key.duplicated().any()
    df.to_csv(OUT/'af_signal_cache.csv.gz',index=False)
    pd.DataFrame(audit).to_csv(OUT/'af_native_window_audit.csv',index=False)
    js(OUT/'environment.json',{'python':sys.version,'executable':sys.executable,'packages':{n:__import__(n).__version__ for n in ['numpy','pandas','scipy','joblib','wfdb']},'original_environment_restored_exactly':False,'checkpoint_loading':'trusted local joblib parameter extraction without estimator refitting; explicit standardized logistic inference','cache_note':'offline feature cache; not evidence of conditional hardware acquisition or timings; numerical agreement must pass original saved predictions'})
    return df

def fit_gain(frame,ratio,global_only=False):
    p=frame.primary_probability.to_numpy();q=frame.primary_quality.to_numpy();s=frame.secondary_probability.to_numpy(); y=frame.label.to_numpy()
    before=np.where(np.isfinite(p),(p>=.5)!=y,1).astype(float)
    f=(s+q*p)/(1+q);after=np.where(np.isfinite(f),(f>=.5)!=y,1).astype(float)
    gain=before-after; global_gain=float(equal_person_weights(frame)@gain)
    cells=list(zip(np.minimum(3,(q*4).astype(int)),np.minimum(3,(abs(2*p-1)*4).astype(int))))
    vals=np.full(len(frame),global_gain);bins={}; supports=[]
    for key in sorted(set(cells)):
        use=np.array([x==key for x in cells]);part=frame.iloc[np.flatnonzero(use)];m=part.subject.nunique()
        local=float(equal_person_weights(part)@gain[use]);value=(m*local+5*global_gain)/(m+5) if m>=3 else global_gain
        bins[key]=value;supports.append(dict(quality_bin=key[0],confidence_bin=key[1],people=m,windows=int(use.sum()),
            raw_gain=local,shrunk_gain=value,global_fallback=m<3))
    return bins,global_gain,pd.DataFrame(supports)

def benefit_calls(frame,bins,global_gain,ratio,global_only=False):
    p=frame.primary_probability.to_numpy();q=frame.primary_quality.to_numpy();valid=np.isfinite(p)
    out=np.zeros(len(frame),bool)
    for i in np.flatnonzero(valid):
        cell=(min(3,int(q[i]*4)),min(3,int(abs(2*p[i]-1)*4)))
        gain=global_gain if global_only else bins.get(cell,global_gain)
        out[i]=gain>.02*3.05*ratio
    return out

def run_analysis(df):
    original=AF_BASELINE
    policy=json.loads((original/'policy.json').read_text(encoding='utf-8'))
    bins={ast.literal_eval(k):v for k,v in policy['bins'].items()};global_gain=policy['global_gain'];ratio=policy['latency_ratio']
    pq=policy['quality_threshold_primary'];sq=policy['quality_threshold_secondary']
    pol=df[df.role=='policy'].reset_index(drop=True);cal=df[df.role=='conformal'].reset_index(drop=True);ev=df[df.role=='evaluation'].reset_index(drop=True)
    assert pol.subject.nunique()==cal.subject.nunique()==15 and ev.subject.nunique()==60
    assert not set(pol.subject)&set(cal.subject) and not set(ev.subject)&(set(pol.subject)|set(cal.subject))
    original_pol=benefit_calls(pol,bins,global_gain,ratio)
    target=float(equal_person_weights(pol)@original_pol)
    specs=[]
    for kind in ['attempt','quality','fixed_fusion','adaptive']:
        specs.append(dict(name='original_'+kind,kind=kind))
    for kind in ['uncertainty','quality','random']:
        seeds=[SEED] if kind!='random' else list(range(SEED,SEED+5))
        for seed in seeds:
            specs.append(dict(name=f'{kind}_matched'+('' if seed==SEED else f'_seed{seed}'),kind='trigger',trigger=kind,target=target,seed=seed))
        for rate in [0,.025,.05,.1,.2,.5,1]:
            specs.append(dict(name=f'{kind}_rate_{rate:g}',kind='trigger',trigger=kind,target=rate,seed=SEED))
    specs.extend([dict(name='ablate_global_gain',kind='global'),dict(name='ablate_no_conformal',kind='no_conformal'),dict(name='ablate_spectral_quality',kind='spectral')])
    frozen_plan={'protocol':'MEP_RETROSPECTIVE_20261102_v1','frozen_at_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'test_results_previously_seen':True,'new_confirmatory_claim':False,'model_training':False,'original_policy_target_call_fraction':target,
        'specifications':specs,'alpha':.1,'bootstrap_replicates':10000,'seed':SEED,
        'spectral_quality_formula':'(.30*band + .20*(1-entropy))/.50; replace primary quality only',
        'loss_weights':[.1,.2,.3,.5],'secondary_costs':[1,3,5,10]}
    plan_path=PROTOCOL_PATH
    if not plan_path.exists():js(plan_path,frozen_plan)
    else:
        frozen=json.loads(plan_path.read_text(encoding='utf-8'));assert frozen['specifications']==specs
    # Validate raw signal probabilities and quality against saved full results.
    saved=pd.read_csv(original/'predictions.csv',dtype={'record':str})
    saved=saved[saved.budget_hundredths==420].copy();saved['window_key']=saved.apply(window_key,axis=1)
    base=saved[saved.strategy=='quality'].set_index('window_key').loc[ev.window_key]
    errors={field:float(np.nanmax(abs(ev[field].to_numpy()-base[field].to_numpy()))) for field in ['primary_probability','primary_quality']}
    assert errors['primary_probability']<1e-7 and errors['primary_quality']<1e-10,errors
    persons=[];summeta=[];window_outputs=[]; replays=[]
    for spec in specs:
        cc=cal.copy();ee=ev.copy();pp=pol.copy();current_pq=pq
        if spec['kind']=='spectral':
            for x in [cc,ee,pp]:x['primary_quality']=x.spectral_quality
            train=df[df.role=='train']
            current_pq=person_quantile(train.spectral_quality,train.subject,.2)
            bb,gg,support=fit_gain(pp,ratio)
        else:bb,gg=bins,global_gain
        if spec['kind']=='trigger':
            policy_calls,boundary=select_rule(pp,spec['trigger'],spec['target'],spec['seed'])
            c_calls,_=select_rule(cc,spec['trigger'],spec['target'],spec['seed'],boundary)
            e_calls,_=select_rule(ee,spec['trigger'],spec['target'],spec['seed'],boundary)
        elif spec['kind'] in ('attempt','quality'):
            policy_calls=np.zeros(len(pp),bool);c_calls=np.zeros(len(cc),bool);e_calls=np.zeros(len(ee),bool);boundary=None
        elif spec['kind']=='fixed_fusion':
            policy_calls=np.ones(len(pp),bool);c_calls=np.ones(len(cc),bool);e_calls=np.ones(len(ee),bool);boundary=None
        else:
            go=spec['kind']=='global'
            policy_calls=benefit_calls(pp,bb,gg,ratio,go);c_calls=benefit_calls(cc,bb,gg,ratio,go);e_calls=benefit_calls(ee,bb,gg,ratio,go);boundary=None
        cp=execute(cc,c_calls,1,current_pq,sq)['final'];q,rank,n=quantile(cp,cc.label.to_numpy())
        no_conf=spec['kind'] in ('no_conformal','attempt')
        result=execute(ee,e_calls,q,current_pq,sq,no_conf)
        if spec['kind']=='attempt':
            finite=np.isfinite(ee.primary_probability.to_numpy());pred=ee.primary_probability.to_numpy()>=.5
            result.update(report=finite,wrong=finite&(pred!=ee.label.to_numpy()),cost=np.where(finite,1.,0.))
        persons.append(person_metrics(ee,result,spec['name']))
        summary=dict(spec,calibration_quantile=q,calibration_rank=rank,calibration_windows=n,primary_quality_threshold=current_pq,
                     policy_actual_call=float(equal_person_weights(pp)@policy_calls),boundary=boundary)
        summeta.append(summary)
        w=ee[['subject','record','start_seconds','label','window_key']].copy();w['strategy']=spec['name']
        for key in ['final','sets','report','wrong','calls','cost','covered']:w[key]=result[key]
        window_outputs.append(w)
        if spec['kind'] in ('attempt','quality','fixed_fusion','adaptive'):
            old=saved[saved.strategy==spec['kind']].set_index('window_key').loc[ee.window_key]
            mismatch={'report':int(np.sum(result['report']!=~old.abstain.to_numpy())),
                'calls':int(np.sum(result['calls']!=old.secondary_called.to_numpy())),
                'cost':int(np.sum(abs(result['cost']-old.normalized_cost.to_numpy())>1e-10))}
            if spec['kind']!='attempt':mismatch['probability_max_abs_error']=float(np.nanmax(abs(result['final']-old.probability.to_numpy())))
            replays.append(dict(strategy=spec['name'],**mismatch));assert mismatch['report']==mismatch['calls']==mismatch['cost']==0,mismatch
        print('STRATEGY_DONE',spec['name'],flush=True)
    persons=pd.concat(persons,ignore_index=True);summary,contrasts=bootstrap_summary(persons)
    persons.to_csv(OUT/'person_endpoints.csv',index=False);summary.to_csv(OUT/'strategy_summary_CI.csv',index=False);contrasts.to_csv(OUT/'paired_exploratory_contrasts.csv',index=False)
    pd.concat(window_outputs,ignore_index=True).to_csv(OUT/'strategy_predictions.csv.gz',index=False)
    js(OUT/'strategy_metadata.json',summeta);js(OUT/'original_replay_verification.json',dict(raw_state_errors=errors,replays=replays,all_passed=True))
    _,_,support=fit_gain(pol,ratio);support.to_csv(OUT/'benefit_bin_support.csv',index=False)
    sensitivities=[]
    for rho in [.1,.2,.3,.5]:
        z=persons.copy();z['loss']=z.wrong+rho*(1-z.report)
        for name,g in z.groupby('strategy'):sensitivities.append(dict(kind='omission_penalty',value=rho,strategy=name,loss=g.loss.mean(),report=g.report.mean(),call=g.call.mean()))
    for c in [1,3,5,10]:
        for name,g in persons.groupby('strategy'):
            sensitivities.append(dict(kind='ECG_price',value=c,strategy=name,loss=g.loss.mean(),mean_cost=(1.15+(c+.05)*g.call).mean() if name!='original_attempt' else 1.,call=g.call.mean()))
    pd.DataFrame(sensitivities).to_csv(OUT/'fixed_policy_sensitivity.csv',index=False)
    sub=[]
    for w in window_outputs:
        for label,g in w.groupby('label'):
            for pid,part in g.groupby('subject'):
                sub.append(dict(strategy=g.strategy.iloc[0],label=label,subject=pid,coverage=part.covered.mean(),report=part.report.mean(),call=part.calls.mean(),wrong=part.wrong.mean()))
    pd.DataFrame(sub).to_csv(OUT/'rhythm_person_diagnostics.csv',index=False)
    print(summary[summary.strategy.isin(['original_quality','original_fixed_fusion','original_adaptive','uncertainty_matched','quality_matched','random_matched','ablate_global_gain','ablate_no_conformal','ablate_spectral_quality'])][['strategy','loss','report','risk','call','coverage']].to_string(index=False),flush=True)

if __name__=='__main__':
    cache=OUT/'af_signal_cache.csv.gz'
    if not cache.exists() and not os.environ.get('MEP_REBUILD_CACHE'):
        cache=FROZEN_CACHE
    df=build_cache() if os.environ.get('MEP_REBUILD_CACHE') else (pd.read_csv(cache,dtype={'record':str}) if cache.exists() else build_cache())
    run_analysis(df)
