# Steam 愿望单与促销分析 API 发现

## 愿望单接口（非官方）

### 发现过程

2026-06-27 实测确认：

1. **官方 Web API 无愿望单接口** — `ISteamUser` 和 `IPlayerService` 都没有 `GetWishlist` 方法
2. **Store API 有反爬** — 直接请求返回 HTML 登录页面而非 JSON
3. **可行方案** — 使用浏览器 User-Agent 请求 Store 页面，从 HTML 中解析数据

### 工作端点

```
GET https://store.steampowered.com/wishlist/profiles/{STEAM_ID}/wishlistdata/?p=0
```

**必须的请求头**:
```
User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36
```

**返回**: HTML 页面（非 JSON），内嵌游戏数据

### 提取 AppID

```bash
# 最可靠的方法 — 从 data-appid 属性提取
curl -sL "https://store.steampowered.com/wishlist/profiles/${STEAM_ID}/wishlistdata/?p=0" \
  -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36" \
  | grep -o 'data-appid="[0-9]*"' | grep -o '[0-9]*' | sort -u > /tmp/wishlist_appids.txt
```

**注意**: 每个 AppID 在 HTML 中出现多次（约4次），必须 `sort -u` 去重。

### 提取游戏名称

```bash
# 从 JSON 嵌入数据中提取（每个 name 也出现多次）
curl -sL "https://store.steampowered.com/wishlist/profiles/${STEAM_ID}/wishlistdata/" \
  -H "User-Agent: Mozilla/5.0" | grep -o '"name":"[^"]*"' | sort -u
```

## Store API 游戏详情

```
GET https://store.steampowered.com/api/appdetails?appids={APPID}&cc={REGION}
```

### 关键参数

- `cc=` 控制区域定价和语言
  - `cn` = 中国 (CNY), `id` = 印尼 (IDR), `us` = 美国 (USD)
  - `jp` = 日本 (JPY), `kr` = 韩国 (KRW), `tr` = 土耳其 (TRY), `ar` = 阿根廷 (ARS)
- `filters=` 过滤返回字段
  - `price_overview` — 只返回价格信息（体积小，推荐批量用）
  - `basic` — 只返回基本信息（名称、类型等）
- 无需 API Key
- 支持批量查询：`appids=2244210,3751950,2569760`（逗号分隔）
- 有频率限制，建议每次请求间隔 0.3-0.5 秒

### 批量折扣查询（Python 模式）

```python
#!/usr/bin/env python3
"""批量查询愿望单折扣 — 按折扣排序，支持区域参数"""
import subprocess, json, time, sys

CC = "id"  # 改成用户地区

with open('/tmp/wishlist_appids.txt') as f:
    appids = [line.strip() for line in f if line.strip()]

on_sale = []
for i in range(0, len(appids), 5):
    batch = appids[i:i+5]
    ids_str = ",".join(batch)
    cmd = f'curl -s "https://store.steampowered.com/api/appdetails?appids={ids_str}&cc={CC}&filters=price_overview" --max-time 15 -H "User-Agent: Mozilla/5.0"'
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20)
    try:
        data = json.loads(result.stdout)
        for appid in batch:
            if appid in data and data[appid].get("success") and data[appid].get("data"):
                pd = data[appid]["data"].get("price_overview")
                if pd and pd.get("discount_percent", 0) > 0:
                    on_sale.append({
                        "appid": appid,
                        "discount": pd["discount_percent"],
                        "currency": pd.get("currency", ""),
                        "initial": pd.get("initial", 0),
                        "final": pd.get("final", 0),
                        "initial_fmt": pd.get("initial_formatted", ""),
                        "final_fmt": pd.get("final_formatted", "")
                    })
    except: pass
    time.sleep(0.3)
    if (i + 5) % 50 == 0:
        print(f"Checked {i+5}/{len(appids)}...", file=sys.stderr)

on_sale.sort(key=lambda x: -x["discount"])

# 查名称
for g in on_sale[:30]:
    cmd = f'curl -s "https://store.steampowered.com/api/appdetails?appids={g["appid"]}&cc={CC}&filters=basic" --max-time 10 -H "User-Agent: Mozilla/5.0"'
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
    try:
        d = json.loads(r.stdout)
        g["name"] = d[g["appid"]]["data"].get("name", "")
    except: g["name"] = f"AppID:{g['appid']}"
    time.sleep(0.3)
    print(f"{g['discount']:3d}% OFF | {g['initial_fmt']:>15s} → {g['final_fmt']:>15s} | {g['name']}")

# 统计
print(f"\n在打折: {len(on_sale)}")
for threshold in [90, 80, 70, 50]:
    count = len([g for g in on_sale if g['discount'] >= threshold])
    total = sum(g['final'] for g in on_sale if g['discount'] >= threshold)
    print(f"{threshold}%+ 折扣: {count} 款, 总花费: {total:,.0f}")
```

## 限制与 Pitfalls

1. **愿望单需公开** — 用户资料设为私密时返回空 HTML
2. **HTML 而非 JSON** — 愿望单端点返回 HTML，需用 grep/regex 解析
3. **去重必须** — 每个 AppID/name 在 HTML 中出现 4 次
4. **频率限制** — appdetails 批量查询建议每批 ≤5 个，间隔 0.3s
5. **限流表现** — 被限流时返回空或 HTML（非 JSON），需要重试
6. **区域价格差异大** — 同一款游戏在不同区域价格可能差数倍
