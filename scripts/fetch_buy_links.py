import json, re, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent, html as htmlmod, copy

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
def get(url, timeout=25):
    for attempt in range(3):
        r = subprocess.run(["curl","-sS","--compressed","-A",UA,"--max-time",str(timeout),url],
                           capture_output=True, text=True, timeout=timeout+10)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout
        time.sleep(1.5)
    raise RuntimeError(f"curl failed url={url} err={r.stderr[:200]}")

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
        stock_m = re.search(r'库存\s*(\d+)', r)
        plat_m = re.search(r'class="cx-platform">(.*?)</small>', r, re.S)
        partner = "官方合作" in r
        upd_m = re.search(r'<time[^>]*title="([^"]+)"', r)
        rows.append({
            "shop": shop.group(2).strip(),
            "shop_path": shop.group(1),
            "platform": strip_tags(plat_m.group(1)) if plat_m else "",
            "title": title,
            "delivery": terms[0] if len(terms) > 0 else "",
            "warranty": terms[1] if len(terms) > 1 else "",
            "price": float(price_m.group(1)) if price_m else None,
            "stock": int(stock_m.group(1)) if stock_m else None,
            "partner": partner,
            "updated": upd_m.group(1) if upd_m else "",
            "buy_url": buy.group(1),
        })
    return rows

d = json.load(open(str(ROOT / 'data.json')))
total_matched = total_offers = 0
unmatched = []
for p in d["products"]:
    slug = p["slug"]
    try:
        h = get(f"https://aiprice.club/market/category/{slug}")
    except Exception as e:
        p["buy_links_error"] = str(e)
        print(p["product"], "HTML fetch FAILED", e)
        continue
    rows = parse_rows(h)
    p["html_rows"] = len(rows)
    # index rows by (shop, price, delivery)
    from collections import defaultdict
    idx = defaultdict(list)
    for row in rows:
        idx[(row["shop"], row["price"], row["delivery"])].append(row)
        idx[(row["shop"], row["price"], "")].append(row)
    matched = 0
    for off in p.get("top_offers", []):
        total_offers += 1
        cands = idx.get((off["shop"], off["price"], off.get("delivery",""))) or idx.get((off["shop"], off["price"], ""))
        # prefer title match
        pick = None
        for c in cands or []:
            if norm(c["title"]) == norm(off["title"]) or norm(off["title"]) in norm(c["title"]) or norm(c["title"]) in norm(off["title"]):
                pick = c; break
        if not pick and cands:
            pick = cands[0]
        if pick:
            off["buy_url"] = pick["buy_url"]
            off["partner"] = pick["partner"]
            if off.get("stock") is None:
                off["stock"] = pick["stock"]
            matched += 1
        else:
            unmatched.append((p["product"], off["shop"], off["price"], off.get("delivery")))
    p["buy_links_matched"] = matched
    p["buy_links_total"] = len(p.get("top_offers", []))
    total_matched += matched
    print(f"{p['product']}: html_rows={len(rows)} matched={matched}/{len(p.get('top_offers', []))}")
    time.sleep(0.4)

d["buy_links_fetched_at_beijing"] = d["fetched_at_beijing"]
json.dump(d, open(str(ROOT / 'data.json'),"w",encoding="utf-8"), ensure_ascii=False, indent=2)
print(f"TOTAL matched {total_matched}/{total_offers} = {total_matched/max(total_offers,1)*100:.1f}%")
print("unmatched sample:", unmatched[:10], "count:", len(unmatched))
