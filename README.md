# AI 聚合实时比价

ChatGPT、Claude、Gemini、Grok、Cursor 等 AI 会员与账号的卡网比价站：只比价，不卖货。

- 首页：43 个标准商品的有货最低价、店铺数、有货报价数，支持搜索与分类筛选
- 商品页：价格速览（中位数、各交付方式最低价、官方最便宜地区价对比）+ 前 50 家最便宜店铺报价表，点“去购买”直达原店铺
- 官方订阅对比页：18 个套餐的美区价 vs 最便宜地区价

## 数据来源

[AI价网（aiprice.club）](https://aiprice.club/)开放数据，CC BY 4.0（转载请注明来源）：

- 每日快照：`AIprice-club/aiprice` 仓库的 `data/kawang-lowest.json` / `data/official-price.json`
- 实时最低价：`aiprice.club/llms.txt`（每小时更新）
- 各商品前 50 家店铺：`aiprice.club/md/market/category/<slug>.md`（每小时更新）
- 原店铺购买直链：`aiprice.club/market/category/<slug>` 网页版每行报价的“前往购买”链接（`scripts/fetch_buy_links.py`，须用 `curl --compressed`，该站要求 gzip，否则 406）

## 更新

每天北京时间 9:00 由 GitHub Actions 自动重新抓取并重建 `public/`（见 `.github/workflows/update.yml`）。手动更新：

```bash
python3 scripts/fetch.py                  # 最低价 + 官方价 + 各商品前 50 家店铺
python3 scripts/fetch_buy_links.py        # 原店铺购买直链（第一遍）
python3 scripts/fetch_buy_links_pass2.py  # 直链补抓（第二遍）
python3 scripts/build_site.py            # 生成 public/（首页 + 43 个商品页 + sitemap + robots）
```

## 部署

静态站，输出目录为 `public/`，可部署到 Cloudflare Pages 或 GitHub Pages。每个商品一个固定页面 + `sitemap.xml` + `robots.txt`，可供搜索引擎收录。
