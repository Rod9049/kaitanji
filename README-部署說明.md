# 探吉財經 kaitanji.com 正式網站模板 v2（新版同步版）

分頁：總覽／探吉晨報／探吉晚報／庫存水位／技術分析／產業分析／重大新聞／月曆／站內報告。
首屏導覽列下直接顯示六張核心行情卡（加權、櫃買、台指期夜盤、費半 SOX、台積電 ADR、景氣燈號）與總覽重點條列；
首頁今日總覽重點右上角有「複製今日重點」與 LINE 分享，總覽含社群精華圖卡區塊（07:45／19:00 今日重點3條＋核心行情＋可複製貼文）；「站內報告」在站內以表格閱讀最新速報／晚報／晨報／完整版，每篇頂部附「下載 PDF 備份」，不直接跳 Drive。來源以注1、注2…連到頁面最下方出處清單；每章一張主表、細部折疊展開；圖表為採樣點直線連接的點線折線圖（日／週／月切換）。

## 檔案結構
- `index.html`：首頁（首屏已預渲染，分頁點了才 fetch JSON）
- `data/`：overview／morning／full／inventory／technical／industry／news／calendar／reports 共 9 個 JSON
- `about.html`、`privacy.html`、`disclaimer.html`：合規頁
- `build.py`：SSG 腳本（預渲染首屏、更新 meta／sitemap／robots）
- `manifest.webmanifest`、`sw.js`、`icons/`：PWA（sw.js 快取版本更新時須遞增）
- `sitemap.xml`、`robots.txt`

## 上傳更新（重要）
zip 內檔案已放在根目錄（index.html、sw.js、data/…、icons/…），**不要把整個資料夾上傳**。
解壓後把全部內容拖曳到 GitHub repo 根目錄覆蓋同名檔案即可；data 資料夾內的 JSON 一併覆蓋。

## 每日更新流程（07:30 晨報／18:30 晚報）
1. 更新對應 `data/*.json`（含 inventory／technical／industry；news.json 新事件加最前面、由新到舊）。
2. 跑 `python3 build.py https://kaitanji.com` 預渲染首屏。
3. 遞增 `sw.js` 快取版本號後，再上傳覆蓋。

## 注意
- 本機直接雙擊 index.html 時 fetch 會被瀏覽器擋，請用 `python3 -m http.server` 或部署後開啟。
- 行情為盤後／延遲資料並標日期；內容為資訊整理，不構成投資建議。
- 廣告版位預留但隱藏，正式開啟時再與內容分開標示。
