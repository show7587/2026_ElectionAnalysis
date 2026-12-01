"""下載 潮州鎮/萬巒/內埔/竹田/新埤/枋寮 的 村里長 與 鄉鎮市民代表 資料（各選區、各投開票所）。"""
import json, os, time, urllib.request
ROOT='/Users/wadelin/Github/2026_ElectionAnalysis/'
RAW=ROOT+'raw/township/'; os.makedirs(RAW,exist_ok=True)
B='https://vote.cec.gov.tw/2026-local/zh-TW/'
def get(url,path,force=False):
    if os.path.exists(path) and not force: return open(path,encoding='utf8').read()
    err=None
    for i in range(3):
        try:
            t=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read().decode('utf8')
            open(path,'w',encoding='utf8').write(t); time.sleep(0.08); return t
        except Exception as e: err=e; time.sleep(1)
    raise RuntimeError(f'{url}: {err}')
tree=json.load(open(ROOT+'raw/tree.json'))
TOWNS=["fd00","pd00","qd00","rd00","sd00","td00"]
meta={}
for t in TOWNS:
    tc,tn=tree[t][1],tree[t][2]
    vill=[(tree[v][1],tree[v][2]) for v in tree[t][4]]
    dists=[tree[k][2] for k in tree[t][5][0]['mutations']['next']]
    meta[tc]=dict(name=tn,villages=vill,districts=dists)
    for vc,vn in vill:
        get(B+f'TV/10013{"00"}{tc}{vc}0000.html',RAW+f'tv_{tc}_{vc}.html',force=True)
    for dd in dists:
        get(B+f'T4/10013{dd}{tc}0000000.html',RAW+f'rep_{tc}_{dd}.html',force=True)
        ps=json.loads(get(B+f'T4/10013{dd}{tc}0000000_PS.json',RAW+f'rep_{tc}_{dd}_PS.json',force=True))
        for s in ps:
            get(B+f'T4/10013{dd}{tc}000{s.zfill(4)}.html',RAW+f'repst_{tc}_{dd}_{s}.html',force=True)
    print(tn,len(vill),'villages',dists,flush=True)
json.dump(meta,open(RAW+'meta.json','w',encoding='utf8'),ensure_ascii=False)
