import json, re, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent, html as htmlmod
from collections import defaultdict

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
def get(url, timeout=25):
    for attempt in range(3):
        r = subprocess.run(["curl","-sS","--compressed","-A",UA,"--max-time",str(timeout),url],
                           capture_output=True, text=True, timeout=timeout+10)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout
        time.sleep(1.5)
    raise RuntimeError(f"curl failed url={url}")

def strip_tags(s):
    s = re.sub(r"<[^>]+>", " ", s)
    return htmlmod.unescape(re.sub(r"\s+", " ", s)).strip()

def norm(s):
    return re.sub(r"\s+", "", (s or ""))

def parse_rows(h):
    rows = []
    for m in re.finditer(r"<tr>(.*?)</tr>", h, re.S):
        r = m.group(1)
        if "<th" in r:
            continue
        buy = re.search(r'class="cx-buy" href="([^"]+)"', r)
        shop = re.search(r'class="cx-shop-name" href="([^"]+)">([^<]+)</a>', r)
        if not buy or not shop:
            continue
        name_m = re.search(r'<span class="cx-name">(.*?)</span>', r, re.S)
        name_html = name_m.group(1) if name_m else ""
        terms = re.findall(r'<em class="cx-term[^"]*">([^<]+)</em>', name_html)
        title = strip_tags(re.sub(r'<em class="cx-term[^"]*">[^<]+</em>', '', name_html))
        price_m = re.search(r'class="cx-price">¥([\d.]+)', r)
        rows.append({"shop": shop.group(2).strip(), "title": title,
                     "delivery": terms[0] if terms else "",
                     "price": float(price_m.group(1)) if price_m else None,
                     "buy_url": buy.group(1)})
    return rows

d = json.load(open(str(ROOT / 'data.json')))
for p in d["products"]:
    missing = [o for o in p.get("top_offers", []) if "buy_url" not in o]
    if not missing:
        continue
    try:
        rows = parse_rows(get(f"https://aiprice.club/market/category/{p['slug']}"))
    except Exception as e:
        print(p["product"], "fetch fail", e); continue
    by_shop_title = defaultdict(list)
    by_shop_price = defaultdict(list)
    for row in rows:
        by_shop_title[(row["shop"], norm(row["title"]))].append(row)
        by_shop_price[(row["shop"], row["price"])].append(row)
    fixed = 0
    for off in missing:
        cands = by_shop_title.get((off["shop"], norm(off["title"]))) or by_shop_price.get((off["shop"], off["price"])) or []
        # title-substring fallback within same shop
        if not cands:
            same_shop = [r for r in rows if r["shop"] == off["shop"]]
            for r in same_shop:
                if norm(off["title"]) and (norm(off["title"])[:12] in norm(r["title"]) or norm(r["title"])[:12] in norm(off["title"])):
                    cands = [r]; break
        if cands:
            off["buy_url"] = cands[0]["buy_url"]; fixed += 1
    p["buy_links_matched"] = sum(1 for o in p.get("top_offers", []) if "buy_url" in o)
    print(f"{p['product']}: pass2 fixed {fixed}, now {p['buy_links_matched']}/{len(p.get('top_offers', []))}")
    time.sleep(0.4)

json.dump(d, open(str(ROOT / 'data.json'),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
tot = sum(len(p.get("top_offers", [])) for p in d["products"])
mat = sum(p.get("buy_links_matched", 0) for p in d["products"])
print(f"TOTAL {mat}/{tot} = {mat/tot*100:.1f}%")
# spot check
for name in ["GPT Plus", "GPT Team", "Claude Pro"]:
    p = [x for x in d["products"] if x["product"] == name][0]
    print(name, "cheapest:", {k: p["top_offers"][0].get(k) for k in ("shop", "price", "buy_url")})
