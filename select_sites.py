import json,datetime as dt,ephem,math,collections,requests,pandas as pd
from pathlib import Path
base='https://api.waterdata.usgs.gov/ogcapi/v0/collections/'
if not Path('metadata.json').exists():
 r=requests.get(base+'time-series-metadata/items?parameter_code=00010&statistic_id=00011&bbox=-95,30,-67,48&limit=10000&f=json',timeout=90);r.raise_for_status();Path('metadata.json').write_bytes(r.content)
data=json.load(open('metadata.json'))['features']
ids=collections.Counter(x['properties']['monitoring_location_id'] for x in data)
rows=[]
for f in data:
 p=f['properties'];i=p['monitoring_location_id']
 if not ((p['begin'] or 'z')<'2017-08' and (p['end'] or '')>'2024-05' and ids[i]==1 and len(i)<=14 and i!='USGS-01491000'):continue
 lon,lat=f['geometry']['coordinates'];obs=ephem.Observer();obs.lat=str(float(lat));obs.lon=str(float(lon));obs.pressure=0
 for day in ['2017-08-21','2024-04-08']:
  def mag(t):
   obs.date=dt.datetime.fromisoformat(day)+dt.timedelta(minutes=t)
   s=ephem.Sun(obs);m=ephem.Moon(obs);return (s.radius+m.radius-ephem.separation(s,m))/(2*s.radius)
  _,t=max((mag(t),t) for t in range(16*60,21*60,10));v,t=max((mag(t),t) for t in range(t-10,t+11))
  if v>=.9:rows.append(dict(day=day,site=i,lat=lat,lon=lon,peak=t,mag=v,huc=str(p['hydrologic_unit_code'])[:8]))
df=pd.DataFrame(rows).sort_values('mag',ascending=False);print(df.groupby('day').size())
for j in range(0,len(df.site.unique()),60):
 subset=df.site.unique()[j:j+60];file=Path(f'locations{j}.json')
 if not file.exists():
  r=requests.get(base+'monitoring-locations/items',params=dict(id=','.join(subset),limit=100,f='json'),timeout=55);print(r.status_code,len(r.content),flush=True);r.raise_for_status();file.write_bytes(r.content)
 loc=[f['properties'] for f in json.loads(file.read_bytes())['features']]
 for p in loc:
  if p['site_type_code']=='ST':
   df.loc[df.site==p['id'],'area']=p['drainage_area'];df.loc[df.site==p['id'],'name']=p['monitoring_location_name']
df=df[(df.area>0)&(df.area<=500)].drop_duplicates(['day','huc'])
print(df.groupby('day').size());df.groupby('day').head(45).to_csv('sites.csv',index=False)
