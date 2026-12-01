"""下載 六鄉鎮 鄉鎮長選舉（鄉鎮頁 + 各投開票所）。"""
import json, os, time, urllib.request
ROOT='/Users/wadelin/Github/2026_ElectionAnalysis/'
RAW=ROOT+'raw/township/'; os.makedirs(RAW,exist_ok=True)
B='https://vote.cec.gov.tw/2026-local/zh-TW/'
def get(url,path):
    err=None
    for i in range(3):
        try:
            t=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read().decode('utf8')
            open(path,'w',encoding='utf8').write(t); time.sleep(0.08); return t
        except Exception as e: err=e; time.sleep(1)
    raise RuntimeError(f'{url}: {err}')
for tc in ['020','120','130','140','150','160']:
    get(B+f'TD/10013{"00"}{tc}0000000.html',RAW+f'tm_{tc}.html')
    ps=json.loads(get(B+f'TD/10013{"00"}{tc}0000000_PS.json',RAW+f'tm_{tc}_PS.json'))
    for s in ps: get(B+f'TD/10013{"00"}{tc}000{s.zfill(4)}.html',RAW+f'tmst_{tc}_{s}.html')
    print(tc,len(ps),'stations',flush=True)
