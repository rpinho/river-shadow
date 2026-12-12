"""Independent scalar recomputation from raw USGS rows, including paired controls."""
from statistics import median
from datetime import datetime,timedelta,timezone
from collections import defaultdict
from pathlib import Path
import json,gzip,csv,bisect,hashlib
def read(f):
 with open(f+'.csv') as h:return list(csv.DictReader(h))
sites=read('sites');daily=read('daily')
def data(day):
 records=defaultdict(list);sources=defaultdict(set)
 for path in Path('raw').glob(day+'_*.json.gz'):
  with gzip.open(path) as f:
   for r in json.load(f):
    if r['approval_status']!='Approved':continue
    assert (r['parameter_code'],r['statistic_id'],r['unit_of_measure'])==('00010','00011','degC')
    k=r['monitoring_location_id'];sources[k].add(r['time_series_id'])
    records[k].append((datetime.fromisoformat(r['time']),float(r['value'])))
 return {k:sorted(a) for k,a in records.items() if len(sources[k])==1 and len({t for t,v in a})==len(a)}
def calc(day,records,offset=0):
 out={}
 for s in sites:
  k=s['site']
  if k not in records or s['day'][4:]!=day[4:]:continue
  a=records[k];scores=[]
  for d in range(-15,16):
   vv=[]
   for m in (-105,-30,45,120):
    target=datetime.fromisoformat(day).replace(tzinfo=timezone.utc)+timedelta(days=d,minutes=int(s['peak'])+offset+m)
    i=bisect.bisect_left(a,(target,))
    t,v=min(a[max(i-1,0):i+1],key=lambda x:abs(x[0]-target))
    if abs(t-target)<=timedelta(minutes=10):vv.append(v)
   if len(vv)==4:
    x,y,z,w=vv;scores.append(round((w-x+3*(y-z))/2,8))
  if len(scores)==31:out[k]=[round(v-median(scores),8) for v in scores]
 return out
def aggregate(out,keys):return [median(row) for row in zip(*(out[k] for k in sorted(keys)))]
paired=[];overlap=[]
for day,control in [('2017-08-21','2018-08-21'),('2024-04-08','2025-04-08')]:
 records=data(day);main=calc(day,records);early=calc(day,records,-360);overlap.append(set(main))
 for name,result in [('main',main),('early',early)]:
  ks=set(main)&set(result)
  assert ks=={x['site'] for x in read('coverage') if x['event']==day and x[name]=='True'}
  original=[float(x['score']) for x in daily if x['event']==day and x['window']==name]
  got=aggregate(result,ks);assert len(original)==len(got)==31 and max(abs(a-b) for a,b in zip(original,got))<1e-7
  print('verified',day,name,len(ks))
 other=calc(control,data(control));ks=set(main)&set(other)
 for label,out in [(day,main),(control,other)]:
  a=aggregate(out,ks);print('paired',label,len(ks),a[15],sum(z>=a[15] for z in a),max(a))
  for i,v in enumerate(a):paired.append([label,len(ks),i-15,v,sum(z>=v for z in a)])
print('shared sites',len(overlap[0]&overlap[1]))
with open('paired.csv','w') as h:
 w=csv.writer(h);w.writerow(['date','sites','offset','score','rank']);w.writerows(paired)
