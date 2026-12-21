#!/usr/bin/env python3
"""SSG：讀 data/overview.json，預渲染首屏六張核心行情卡＋總覽重點條列進 index.html，
並更新 meta description、sitemap.xml、robots.txt。
用法：python3 build.py [網域]，例：python3 build.py https://kaitanji.com
每日更新：改 data/*.json（overview/morning/full/inventory/technical/industry/news/calendar/reports）
→ 跑本腳本 → 上傳覆蓋。"""
import json, re, sys
from urllib.parse import quote
from pathlib import Path
from datetime import date

BASE = Path(__file__).resolve().parent
DOMAIN = (sys.argv[1] if len(sys.argv) > 1 else "https://kaitanji.com").rstrip("/")
ov = json.loads((BASE / "data/overview.json").read_text(encoding="utf-8"))
bc = ov["businessCycle"]
def find(k): return next(q for q in ov["quotes"] if q["name"].startswith(k))
core = [find("加權指數"), find("櫃買指數"), find("台指期夜盤"), find("費半"), find("台積電 ADR")]
def card(name, value, change, meta):
    cls = "down" if str(change).startswith("-") else "up"
    return (f'<div class="quote is-{cls}"><div class="q-name">{name}</div>'
            f'<div class="q-value">{value}</div><span class="q-change {cls}">{change}</span>'
            f'<div class="q-meta">{meta}</div></div>')
cards = "".join(card(q["name"], q["value"], q["change"], f'{q["date"]}<br>{q["source"]}') for q in core)
cards += card("景氣燈號", f'{bc["score"]} 分・{bc["light"]}',
              f'領先 {bc["leading"]}、同時 {bc["coincident"]}', f'{bc["month"]}<br>{bc["source"]}')
bullets = "".join(f"<li><strong>{h['label']}</strong>{h['text']}</li>" for h in ov.get("highlights", [])) or f"<li><strong>【盤勢重點】</strong>{ov['theme']}</li>"
share_pts = "\n".join(f"{i+1}. {h['label']}{h['text']}" for i, h in enumerate(ov.get("highlights", [])[:3]))
share_text = (f"探吉財經今日重點（{ov['updatedAt']} 更新，行情為盤後／延遲資料）\n{share_pts}\n"
              "https://kaitanji.com/\n來源：探吉財經 kaitanji.com\n本內容為資訊整理，不構成投資建議。")
line_url = "https://line.me/R/msg/text/?" + quote(share_text)
ssg = f"""<!-- SSG:START build.py 依 data/overview.json 預渲染首屏六張核心行情卡與今日總覽重點 -->
<div class="quotes core" style="margin-bottom:16px">{cards}</div>
<section class="card hero-card" aria-label="今日總覽重點">
<div class="hero-head"><h2><span class="tag">今日總覽重點</span></h2>
<div class="share-row"><button type="button" class="btn primary" onclick="copyToday(this)">複製今日重點</button><a class="btn line" href="{line_url}" target="_blank" rel="noopener">LINE 分享</a></div></div>
<p class="hero-meta">{ov['updatedAt']} 更新，行情為盤後／延遲資料</p>
<p class="hero-meta">探吉財經每日整理台股財經新聞與理財資訊：加權指數、法人籌碼、景氣燈號、美股 ADR、庫存水位、技術分析與產業分析。</p>
<ul>{bullets}</ul>
</section>
<!-- SSG:END -->"""
html = (BASE / "index.html").read_text(encoding="utf-8")
# 跑馬燈：重大國內外新聞焦點（news.json 新到舊前6則＋總覽頭條），點擊跳重大新聞分頁
try:
    _news = json.loads((BASE / "data/news.json").read_text(encoding="utf-8"))
    _items = [s["heading"] for s in _news.get("sections", [])[:6]]
except Exception:
    _items = []
_items += ["【" + h["title"] + "】" for h in ov.get("headlines", [])[:2]]
import html as _html
_track = "".join(f'<span class="ticker-item">{_html.escape(t)}</span>' for t in _items)
_ticker = ('<div class="ticker" role="button" tabindex="0" aria-label="重大國內外新聞焦點，點擊查看重大新聞" '
           'onclick="loadTab(\'news\')" onkeydown="if(event.key===\'Enter\')loadTab(\'news\')">'
           f'<span class="ticker-label">重大焦點</span><div class="ticker-view"><div class="ticker-track" id="tickerTrack">{_track}{_track}</div></div></div>')
html = re.sub(r'<div class="ticker".*?</div></div></div>', _ticker, html, count=1, flags=re.S)
html = re.sub(r"<!-- SSG:START.*?<!-- SSG:END -->", ssg, html, flags=re.S)
desc = (f"探吉財經（Kaitanji）是每日更新的財經理財新聞整理站：加權指數 {core[0]['date']} {core[0]['value']} 點（{core[0]['change']}），"
        f"景氣燈號（{bc['month']}）{bc['score']} 分{bc['light']}。探吉晨報 07:30、探吉晚報 18:30 整理台股盤勢、法人籌碼與美股 ADR，"
        "資料標出處與日期，行情為盤後／延遲資料。")
html = re.sub(r'<meta name="description" content="[^"]*">',
              f'<meta name="description" content="{desc}">', html)
html = html.replace("https://kaitanji.com", DOMAIN)
(BASE / "index.html").write_text(html, encoding="utf-8")
pages = ["", "about.html", "privacy.html", "disclaimer.html"]  # 分頁錨點(#)不入 sitemap：Google 忽略 fragment，改靠頁尾內部連結
today = date.today().isoformat()
sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p in pages:
    freq = "hourly" if p == "" else "daily"
    pri = "1.0" if p == "" else "0.5"
    sitemap.append(f"  <url><loc>{DOMAIN}/{p}</loc><lastmod>{today}</lastmod><changefreq>{freq}</changefreq><priority>{pri}</priority></url>")
sitemap.append("</urlset>")
(BASE / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
(BASE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
print(f"build 完成：網域 {DOMAIN}，總覽更新時間 {ov['updatedAt']}")
