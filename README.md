# 2026 屏東縣選舉 3D 得票視覺化

以中選會（https://vote.cec.gov.tw/2026-local/zh-TW/indexP.html）開票資料，精細到「村」的 3D 得票圖（Three.js）。

- `index.html`：萬巒鄉 鄉民代表 第1選舉區（5 村、8 位候選人）
- `council3.html`：屏東縣議員 第3選舉區（9 鄉鎮、114 村、14 位候選人）
- `township.html`：潮州鎮、萬巒、內埔、竹田、新埤、枋寮六鄉鎮（95 村里）的鄉鎮長、村里長與鄉鎮市民代表（19 個選區），可切換類型、選鄉鎮／選區
- `compare.html`：跨類型候選人比較——最多選 6 位（可混合縣議員、鄉鎮長、鄉鎮市民代表、村里長），每村並排長條顯示各自得票數／得票率
- `data/`：各投開票所／各村得票 JSON、村界 GeoJSON（taiwan-atlas，2021 版）
- `scripts/`：下載與解析腳本（`fetch_council3.py`、`parse_council3.py`、`fetch_township.py`、`fetch_tmayor.py`、`parse_township.py`、`parse_cec.py`）

每村一根圓柱，整根為 100%，各段為候選人村內得票率；可多選候選人、切換得票數／得票率。

## 開啟方式

```bash
python3 -m http.server 8765
# 瀏覽 http://localhost:8765/ 與 http://localhost:8765/council3.html
```

資料時間：縣議員與萬巒鄉第1選區為 2026-11-29 00:21；六鄉鎮村里長與鄉民代表為 2026-12-01 18:05（票數與先前一致）。村里長各村候選人不同，故顏色依得票名次；無對手的村標示「無對手」。投開票所對應到村，是以「村里長」頁面各村的投開票所清單建立。
