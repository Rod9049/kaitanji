#!/usr/bin/env python3
"""SSG 範例：讀 data/overview.json，把總覽重點預渲染進 index.html 的 SSG 標記區，
並更新 meta description、sitemap.xml、robots.txt。
用法：python3 build.py [你的網域]，例：python3 build.py https://example.com.tw
每日更新流程：改 data/*.json → 跑本腳本 → push GitHub（Cloudflare Pages 自動部署）。"""
import json, re, sys
from pathlib import Path
from datetime import date

BASE = Path(__file__).resolve().parent
DOMAIN = (sys.argv[1] if len(sys.argv) > 1 else "https://example.com.tw").rstrip("/")

overview = json.loads((BASE / "data/overview.json").read_text(encoding="utf-8"))
tw = next((q for q in overview["quotes"] if "加權" in q["name"]), overview["quotes"][0])
bc = overview["businessCycle"]
summary = (
    f"加權指數 {tw['date']} {tw['value']} 點（{tw['change']}）。"
    f"景氣燈號（{bc['month']}）{bc['score']} 分{bc['light']}，領先 {bc['leading']}、同時 {bc['coincident']}。"
    f"{overview['theme']}"
)
ssg = (
    "<!-- SSG:START build.py 會把 data/overview.json 的總覽重點預渲染到這區，Google 爬蟲不跑 JS 也讀得到 -->\n"
    f"<section aria-label=\"今日總覽重點\">\n<h2>今日總覽重點（{overview['updatedAt']} 更新）</h2>\n"
    f"<p>{summary} 台積電 ADR 與美股連動、庫存與 backlog、估值專欄見全球早報與完整版分頁。"
    f"資料出處：{tw['source']}、{bc['source']}，日期與口徑標示於各表。</p>\n</section>\n<!-- SSG:END -->"
)

html = (BASE / "index.html").read_text(encoding="utf-8")
html = re.sub(r"<!-- SSG:START.*?<!-- SSG:END -->", ssg, html, flags=re.S)
desc = f"台股與全球市場每日整理：{summary}07:30早報與21:30完整版更新，資料標出處與日期。"
html = re.sub(r'<meta name="description" content="[^"]*">',
              f'<meta name="description" content="{desc}">', html)
html = html.replace("https://example.com.tw", DOMAIN)
(BASE / "index.html").write_text(html, encoding="utf-8")

pages = ["", "about.html", "privacy.html", "disclaimer.html"]
today = date.today().isoformat()
sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for p in pages:
    sitemap.append(f"  <url><loc>{DOMAIN}/{p}</loc><lastmod>{today}</lastmod></url>")
sitemap.append("</urlset>")
(BASE / "sitemap.xml").write_text("\n".join(sitemap) + "\n", encoding="utf-8")
(BASE / "robots.txt").write_text(
    f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n", encoding="utf-8")
print(f"build 完成：網域 {DOMAIN}，總覽更新時間 {overview['updatedAt']}")
