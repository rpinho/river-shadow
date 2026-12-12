import pandas as pd,requests,time,gzip,json,concurrent.futures
from pathlib import Path
base='https://api.waterdata.usgs.gov/ogcapi/v0/collections/continuous/items'
def fetch(job):
 day,j,sites=job;d=pd.Timestamp(day);path=Path(f'raw/{day}_{j}.json.gz')
 if path.exists():return
 params=dict(monitoring_location_id=','.join(sites),parameter_code='00010',statistic_id='00011',datetime=f'{(d-pd.Timedelta(days=15)).date()}/{(d+pd.Timedelta(days=16)).date()}',limit=10000,f='json')
 url=base;rows=[]
 while url:
  for n in range(4):
   try:
    r=requests.get(url,params=params,timeout=100)
    if r.status_code==429:raise SystemExit('rate limited')
    r.raise_for_status();data=r.json();break
   except Exception:
    if n==3:raise
    time.sleep(4*2**n)
  rows.extend(f['properties'] for f in data['features'])
  url=next((l['href'] for l in data['links'] if l['rel']=='next'),None);params=None
  if url:assert url.startswith(base)
 with gzip.open(path,'wt') as h:json.dump(rows,h)
 print(day,j,len(rows),flush=True)
if __name__=='__main__':
 Path('raw').mkdir(exist_ok=True)
 jobs=[(day,j,list(df.site[j:j+3])) for day,df in pd.read_csv('sites.csv').groupby('day') for j in range(0,len(df),3)]
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(fetch,jobs))
