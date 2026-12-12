import json, re, time, urllib.request, urllib.error
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
from datetime import datetime, timezone, timedelta

import subprocess
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
def get(url, timeout=20):
    for attempt in range(3):
        r = subprocess.run(["curl","-sS","--compressed","-A",UA,"--max-time",str(timeout),url],
                           capture_output=True, text=True, timeout=timeout+10)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout
        time.sleep(1.5)
    raise RuntimeError(f"curl failed rc={r.returncode} err={r.stderr[:200]} url={url}")

def slug_from_url(url):
    return url.rstrip("/").split("/")[-1]

out = {"fetched_at_beijing": datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M:%S"),
       "source": "AI价网（aiprice.club）开放数据 CC BY 4.0，须注明来源并附链接 https://aiprice.club/",
       "products": [], "official": []}

lowest = json.loads(get("https://raw.githubusercontent.com/AIprice-club/aiprice/main/data/kawang-lowest.json"))
official = json.loads(get("https://raw.githubusercontent.com/AIprice-club/aiprice/main/data/official-price.json"))
out["kawang_updated_at"] = lowest.get("updated_at")
out["official_updated_at"] = official.get("updated_at")
out["official"] = official.get("items", [])

# live lowest from llms.txt (hourly, fresher than daily github snapshot)
live = {}
try:
    txt = get("https://aiprice.club/llms.txt")
    m = re.search(r"## 当前卡网最低价.*?\| 商品 \| 最低价 \| 店铺数 \| 有货报价 \|\n\|[^\n]*\n((?:\|[^\n]*\n)+)", txt, re.S)
    if m:
        for line in m.group(1).strip().splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) >= 4:
                name = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cells[0])
                price = re.sub(r"[^\d.]", "", cells[1])
                live[name] = {"lowest_cny_live": float(price) if price else None,
                              "shops_live": int(re.sub(r"\D", "", cells[2]) or 0),
                              "in_stock_live": int(re.sub(r"\D", "", cells[3]) or 0)}
    out["live_source"] = "https://aiprice.club/llms.txt"
except Exception as e:
    out["live_error"] = str(e)

for it in lowest.get("items", []):
    slug = slug_from_url(it["url"])
    prod = dict(it)
    prod["slug"] = slug
    prod.update(live.get(it["product"], {}))
    # per-category md: top-50 cheapest shops, hourly
    try:
        md = get(f"https://aiprice.club/md/market/category/{slug}.md")
        prod["md_updated"] = (re.search(r"数据更新于 (\d{4}年\d{1,2}月\d{1,2}日)", md) or [None, None])[1]
        # summary line
        summ = re.search(r"截至 ([^，]+)，AI价网收录了 (\d+) 家卡网的 (\d+) 条.*?有货最低 ¥([\d.]+)（([^）]+)）.*?中位数约 ¥([\d.]+)", md)
        if summ:
            prod["summary"] = {"as_of": summ.group(1), "shops_total": int(summ.group(2)),
                               "offers_total": int(summ.group(3)), "lowest": float(summ.group(4)),
                               "lowest_shop": summ.group(5), "median": float(summ.group(6))}
        offers = []
        # table after "## 有货最便宜的 50 家店铺"
        sec = re.split(r"## 有货最便宜的 \d+ 家店铺", md)
        if len(sec) > 1:
            for line in sec[1].splitlines():
                if not line.startswith("|") or "---" in line or line.startswith("| 店铺"):
                    continue
                cells = [c.strip() for c in line.strip().strip("|").split("|")]
                if len(cells) >= 7:
                    price = re.sub(r"[^\d.]", "", cells[2])
                    stock = re.sub(r"\D", "", cells[5])
                    offers.append({"shop": cells[0], "title": cells[1],
                                   "price": float(price) if price else None,
                                   "delivery": cells[3], "warranty": cells[4],
                                   "stock": int(stock) if stock else None,
                                   "shop_url": cells[6]})
        prod["top_offers"] = offers
        prod["top_offers_count"] = len(offers)
    except Exception as e:
        prod["md_error"] = str(e)
    out["products"].append(prod)
    print(f"{it['product']}: lowest={it['lowest_cny']} live={prod.get('lowest_cny_live')} shops={it['shops']} offers={prod.get('top_offers_count')}")
    time.sleep(0.5)

with open(str(ROOT / 'data.json'), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
print("products:", len(out["products"]), "official:", len(out["official"]),
      "with_top_offers:", sum(1 for p in out["products"] if p.get("top_offers_count")),
      "total_top_offers:", sum(p.get("top_offers_count", 0) for p in out["products"]))
