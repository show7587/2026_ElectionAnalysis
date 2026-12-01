import re, json, html, collections
ROOT='/Users/wadelin/Github/2026_ElectionAnalysis/'; R=ROOT+'raw/township/'
meta=json.load(open(R+'meta.json'))
vmap=json.load(open(ROOT+'raw/council3/station_village.json'))   # station -> {town,village,tcode,vcode}
def parse(path):
    s=open(path,encoding='utf8').read()
    seats=int(re.search(r'應選人數:\s*(\d+)',s).group(1)); ts=re.search(r'資料時間:&nbsp;([^<]+)',s).group(1).strip()
    rows=[]
    for tr in re.findall(r'<tr>(.*?)</tr>',re.search(r'<tbody>(.*?)</tbody>',s,re.S).group(1),re.S):
        mark,no,name,sex,v,pct,party=[html.unescape(re.sub(r'<[^>]+>','',t)).strip() for t in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)]
        rows.append(dict(no=int(no),name=name,sex=sex,party=party,votes=int(v.replace(',','')),pct=float(pct),elected=mark=='◎'))
    return dict(seats=seats,time=ts,rows=rows)
out=dict(source='https://vote.cec.gov.tw/2026-local/zh-TW/indexP.html',towns=[],mayor={},rep={})
issues=[]; times=set()
for tc,m in meta.items():
    out['towns'].append(dict(code=tc,name=m['name'],districts=m['districts'],villages=[dict(key=f'{tc}_{vc}',name=vn) for vc,vn in m['villages']]))
    for vc,vn in m['villages']:
        p=parse(R+f'tv_{tc}_{vc}.html'); times.add(p['time'])
        tot=sum(r['votes'] for r in p['rows'])
        out['mayor'][f'{tc}_{vc}']=dict(town=m['name'],village=vn,seats=p['seats'],total=tot,contested=len(p['rows'])>1,candidates=p['rows'])
        if tot==0: issues.append(('mayor zero',tc,vn))
        if not any(r['elected'] for r in p['rows']): issues.append(('mayor no elected',tc,vn))
    out['rep'][tc]={}
    for dd in m['districts']:
        d=parse(R+f'rep_{tc}_{dd}.html'); times.add(d['time'])
        ps=json.load(open(R+f'rep_{tc}_{dd}_PS.json'))
        stations=[];villages={}
        for sid in ps:
            sp=parse(R+f'repst_{tc}_{dd}_{sid}.html'); mp=vmap[sid]
            if mp['tcode']!=tc: issues.append(('station town mismatch',sid))
            votes={r['no']:r['votes'] for r in sp['rows']}
            k=f"{mp['tcode']}_{mp['vcode']}"
            stations.append(dict(station_id=sid,village=mp['village'],key=k,votes=votes))
            v=villages.setdefault(k,dict(village=mp['village'],stations=[],votes={}))
            v['stations'].append(sid)
            for no,n in votes.items(): v['votes'][no]=v['votes'].get(no,0)+n
        for r in d['rows']:
            if sum(s['votes'][r['no']] for s in stations)!=r['votes']: issues.append(('sum mismatch',tc,dd,r['name']))
        out['rep'][tc][dd]=dict(seats=d['seats'],candidates=d['rows'],stations=stations,villages=villages)
# 跨選區的村
owner=collections.defaultdict(set)
for tc,ds in out['rep'].items():
    for dd,d in ds.items():
        for k in d['villages']: owner[k].add(dd)
split=[(k,sorted(v)) for k,v in owner.items() if len(v)>1]
nov=[f"{t['code']}_{v['key']}" for t in out['towns'] for v in t['villages'] if v['key'] not in owner]

# ---- 鄉鎮長：各鄉鎮的候選人相同，投開票所對應到村後彙整
out['tmayor']={}
for tc,m in meta.items():
    d=parse(R+f'tm_{tc}.html'); times.add(d['time'])
    ps=json.load(open(R+f'tm_{tc}_PS.json'))
    villages={}
    for sid in ps:
        sp=parse(R+f'tmst_{tc}_{sid}.html'); mp=vmap[sid]
        if mp['tcode']!=tc: issues.append(('tm station town mismatch',sid))
        k=f"{mp['tcode']}_{mp['vcode']}"
        v=villages.setdefault(k,dict(village=mp['village'],stations=[],votes={}))
        v['stations'].append(sid)
        for r in sp['rows']: v['votes'][r['no']]=v['votes'].get(r['no'],0)+r['votes']
    for r in d['rows']:
        if sum(v['votes'][r['no']] for v in villages.values())!=r['votes']: issues.append(('tm sum mismatch',tc,r['name']))
    for vc,vn in m['villages']:
        if f'{tc}_{vc}' not in villages: issues.append(('tm village without station',tc,vn))
    for v in villages.values(): v['total']=sum(v['votes'].values())
    out['tmayor'][tc]=dict(seats=d['seats'],candidates=d['rows'],villages=villages)
out['data_time']=sorted(times)[-1]
json.dump(out,open(ROOT+'data/township_votes.json','w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
print('times',times); print('issues',issues); print('villages split across districts',split); print('villages with no rep district',[v['key'] for t in out['towns'] for v in t['villages'] if v['key'] not in owner])
print('mayor villages',len(out['mayor']),'contested',sum(v['contested'] for v in out['mayor'].values()))
for tc,ds in out['rep'].items(): print(tc,{dd:(len(d['candidates']),d['seats'],len(d['villages'])) for dd,d in ds.items()})

for tc,t in out['tmayor'].items(): print('tmayor',tc,meta[tc]['name'],'cands',len(t['candidates']),'villages',len(t['villages']),[ (c['name'],c['votes'],'◎' if c['elected'] else '') for c in t['candidates']])
