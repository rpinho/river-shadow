import pandas as pd,numpy as np, gzip,json,hashlib
from pathlib import Path
for l in Path('freeze.log').read_text().splitlines()[1:]:
 h,p=l.split();assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
def score(a):
 x=np.diff(a,axis=-1)
 return (x[...,0]+x[...,2])/2-x[...,1]
def rank(x):return int((x>=x[15]-1e-8).sum())
assert abs(score(np.array([1.,2.,2.,3.]))-1)<1e-8 and score(np.arange(4))==0
assert rank(np.zeros(31))==31
def take(t,v,target):
 idx=np.searchsorted(t,target)
 a=np.maximum(idx-1,0);b=np.minimum(idx,len(t)-1)
 i=np.where(abs(t[a]-target)<=abs(t[b]-target),a,b)
 return np.where(abs(t[i]-target)<=10,v[i],np.nan)
assert np.allclose(take(np.array([0,10]),np.array([2.,3.]),np.array([5,20,21])),[2,3,np.nan],equal_nan=True)
details=[];daily=[];summary=[];quality=[]
for day,sites in pd.read_csv('sites.csv').groupby('day'):
 D=pd.Timestamp(day,tz='UTC')
 frames=[]
 for j in range(0,len(sites),3):
  with gzip.open(f'raw/{day}_{j}.json.gz') as f:frames.extend(json.load(f))
 df=pd.DataFrame(frames)
 assert set(df.monitoring_location_id)<=set(sites.site) and set(df.unit_of_measure)=={'degC'}
 print(day,len(df),df.approval_status.value_counts().to_dict())
 df=df[df.approval_status=='Approved'].copy()
 df['t']=(pd.to_datetime(df.time,utc=True)-D).dt.total_seconds()/60
 obs={}
 for r in sites.itertuples():
  a=df[df.monitoring_location_id==r.site].sort_values('t')
  good=a.time_series_id.nunique()==1 and a.t.is_unique
  target=r.peak+np.array([0,-360])[:,None,None]+1440*np.arange(-15,16)[:,None]+np.array([-105,-30,45,120])
  values=take(a.t.to_numpy(),pd.to_numeric(a.value,errors='coerce').to_numpy(float),target) if good else np.full(target.shape,np.nan)
  ok=np.isfinite(values).all(axis=(1,2))
  quality.append(dict(event=day,site=r.site,approved=len(a),unique_series=good,main=ok[0],early=ok.all()))
  if ok[0]:obs[r.site]=values
 for j,window in enumerate(['main','early']):
  keep={k:v[j] for k,v in obs.items() if np.isfinite(v[j]).all()}
  if not keep:continue
  a=np.stack(list(keep.values()));s=score(a);centered=s-np.median(s,axis=1,keepdims=True)
  m=np.median(centered,axis=0)
  loo=[rank(np.median(np.delete(centered,i,axis=0),axis=0)) for i in range(len(a))] if len(a)>1 else [None]
  for i,k in enumerate(keep):
   for n,t in enumerate(a[i]):
    details.append([day,window,k,n-15,*t,s[i,n],centered[i,n],loo[i]])
  for n,z in enumerate(m):daily.append([day,window,n-15,str((D+pd.Timedelta(days=n-15)).date()),z,int(sum(m>=z-1e-8))])
  summary.append([day,window,len(a),rank(m),m[15],np.delete(m,15).max(),*np.median(np.diff(a[:,15,:]),axis=0),sum(centered[:,15]>1e-8),max(loo)])
for name,data,cols in [('summary',summary,'event window n rank score best_other before during after positive worst_leave_out'),('daily',daily,'event window offset date score rank'),('values',details,'event window site offset t1 t2 t3 t4 score centered rank_without_site'),('coverage',quality,None)]:
 out=pd.DataFrame(data,columns=cols.split() if cols else None);out.to_csv(name+'.csv',index=False,float_format='%.7g')
 if name=='summary':print(out.to_string(index=False))
