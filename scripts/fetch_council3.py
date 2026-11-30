import json, os, time, urllib.request
ROOT='/Users/wadelin/Github/2026_ElectionAnalysis/'
RAW=ROOT+'raw/council3/'; os.makedirs(RAW,exist_ok=True)
B='https://vote.cec.gov.tw/2026-local/zh-TW/'
def get(url,path):
    if os.path.exists(path): return open(path,encoding='utf8').read()
    for i in range(3):
        try:
            t=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read().decode('utf8')
            open(path,'w',encoding='utf8').write(t); time.sleep(0.08); return t
        except Exception as e:
            err=e; time.sleep(1)
    raise err
tree=json.load(open(ROOT+'raw/tree.json'))
TOWNS=["fd00","pd00","qd00","rd00","sd00","td00","Gd00","Hd00","Id00"]
dist=get(B+'T1/10013030000000000.html',RAW+'district.html')
ps=[]; town_of={}
for t in TOWNS:
    tc=tree[t][1]
    get(B+f'T1/100130{3}{tc}0000000.html'.replace('1001303','10013'+'03'),RAW+f'town_{tc}.html')
    j=json.loads(get(B+f'T1/10013'+'03'+tc+'0000000_PS.json',RAW+f'town_{tc}_PS.json'))
    for x in j: town_of[x]=tc
    ps+=j
print('district stations',len(ps))
# village -> stations
vmap={}  # station -> (town,village)
for t in TOWNS:
    tv=tree[t]; tcode,tname=tv[1],tv[2]
    for vk in tv[4]:
        vv=tree[vk]; vcode,vname=vv[1],vv[2]
        code=f'10013{"00"}{tcode}{vcode}0000'
        j=json.loads(get(B+f'TV/{code}_PS.json',RAW+f'vps_{tcode}_{vcode}.json'))
        for s in j: vmap[s]=dict(town=tname,village=vname,tcode=tcode,vcode=vcode)
print('mapped stations',len(vmap))
missing=[s for s in ps if s not in vmap]; extra=[s for s in vmap if s not in ps]
print('missing',missing,'extra',len(extra))
json.dump(vmap,open(RAW+'station_village.json','w',encoding='utf8'),ensure_ascii=False)
for s in ps:
    tc=town_of[s]
    get(B+f'T1/10013'+'03'+tc+'000'+s.zfill(4)+'.html',RAW+f'st_{s}.html')
print('done')
