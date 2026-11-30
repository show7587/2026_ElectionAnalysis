# 2026 屏東縣選舉 3D 得票視覺化

以中選會（https://vote.cec.gov.tw/2026-local/zh-TW/indexP.html）開票資料，精細到「村」的 3D 得票圖（Three.js）。

- `index.html`：萬巒鄉 鄉民代表 第1選舉區（5 村、8 位候選人）
- `council3.html`：屏東縣議員 第3選舉區（9 鄉鎮、114 村、14 位候選人）
- `data/`：各投開票所／各村得票 JSON、村界 GeoJSON（taiwan-atlas，2021 版）
- `scripts/`：下載與解析腳本（`fetch_council3.py`、`parse_cec.py`、`parse_council3.py`）

每村一根圓柱，整根為 100%，各段為候選人村內得票率；可多選候選人、切換得票數／得票率。

## 開啟方式

```bash
python3 -m http.server 8765
# 瀏覽 http://localhost:8765/ 與 http://localhost:8765/council3.html
```

資料時間：2026-11-29 00:21。投開票所對應到村，是以「村里長」頁面各村的投開票所清單建立。
