import json, os, re, html as H
from datetime import datetime
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

SRC = str(ROOT / "data.json")
OUT = str(ROOT / "public")
BASE = os.environ.get("BASE_URL", "https://coxxa.github.io/ai-price").rstrip("/")
d = json.load(open(SRC, encoding="utf-8"))
fetched = d.get("fetched_at_beijing", "")
os.makedirs(OUT, exist_ok=True)
os.makedirs(f"{OUT}/product", exist_ok=True)

CATS = [
    ("全部", lambda p: True),
    ("ChatGPT", lambda p: p["product"].startswith("GPT") or p["product"] in ("Sora",)),
    ("Claude", lambda p: p["product"].startswith("Claude")),
    ("Gemini", lambda p: p["product"].startswith("Gemini")),
    ("Grok", lambda p: p["product"].startswith("Grok") or p["product"] == "SuperGrok Heavy"),
    ("编程", lambda p: p["product"] in ("Cursor", "Kiro", "Windsurf", "Copilot", "Muse", "Codex")),
    ("邮箱接码", lambda p: p["product"] in ("Gmail", "Outlook", "iCloud 邮箱", "接码", "Apple ID", "Telegram", "X", "TikTok")),
    ("其他", lambda p: p["product"] in ("中转站", "KYC", "虚拟卡", "PayPal", "X Premium", "Perplexity", "DeepSeek", "Kimi", "MiniMax", "Seedance / 即梦", "Kling 可灵", "Runway", "Midjourney", "Suno", "Canva", "Notion", "YouTube", "Netflix", "Spotify", "Sora")),
]
def cat_of(p):
    for name, fn in CATS[1:]:
        if fn(p):
            return name
    return "其他"

def esc(s): return H.escape(str(s), quote=True)
def money(v):
    if v is None: return "—"
    return f"¥{v:.2f}".rstrip("0").rstrip(".") if isinstance(v, float) else f"¥{v}"
def live(p):
    return p.get("lowest_cny_live", p.get("lowest_cny"))
def shops(p):
    return p.get("shops_live", p.get("shops"))
def offers_n(p):
    return p.get("in_stock_live", p.get("in_stock_offers"))

CSS = """
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;margin:0;color:#1a1a1a;background:#f6f7f9}
a{color:#2563eb;text-decoration:none} a:hover{text-decoration:underline}
header{background:#111827;color:#fff;padding:28px 16px} header h1{margin:0;font-size:26px} header p{margin:8px 0 0;color:#d1d5db}
.wrap{max-width:1080px;margin:0 auto;padding:0 16px}
.stats{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0}
.stat{background:#fff;border:1px solid #e5e7eb;border-radius:10px;padding:12px 16px;flex:1;min-width:140px}
.stat b{font-size:22px;display:block}.stat span{color:#6b7280;font-size:13px}
.toolbar{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0 16px}
.toolbar input{flex:1;min-width:200px;padding:10px 12px;border:1px solid #d1d5db;border-radius:8px;font-size:15px}
.chip{padding:8px 14px;border:1px solid #d1d5db;border-radius:999px;background:#fff;cursor:pointer;font-size:14px}
.chip.on{background:#111827;color:#fff;border-color:#111827}
table{width:100%;border-collapse:collapse;background:#fff}
th,td{padding:10px 12px;border-bottom:1px solid #e5e7eb;text-align:left;font-size:14px;vertical-align:top}
th{color:#6b7280;font-weight:600;background:#f9fafb}
.price{font-weight:700;font-size:16px;color:#dc2626}
.badge{display:inline-block;padding:1px 8px;border-radius:999px;font-size:12px;background:#eef2ff;color:#3730a3}
.badge.warn{background:#fef3c7;color:#92400e}
.btn{display:inline-block;padding:6px 12px;border-radius:8px;background:#2563eb;color:#fff;font-size:13px;white-space:nowrap}
.btn:hover{text-decoration:none;background:#1d4ed8}
.btn.ghost{background:#fff;color:#2563eb;border:1px solid #bfdbfe}
footer{color:#6b7280;font-size:13px;padding:28px 16px 40px;line-height:1.7}
.note{background:#fffbeb;border:1px solid #fde68a;border-radius:10px;padding:12px 14px;margin:16px 0;font-size:14px;line-height:1.7}
h2{margin:24px 0 8px}
"""

def page_shell(title, desc, canonical, body, ld=None):
    ld_tag = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
{ld_tag}
<style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>"""

products = sorted(d["products"], key=lambda p: (live(p) is None, live(p)))
total_shops = 1991
total_instock = sum(offers_n(p) or 0 for p in products)

# ---------- index ----------
rows = ""
for p in products:
    s = p.get("summary") or {}
    rows += (f'<tr data-cat="{esc(cat_of(p))}" data-name="{esc(p["product"].lower())}">'
             f'<td><a href="product/{p["slug"]}.html"><b>{esc(p["product"])}</b></a><br><span style="color:#6b7280;font-size:12px">{esc(cat_of(p))}</span></td>'
             f'<td class="price">{money(live(p))}</td>'
             f'<td>{shops(p)} 家</td><td>{offers_n(p)} 条</td>'
             f'<td>中位数 {money(s.get("median"))}</td>'
             f'<td><a class="btn" href="product/{p["slug"]}.html">比价</a></td></tr>')
chips = "".join(f'<button class="chip{" on" if n=="全部" else ""}" data-f="{esc(n)}">{esc(n)}</button>' for n, _ in CATS)
index_body = f"""<header><div class="wrap"><h1>AI 聚合实时比价</h1>
<p>ChatGPT、Claude、Gemini、Grok、Cursor 等 AI 会员与账号的卡网比价：只比价，不卖货。数据每小时更新，点“去购买”直达原店铺。</p></div></header>
<div class="wrap">
<div class="stats">
<div class="stat"><b>{len(products)}</b><span>标准商品</span></div>
<div class="stat"><b>{total_shops}</b><span>覆盖店铺</span></div>
<div class="stat"><b>{total_instock:,}</b><span>有货报价</span></div>
<div class="stat"><b style="font-size:16px">{esc(fetched)}</b><span>数据更新（北京时间）</span></div>
</div>
<div class="note">⚠️ 卡网成品号、代充价格远低于官方价是常态，但要分清成品号 / 代充 / 卡密 / 车位，并看质保与店铺运营时长。价格远低于中位数的请先看商品说明再买，最终价格以商家页面为准。</div>
<div class="toolbar"><input id="q" placeholder="搜索商品，例如 Claude Pro、Gemini、接码…" oninput="filterTable()"><a class="chip" href="official.html">官方订阅对比 →</a></div>
<div class="toolbar" id="cats">{chips}</div>
<table><thead><tr><th>商品</th><th>有货最低价</th><th>店铺</th><th>有货报价</th><th>参考</th><th></th></tr></thead>
<tbody id="tbody">{rows}</tbody></table>
<p style="color:#6b7280;font-size:13px">点击商品查看前 50 家最便宜店铺的报价表与交付方式。</p>
</div>
<footer><div class="wrap">数据来源：<a href="https://aiprice.club/">AI价网（aiprice.club）</a> 开放数据，CC BY 4.0（转载请注明来源）。本站只做比价与导航，不销售商品、不参与交易，最终价格以商家页面为准。<br>本站每小时更新卡网价格与库存；官方订阅价每日更新。</div></footer>
<script>
function filterTable(){{
  const q=document.getElementById('q').value.toLowerCase();
  const f=document.querySelector('.chip.on').dataset.f;
  document.querySelectorAll('#tbody tr').forEach(tr=>{{
    const okQ=!q||tr.dataset.name.includes(q);
    const okF=f==='全部'||tr.dataset.cat===f;
    tr.style.display=(okQ&&okF)?'':'none';
  }});
}}
document.querySelectorAll('#cats .chip').forEach(c=>c.onclick=()=>{{document.querySelectorAll('#cats .chip').forEach(x=>x.classList.remove('on'));c.classList.add('on');filterTable();}});
</script>"""
ld_index = {"@context": "https://schema.org", "@type": "ItemList",
            "name": "AI 会员订阅比价", "itemListElement": [
                {"@type": "ListItem", "position": i+1, "item": {"@type": "Product", "name": p["product"],
                 "url": f"{BASE}/product/{p['slug']}.html",
                 "offers": {"@type": "AggregateOffer", "priceCurrency": "CNY", "lowPrice": live(p)}}} for i, p in enumerate(products)]}
open(f"{OUT}/index.html", "w", encoding="utf-8").write(page_shell(
    "AI 聚合实时比价 - ChatGPT、Claude、Gemini、Grok 最低价",
    f"AI 会员订阅卡网比价：GPT Plus 最低 {money(live([p for p in products if p['product']=='GPT Plus'][0]))}，Claude Pro {money(live([p for p in products if p['product']=='Claude Pro'][0]))}，覆盖 {total_shops} 家店铺。只比价，不卖货。",
    f"{BASE}/", index_body, ld_index))

# ---------- product pages ----------
official = {o["plan"]: o for o in d.get("official", [])}
OFFICIAL_MATCH = {"GPT Plus": "GPT Plus", "GPT Go": "GPT Go", "GPT Pro 100": "GPT Pro 100 (GPT Pro 5x)",
                  "GPT Pro 200": "GPT Pro 200 (GPT Pro 20x)", "GPT Pro 500": "GPT Pro 500",
                  "Claude Pro": "Claude Pro", "Claude Max 5x": "Claude Max 5x (Max $100)",
                  "Claude Max 20x": "Claude Max 20x (Ultra)", "Gemini Plus": "Gemini Plus",
                  "Gemini Pro": "Gemini Pro", "Gemini Ultra 5x": "Gemini Ultra 5x",
                  "Gemini Ultra 20x": "Gemini Ultra 20x", "Grok Plus": "Grok Plus",
                  "Grok Premium": "Grok Premium (SuperGrok)", "Grok Super": "Grok Super",
                  "Grok Ultra": "Grok Ultra", "SuperGrok Heavy": "SuperGrok Heavy"}
for p in products:
    s = p.get("summary") or {}
    off = official.get(OFFICIAL_MATCH.get(p["product"], ""), None)
    off_html = ""
    if off:
        off_html = (f'<div class="stat"><b>{money(off.get("cheapest_cny"))}</b><span>官方最便宜地区：{esc(off.get("cheapest_region",""))}</span></div>'
                    f'<div class="stat"><b style="font-size:16px">{esc(off.get("us_price",""))}</b><span>美区官方价（{off.get("regions")} 个地区）</span></div>')
    # delivery breakdown from offers
    from collections import defaultdict
    by_del = defaultdict(list)
    for o in p.get("top_offers", []):
        by_del[o.get("delivery") or "其他"].append(o["price"])
    del_html = "".join(f'<span class="badge">{esc(k)}最低 {money(min(v))}</span> ' for k, v in sorted(by_del.items()) if v and v[0] is not None)
    trs = ""
    for o in p.get("top_offers", []):
        buy = o.get("buy_url") or o.get("shop_url") or p["url"]
        shop_link = o.get("shop_url") or p["url"]
        stock = f"库存 {o['stock']}" if o.get("stock") is not None else "有货"
        partner = ' <span class="badge warn">官方合作</span>' if o.get("partner") else ""
        trs += (f'<tr><td><b>{esc(o["shop"])}</b>{partner}<br><span style="color:#6b7280;font-size:12px">{esc(o.get("platform","")) if o.get("platform") else ""}</span></td>'
                f'<td>{esc(o["title"])}<br><span class="badge">{esc(o.get("delivery") or "—")}</span> '
                f'<span class="badge">质保 {esc(o.get("warranty") or "—")}</span></td>'
                f'<td class="price">{money(o["price"])}</td><td>{stock}</td>'
                f'<td><a class="btn" href="{esc(buy)}" target="_blank" rel="noopener noreferrer sponsored">去购买</a> '
                f'<a class="btn ghost" href="{esc(shop_link)}" target="_blank" rel="noopener">店铺页</a></td></tr>')
    body = f"""<header><div class="wrap"><p><a href="../index.html" style="color:#d1d5db">← 全部商品</a></p>
<h1>{esc(p["product"])} 价格对比</h1>
<p>有货最低 {money(live(p))} · {shops(p)} 家店铺 · {offers_n(p)} 条有货报价 · 数据更新 {esc(p.get("md_updated") or fetched)}</p></div></header>
<div class="wrap">
<div class="stats">
<div class="stat"><b>{money(live(p))}</b><span>有货最低价（{esc((s.get("lowest_shop") or ""))}）</span></div>
<div class="stat"><b>{money(s.get("median"))}</b><span>有货店铺最低价中位数</span></div>
<div class="stat"><b>{s.get("offers_total") or offers_n(p)}</b><span>总报价条数</span></div>
{off_html}</div>
<p>{del_html}</p>
<div class="note">选购提示：成品号是卖一个开好会员的新账号；代充、卡密是充到你自己的账号上。价格远低于中位数 {money(s.get("median"))} 的要警惕，先看质保天数和店铺运营时长。</div>
<h2>有货最便宜的店铺（前 {len(p.get("top_offers", []))} 家）</h2>
<table><thead><tr><th>店铺</th><th>商品 / 交付方式</th><th>价格</th><th>库存</th><th></th></tr></thead><tbody>{trs}</tbody></table>
<p><a href="{esc(p["url"])}" target="_blank" rel="noopener">在 AI价网查看全部 {shops(p)} 家店铺 →</a></p>
</div>
<footer><div class="wrap">数据来源：<a href="https://aiprice.club/">AI价网（aiprice.club）</a> 开放数据，CC BY 4.0。本站只做比价与导航，不销售商品、不参与交易，最终价格以商家页面为准。</div></footer>"""
    ld = {"@context": "https://schema.org", "@type": "Product", "name": p["product"],
          "url": f"{BASE}/product/{p['slug']}.html",
          "offers": {"@type": "AggregateOffer", "priceCurrency": "CNY", "lowPrice": live(p),
                     "offerCount": offers_n(p)}}
    open(f"{OUT}/product/{p['slug']}.html", "w", encoding="utf-8").write(page_shell(
        f"{p['product']}多少钱？卡网最低 {money(live(p))}，{shops(p)} 家店铺比价",
        f"{p['product']}卡网有货最低 {money(live(p))}，{shops(p)} 家店铺、{offers_n(p)} 条报价，中位数 {money(s.get('median'))}。只比价，不卖货。",
        f"{BASE}/product/{p['slug']}.html", body, ld))

# ---------- official page ----------
orows = ""
for o in d.get("official", []):
    k = next((k for k, v in OFFICIAL_MATCH.items() if v == o["plan"]), o["plan"])
    m = [p for p in products if p["product"] == k]
    kw = money(live(m[0])) if m else "—"
    orows += (f'<tr><td><b>{esc(o["plan"])}</b></td><td>{esc(o["us_price"])}</td>'
              f'<td>{esc(o["cheapest_region"])}（约 {money(o.get("cheapest_cny"))}）</td>'
              f'<td>{o["regions"]} 个地区</td><td class="price">{kw}</td></tr>')
obody = f"""<header><div class="wrap"><p><a href="index.html" style="color:#d1d5db">← 全部商品</a></p>
<h1>官方订阅价格对比</h1><p>各套餐美区官方价 vs 最便宜地区价，并对照卡网有货最低价。数据更新 {esc(fetched)}</p></div></header>
<div class="wrap"><table><thead><tr><th>套餐</th><th>美区官方价</th><th>最便宜地区</th><th>地区数</th><th>卡网最低</th></tr></thead><tbody>{orows}</tbody></table></div>
<footer><div class="wrap">数据来源：<a href="https://aiprice.club/">AI价网（aiprice.club）</a> 开放数据，CC BY 4.0。官方价按当日汇率折算人民币，仅供参考。</div></footer>"""
open(f"{OUT}/official.html", "w", encoding="utf-8").write(page_shell(
    "官方订阅哪个地区最便宜 - ChatGPT、Claude、Gemini、Grok",
    "ChatGPT Plus、Claude Pro、Gemini Pro 等官方订阅在 200 多个国家和地区的官网与 App Store 价格对比。",
    f"{BASE}/official.html", obody))

# ---------- sitemap / robots / data ----------
urls = [f"{BASE}/", f"{BASE}/official.html"] + [f"{BASE}/product/{p['slug']}.html" for p in products]
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
for u in urls:
    sm += f"  <url><loc>{u}</loc><changefreq>hourly</changefreq></url>\n"
sm += "</urlset>\n"
open(f"{OUT}/sitemap.xml", "w", encoding="utf-8").write(sm)
open(f"{OUT}/robots.txt", "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
import shutil
shutil.copy(SRC, f"{OUT}/data.json")
print("pages:", 2 + len(products), "| files in public:", sorted(os.listdir(OUT))[:8], "...")
print("product pages:", len(os.listdir(f'{OUT}/product')))
print("sitemap urls:", len(urls))
