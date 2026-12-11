# AI 聚合实时比价网站 — 真实抓取报告

抓取时间（北京时间）：2026-12-11 20:23:24
抓取脚本：`~/workspace/ai-price/fetch.py`（curl --compressed，AI价网要求 Accept-Encoding: gzip，否则 406；urllib 会 IncompleteRead，改用 curl 后稳定）
原始数据：`~/workspace/ai-price/data.json`（630 KB）

## 数据来源（全部公开、合法转载）

AI价网 aiprice.club，数据以 CC BY 4.0 发布：可自由转载、商用，须注明来源“AI价网（aiprice.club）”并附 https://aiprice.club/ 链接。网站只比价、不卖货。

1. 每日快照（GitHub 仓库 AIprice-club/aiprice，每天北京时间 9 点左右更新）：
   - `https://raw.githubusercontent.com/AIprice-club/aiprice/main/data/kawang-lowest.json` — 43 个商品的卡网有货最低价、店铺数、有货报价数，2026-12-10 23:25 更新
   - `https://raw.githubusercontent.com/AIprice-club/aiprice/main/data/official-price.json` — 18 个官方订阅的美区价、最便宜地区及折合人民币
2. 实时最低价（每小时更新）：`https://aiprice.club/llms.txt` 中“当前卡网最低价”表，比每日快照更新。例：GPT Plus 实时 ¥11.50（快照 ¥11.70）、Grok Premium 实时 ¥30（快照 ¥128）、Claude Max 20x 实时 ¥1340（快照 ¥1400）。
3. 各商品前 50 家最便宜店铺（每小时更新）：`https://aiprice.club/md/market/category/<slug>.md`，含店铺名、商品标题、价格、交付方式（成品号/代充/卡密/车位）、质保、库存、店铺详情链接 `https://aiprice.club/market/shop/<id>`。另含价格速览：收录店铺数、总报价数、有货最低价及最低价店铺、各交付方式最低价、中位数、官方最便宜地区价。

## 抓取结果（2026-12-11 20:23 验证通过）

- 43 个商品，0 个抓取错误；38 个有完整价格速览摘要
- 前 50 家店铺报价合计 1,852 条（多数商品 50 条；SuperGrok Heavy 4 条、Claude Team 7 条、Copilot 7 条、PayPal 3 条、X Premium 2 条——本身店铺就少）
- 官方订阅价 18 条

核对过的最低价（实时，有货）：
- GPT Plus ¥11.50（1,334 家店、12,947 条报价，中位数约 ¥99，最便宜：攻行/FT7 等成品号）
- Claude Pro ¥139（379 家店，橘猫 AI 批发小站，代充）
- Claude Max 20x ¥1340（271 家店，兔子发卡，代充）
- Gemini Pro ¥16.50（665 家店，土豆AI小铺）
- Grok Premium ¥30（323 家店，兔子AI百宝箱，成品号 14-24 天）
- Cursor ¥49.90（156 家店，infinity）
- GPT Pro 100 ¥375、GPT Pro 200 ¥585、Gemini Ultra 20x ¥176、Grok Super ¥400、Grok Ultra ¥558、接码 ¥0.02、中转站 ¥8.24、虚拟卡 ¥7.20

## 网站应有的功能

- 首页：搜索 + 分类筛选（ChatGPT / Claude / Gemini / Grok / 编程 / 邮箱接码 / 其他），按有货最低价排序，显示商品、平台、最低价、店铺数、有货报价数、更新时间
- 商品详情：价格速览（中位数、各交付方式最低价、官方最便宜地区价对比）+ 前 50 家店铺报价表，可按交付方式筛选（成品号/代充/卡密/车位），点店铺跳 aiprice.club 店铺页（最终价格以商家页面为准）
- 官方订阅对比：18 个套餐的美区价 vs 最便宜地区价
- 顶部统计：商品数、覆盖店铺（约 1,991 家）、有货报价总数、数据更新时间；“刷新”按钮重新拉取；页脚注明数据来源 AI价网 CC BY 4.0 + 只比价不卖货 + 低价警惕提示（远低于中位数的要先看质保和店铺运营时长）
- 定时刷新：每小时拉一次实时数据（aiprice.club 每小时更新一轮），每日快照作兜底；抓取失败时显示上次成功快照及时间，不编造数据
