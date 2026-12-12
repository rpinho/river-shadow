"""Run with python refcheck.py DIRECTORY_CONTAINING_RAW. Requires ephem."""
import csv,json,gzip,sys,ephem
from collections import Counter,defaultdict
from datetime import datetime,timedelta
from pathlib import Path
from statistics import median
from decimal import Decimal
root=Path(sys.argv[1])
def table(key):
    return list(csv.DictReader((root/(key+'.csv')).open()))
def features(path):
    return json.loads(path.read_text())['features']
meta=features(root/'metadata.json')
locations={f['id']:f['properties'] for path in root.glob('locations*.json') for f in features(path)}
ids=Counter(f['properties']['monitoring_location_id'] for f in meta)
def select(day):
    candidates=[]
    for f in meta:
        p=f['properties']
        k=p['monitoring_location_id']
        if ids[k]!=1 or len(k)>14 or k=='USGS-01491000':continue
        if not (p['begin'] and p['end'] and p['begin']<'2017-08' and p['end']>'2024-05'):continue
        observer=ephem.Observer()
        lon,lat=f['geometry']['coordinates']
        observer.lon=str(lon)
        observer.lat=str(lat)
        observer.pressure=0
        def magnitude(t):
            observer.date=datetime.fromisoformat(day)+timedelta(minutes=t)
            a,b=ephem.Moon(observer),ephem.Sun(observer)
            return .5+(a.radius-ephem.separation(a,b))/(2*b.radius)
        peak=max(range(900,1321,15),key=magnitude)
        peak=max(range(peak-15,peak+16),key=magnitude)
        mag=magnitude(peak)
        if mag<.90:continue
        loc=locations[k]
        if loc['site_type_code']=='ST' and 0<(loc['drainage_area'] or 0)<=500:
            candidates.append((mag,k,peak,p['hydrologic_unit_code'][:8]))
    chosen={}
    for m,k,t,h in sorted(candidates):
        chosen[h]=(m,k,t)
    top=sorted(chosen.values(),reverse=True)[:45]
    assert [(k,t) for m,k,t in top]==[(s['site'],int(s['peak'])) for s in table('sites') if s['day']==day]
    print(day,len(candidates),len(chosen),'selection matches')
    return {k:t for m,k,t in top}
def load(day):
    seen=defaultdict(set)
    readings=defaultdict(dict)
    duplicates=set()
    for path in (root/'raw').glob(day+'_*.json.gz'):
        for r in json.load(gzip.open(path)):
            if r['approval_status']!='Approved':continue
            assert (r['parameter_code'],r['statistic_id'],r['unit_of_measure'])==('00010','00011','degC')
            k=r['monitoring_location_id']
            seen[k].add(r['time_series_id'])
            t=datetime.fromisoformat(r['time'])
            assert not(t.utcoffset() or t.microsecond)
            i=(t.date()-datetime.fromisoformat(day).date()).days*1440+t.hour*60+t.minute
            i=i*60+t.second
            if i in readings[k]:duplicates.add(k)
            v=Decimal(r['value'])*1000
            assert v==int(v)
            readings[k][i]=int(v)
    return {k:a for k,a in readings.items() if k not in duplicates and len(seen[k])==1}
offsets=sorted(range(-600,601),key=abs)
days=range(-15,16)
def panel(records,sites,shift=0):
    result={}
    for k,peak in sites.items():
        r=records.get(k,{})
        changes=[]
        lengths=[]
        for d in days:
            times=[next((60*t+i for i in offsets if 60*t+i in r),None)
                   for t in range(d*1440+peak+shift-105,d*1440+peak+shift+121,75)]
            if None in times:break
            changes.append([r[b]-r[a] for a,b in zip(times,times[1:])])
            lengths.extend((b-a)/60 for a,b in zip(times,times[1:]))
        else:
            scores=[x+z-2*y for x,y,z in changes]
            base=median(scores)
            result[k]=([v-base for v in scores],changes[15],lengths)
    return result
def check(day,p,window):
    vals=[median(row) for row in zip(*(a[0] for a in p.values()))]
    rank=lambda v:sum(x>=v for x in vals)
    rows=[r for r in table('paired' if window=='paired' else 'daily') if r.get('event',r.get('date'))==day and r.get('window','paired')==window]
    assert len(rows)==31
    for r in rows:
        v=vals[int(r['offset'])+15]
        assert abs(float(r['score'])-v/2000)<1e-8 and int(r['rank'])==rank(v)
    print(day,window,len(p),vals[15]/2000,rank(vals[15]),max(vals[:15]+vals[16:])/2000,[i-15 for i,v in enumerate(vals) if v==max(vals)])
    if window=='main':
        print('changes',[median(a)/1000 for a in zip(*(r[1] for r in p.values()))],'positive',sum(r[0][15]>0 for r in p.values()),'durations',Counter(i for r in p.values() for i in r[2]))
        strict=[r[0] for r in p.values() if set(r[2])=={75}]
        a=[median(row) for row in zip(*strict)]
        print('exact spacing only',len(strict),a[15]/2000,max(a[:15]+a[16:])/2000)
        for omitted in p:
            a=[median(row) for row in zip(*(p[k][0] for k in p if k!=omitted))]
            assert a[15]>max([0]+a[:15]+a[16:])
members=[]
for day,later in [('2017-08-21','2018-08-21'),('2024-04-08','2025-04-08')]:
    sites=select(day)
    data=load(day)
    main=panel(data,sites)
    members.append(set(main))
    check(day,main,'main')
    clocks={k:sites[k] for k in main}
    check(day,panel(data,clocks,-360),'early')
    other=panel(load(later),clocks)
    check(day,{k:main[k] for k in other},'paired')
    check(later,other,'paired')
print('shared',len(set.intersection(*members)))
