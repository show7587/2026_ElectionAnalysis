import re, json, sys, html
RAW='/Users/wadelin/Github/2026_ElectionAnalysis/raw/'
OUT='/Users/wadelin/Github/2026_ElectionAnalysis/data/wanluan_d1_votes.json'
STATIONS={'0434':'萬巒村','0435':'萬全村','0436':'萬和村','0437':'萬和村','0438':'鹿寮村','0439':'硫黃村'}
def parse(path):
    s=open(path,encoding='utf8').read()
    title=re.search(r'<b>(.*?)</b>',s).group(1).strip()
    seats=int(re.search(r'應選人數:\s*(\d+)',s).group(1))
    sub=re.search(r'已送投票所數/總投票所數:\s*([\d/]+)',s).group(1)
    ts=re.search(r'資料時間:&nbsp;([^<]+)',s).group(1).strip()
    rows=[]
    for tr in re.findall(r'<tr>(.*?)</tr>',re.search(r'<tbody>(.*?)</tbody>',s,re.S).group(1),re.S):
        tds=[html.unescape(re.sub(r'<[^>]+>','',t)).strip() for t in re.findall(r'<td[^>]*>(.*?)</td>',tr,re.S)]
        mark,no,name,sex,votes,pct,party=tds
        rows.append(dict(no=int(no),name=name,sex=sex,votes=int(votes.replace(',','')),pct=float(pct),party=party,elected=mark=='◎'))
    return dict(title=title,seats=seats,reported=sub,data_time=ts,rows=rows)
dist=parse(RAW+'t4_district1.html')
stations=[]
for sid,v in STATIONS.items():
    p=parse(RAW+f'st_{sid}.html')
    stations.append(dict(station_id=sid,village=v,reported=p['reported'],data_time=p['data_time'],votes={r['no']:r['votes'] for r in p['rows']}))
cands=[dict(no=r['no'],name=r['name'],sex=r['sex'],party=r['party'],elected=r['elected'],total_votes=r['votes'],total_pct=r['pct']) for r in dist['rows']]
# validate
bad=[]
for c in cands:
    s=sum(st['votes'][c['no']] for st in stations)
    if s!=c['total_votes']: bad.append((c['name'],s,c['total_votes']))
villages={}
for st in stations:
    v=villages.setdefault(st['village'],{'stations':[],'votes':{}})
    v['stations'].append(st['station_id'])
    for no,n in st['votes'].items(): v['votes'][no]=v['votes'].get(no,0)+n
out=dict(source='https://vote.cec.gov.tw/2026-local/zh-TW/indexP.html',election=dist['title'].replace(' 候選人得票數',''),seats=dist['seats'],reported=dist['reported'],data_time=dist['data_time'],candidates=cands,stations=stations,villages=villages)
json.dump(out,open(OUT,'w',encoding='utf8'),ensure_ascii=False,indent=1)
print('mismatch:',bad); print(out['election'],out['reported'],out['data_time'])
for c in cands: print(c['no'],c['name'],c['party'],c['total_votes'],'◎' if c['elected'] else '')
for k,v in villages.items(): print(k,v['stations'],sum(v['votes'].values()))
