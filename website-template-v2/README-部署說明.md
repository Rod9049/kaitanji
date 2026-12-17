# 台股與全球市場儀表板 正式網站模板 v2

改善重點：資料抽離 `data/*.json` 分檔非同步載入、SEO meta／Open Graph／canonical／JSON-LD、SSG 首屏預渲染、AdSense 合規頁（about／privacy／disclaimer）、sourceUrl 代號修正（SOX=%5ESOX、TSM、VIX=%5EVIX、TNX=%5ETNX）、雙系列圖基期=100 標準化、廣告版位固定高度避免 CLS。

## 檔案結構
- `index.html`：首頁（總覽重點已預渲染，爬蟲可讀；分頁點了才 fetch JSON）
- `data/overview.json`、`morning.json`、`full.json`、`news.json`、`calendar.json`、`reports.json`
- `about.html`、`privacy.html`、`disclaimer.html`：AdSense 合規頁
- `build.py`：SSG 腳本（預渲染總覽、更新 meta／sitemap／robots）
- `sitemap.xml`、`robots.txt`

## 部署（Cloudflare Pages）
1. 把整個資料夾推上 GitHub repo。
2. Cloudflare Pages → Create → Connect to Git → 選 repo，Build command 留空、Output directory 填 `/`（或資料夾本身）。
3. 綁自訂網域，Cloudflare 自動配 HTTPS。
4. **改網域**：跑 `python3 build.py https://你的網域`，會同步改 canonical／OG／JSON-LD／sitemap／robots；再把 `og-image.png`（1200×630）放進根目錄。
5. Google Search Console 提交 `sitemap.xml`。

## 每日更新流程（07:30／21:30）
1. 更新對應 `data/*.json`（早報改 morning＋overview，完整版改 full＋overview＋calendar＋reports）。
2. 跑 `python3 build.py https://你的網域`。
3. `git commit && git push`，Cloudflare Pages 自動部署。

## AdSense 申請前檢查清單
- [ ] 自訂網域已上線、HTTPS 正常
- [ ] about／privacy／disclaimer 三頁可從 footer 點開，內容已改成自己的（聯絡信箱、實際分析工具）
- [ ] 內容量足夠且為原創整理（建議累積數週每日報告、每頁有實質文字）
- [ ] 無侵權圖片／全文轉載新聞；數據標出處
- [ ] 廣告碼貼進 index.html 的 `.ad-top`（90px）與 `.ad-side`（250px）容器，不要拿掉固定高度
- [ ] privacy 頁已含 Cookie／AdSense 說明；歐盟流量另需同意管理（CMP）

## 注意
- 本機直接雙擊 index.html 時 fetch 會被瀏覽器擋，請用 `python3 -m http.server` 或部署後開啟。
- 範例數據為 2026-12-16／17 真實值與佔位說明，上線前換成當日資料；「見早報」欄位請填實際數值。
- 台股即時行情公開散布可能涉及交易所授權，盤後／延遲資料較安全；付費投資建議涉及投顧法規。

## PWA（加到主畫面＋推播）
- 已內建 manifest.webmanifest、sw.js、icons/（探吉圖示，可自行替換）。
- 使用者用手機瀏覽器開啟網站 →「加入主畫面」，即以 App 形式開啟；iPhone 需 iOS 16.4 以上。
- 推播通知：後端需產生 VAPID 金鑰對，前端 enablePush(公鑰) 取得訂閱資訊存回後端；各時段更新與重大事件時，後端對訂閱者發送 push（標題/內容/連結），手機即跳出通知。
- service worker 策略：外殼快取、data/*.json 網路優先（確保看到最新資料，離線時顯示最後快取）。
