import re, json, html
ROOT='/Users/wadelin/Github/2026_ElectionAnalysis/'; R=ROOT+'raw/council3/'
def parse(path):
    s=open(path,encoding='utf8').read()
    title=re.search(r'<b>(.*?)</b>',s).group(1).strip()
    seats=int(re.search(r'應選人數:\s*(\d+)',s).group(1))
    rep=re.search(r'已送投票所數/總投票所數:\s*([\d/]+)',s).group(1)
    ts=re.search(r'資料時間:&nbsp;([^<]+)',s).group(1).strip()
    rows=[]
    for tr in re.findall(r'<tr>(.*?)</tr>',re.search(r'<tbody>(.*?)</tbody>',s,re.S).group(1),re.S):
        tds=[html.unescape(re.sub(r'<[^>]+>','',t)).strip() for t in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)]
        mark,no,name,sex,v,pct,party=tds
        rows.append(dict(no=int(no),name=name,sex=sex,votes=int(v.replace(',','')),pct=float(pct),party=party,mark=mark))
    return dict(title=title,seats=seats,reported=rep,time=ts,rows=rows)
d=parse(R+'district.html')
cands=[dict(no=r['no'],name=r['name'],sex=r['sex'],party=r['party'],elected=r['mark']=='◎',total_votes=r['votes'],total_pct=r['pct']) for r in d['rows']]
vmap=json.load(open(R+'station_village.json'))
villages={}; stations=[]
for sid,m in vmap.items():
    p=parse(R+f'st_{sid}.html')
    votes={r['no']:r['votes'] for r in p['rows']}
    assert set(votes)==set(c['no'] for c in cands),sid
    stations.append(dict(station_id=sid,town=m['town'],village=m['village'],votes=votes))
    k=m['tcode']+'_'+m['vcode']
    v=villages.setdefault(k,dict(town=m['town'],village=m['village'],stations=[],votes={}))
    v['stations'].append(sid)
    for no,n in votes.items(): v['votes'][no]=v['votes'].get(no,0)+n
# validate vs district and per town
bad=[]
for c in cands:
    if sum(s['votes'][c['no']] for s in stations)!=c['total_votes']: bad.append(('district',c['name']))
towns={}
for t in ['020','120','130','140','150','160','290','300','310']:
    p=parse(R+f'town_{t}.html'); tn=[v['town'] for v in villages.values() if True]
    towns[t]=p
for t,p in towns.items():
    for r in p['rows']:
        s=sum(v['votes'][r['no']] for k,v in villages.items() if k.startswith(t+'_'))
        if s!=r['votes']: bad.append((t,r['name'],s,r['votes']))
out=dict(source='https://vote.cec.gov.tw/2026-local/zh-TW/indexP.html',election=d['title'].replace(' 候選人得票數',''),seats=d['seats'],reported=d['reported'],data_time=d['time'],candidates=cands,stations=stations,villages=villages)
json.dump(out,open(ROOT+'data/pingtung_council3_votes.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(out['election'],out['reported'],out['data_time'],'seats',out['seats'],'cands',len(cands),'villages',len(villages),'stations',len(stations))
print('mismatch:',bad)
for c in cands: print(c['no'],c['name'],c['party'][:6],c['total_votes'],'◎' if c['elected'] else '')
