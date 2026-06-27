---
name: steam-web-api
description: "Steam Web API 调用技能 — 查询玩家信息、游戏库、成就、新闻、商店数据。覆盖 ISteamUser、IPlayerService、ISteamUserStats、ISteamNews、IStoreService 等核心接口。"
tags: [steam, gaming, api, web-api, steamworks]
---

# Steam Web API

> 详细参考: `references/wishlist-and-sale-analysis.md` — 愿望单抓取、批量折扣查询、区域定价

## 概述

Steam Web API 是 Valve 提供的 HTTP REST API，用于访问 Steam 平台数据。支持查询玩家资料、游戏库、成就、新闻、商店信息等。

## 前置条件

1. **获取 API Key**: 访问 https://steamcommunity.com/dev/apikey 注册
2. **Steam ID**: 用户的 Steam ID64 格式（17位数字，如 `76561198012345678`）
3. **配置 .env**: 在 skill 目录下创建 `.env` 文件，填入你的 API Key 和 Steam ID

### .env 文件格式

```bash
# <SKILL_DIR>/.env  (即此 skill 目录下的 .env)
STEAM_API_KEY=你的API密钥
STEAM_ID=你的SteamID64
STEAM_REGION=id  # 可选: cn/id/us/jp/kr/tr/ar（默认 cn）
```

### 加载环境变量

```bash
# Bash — 用 SKILL_DIR 变量避免硬编码路径
SKILL_DIR="$(dirname "$(realpath "${BASH_SOURCE[0]:-$0}")")"
source "${SKILL_DIR}/.env"
```

```python
# Python — 自动定位 skill 目录
from pathlib import Path
from dotenv import load_dotenv
import os

SKILL_DIR = Path(__file__).parent if '__file__' in dir() else Path.home() / ".hermes/skills/gaming/steam-web-api"
load_dotenv(SKILL_DIR / ".env")

STEAM_API_KEY = os.getenv("STEAM_API_KEY")
STEAM_ID = os.getenv("STEAM_ID")
```
```

## 基础 URL

```
https://api.steampowered.com/
```

## 快速开始

```bash
#!/bin/bash
# 加载环境变量（从 skill 目录）
SKILL_DIR="${SKILL_DIR:-$HOME/.hermes/skills/gaming/steam-web-api}"
source "${SKILL_DIR}/.env"

# 查询玩家信息
curl -s "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/?key=${STEAM_API_KEY}&steamids=${STEAM_ID}" | jq '.response.players[0] | {personaname, profileurl}'
```

## 核心接口

### 1. ISteamUser — 玩家信息

#### GetPlayerSummaries — 获取玩家摘要

```bash
curl -s "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/?key=${STEAM_API_KEY}&steamids=${STEAM_ID}"
```

**参数**:
- `key` (必填): API Key
- `steamids` (必填): Steam ID64，多个用逗号分隔（最多100个）

**返回字段**:
- `personaname`: 昵称
- `avatarfull`: 头像URL
- `profileurl`: 个人主页
- `personastate`: 在线状态 (0=离线,1=在线,2=忙碌,3=离开,4=休眠,5=想交易)
- `gameextrainfo`: 当前游戏名
- `gameid`: 当前游戏 AppID
- `communityvisibilitystate`: 资料可见性 (1=私密,3=公开)

#### GetFriendList — 获取好友列表

```bash
curl -s "https://api.steampowered.com/ISteamUser/GetFriendList/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&relationship=friend"
```

**参数**:
- `relationship`: 关系类型 (`friend`)

#### ResolveVanityURL — 自定义URL转Steam ID

```bash
curl -s "https://api.steampowered.com/ISteamUser/ResolveVanityURL/v1/?key=${STEAM_API_KEY}&vanityurl=gabelogannewell"
```

---

### 2. IPlayerService — 玩家服务

#### GetOwnedGames — 获取拥有的游戏

```bash
curl -s "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&include_appinfo=1&include_played_free_games=1"
```

**参数**:
- `include_appinfo` (bool): 包含游戏名称、图标
- `include_played_free_games` (bool): 包含已玩的免费游戏
- `appids_filter` (uint32[]): 过滤特定AppID

**返回字段**:
- `appid`: 游戏AppID
- `name`: 游戏名称
- `playtime_forever`: 总游戏时间（分钟）
- `playtime_2weeks`: 最近2周游戏时间
- `img_icon_url`: 图标URL

#### GetRecentlyPlayedGames — 最近玩过的游戏

```bash
curl -s "https://api.steampowered.com/IPlayerService/GetRecentlyPlayedGames/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&count=5"
```

#### GetSteamLevel — 获取Steam等级

```bash
curl -s "https://api.steampowered.com/IPlayerService/GetSteamLevel/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}"
```

#### GetBadges — 获取徽章

```bash
curl -s "https://api.steampowered.com/IPlayerService/GetBadges/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}"
```

---

### 3. ISteamUserStats — 成就与统计

#### GetPlayerAchievements — 获取玩家成就

```bash
curl -s "https://api.steampowered.com/ISteamUserStats/GetPlayerAchievements/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&appid=440"
```

**参数**:
- `appid` (必填): 游戏AppID
- `l` (可选): 语言代码（如 `schinese`）

#### GetSchemaForGame — 获取游戏成就列表

```bash
curl -s "https://api.steampowered.com/ISteamUserStats/GetSchemaForGame/v2/?key=${STEAM_API_KEY}&appid=440"
```

#### GetGlobalAchievementPercentagesForGame — 全球成就完成率

```bash
curl -s "https://api.steampowered.com/ISteamUserStats/GetGlobalAchievementPercentagesForGame/v2/?gameid=440"
```

#### GetUserStatsForGame — 获取玩家游戏统计

```bash
curl -s "https://api.steampowered.com/ISteamUserStats/GetUserStatsForGame/v2/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&appid=440"
```

---

### 4. ISteamNews — 游戏新闻

#### GetNewsForApp — 获取游戏新闻

```bash
curl -s "https://api.steampowered.com/ISteamNews/GetNewsForApp/v2/?appid=440&count=5&maxlength=300"
```

**参数**:
- `appid` (必填): 游戏AppID
- `count`: 返回条数
- `maxlength`: 摘要最大长度
- `tags`: 过滤标签

---

### 5. IStoreService — 商店服务

#### GetAppList — 获取应用列表

```bash
curl -s "https://api.steampowered.com/IStoreService/GetAppList/v1/?key=${STEAM_API_KEY}&if_modified_since=0"
```

#### GetAppInfo — 获取应用详情

```bash
curl -s "https://api.steampowered.com/IStoreService/GetAppInfo/v2/?key=${STEAM_API_KEY}&appids=440"
```

---

### 6. ISteamApps — 应用信息

#### GetAppList — 获取所有应用（无需Key）

```bash
curl -s "https://api.steampowered.com/ISteamApps/GetAppList/v2/"
```

#### UpToDateCheck — 检查应用版本

```bash
curl -s "https://api.steampowered.com/ISteamApps/UpToDateCheck/v1/?appid=440&version=0"
```

---

### 7. ISteamWebAPIUtil — API工具

#### GetServerInfo — 获取服务器信息

```bash
curl -s "https://api.steampowered.com/ISteamWebAPIUtil/GetServerInfo/v1/"
```

#### GetSupportedAPIList — 获取所有API列表（需Key）

```bash
curl -s "https://api.steampowered.com/ISteamWebAPIUtil/GetSupportedAPIList/v1/?key=${STEAM_API_KEY}"
```

---

## 常用 AppID

| 游戏 | AppID |
|------|-------|
| TF2 | 440 |
| CS2/CSGO | 730 |
| Dota 2 | 570 |
| GTA V | 271590 |
| 环世界 Rimworld | 294100 |
| 黑神话悟空 | 2358720 |

## Python 示例

```python
import requests
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件（自动定位 skill 目录）
SKILL_DIR = Path(__file__).parent if '__file__' in dir() else Path.home() / ".hermes/skills/gaming/steam-web-api"
load_dotenv(SKILL_DIR / ".env")

STEAM_API_KEY=os.getenv("STEAM_API_KEY")
STEAM_ID = os.getenv("STEAM_ID")
BASE_URL = "https://api.steampowered.com"

def get_player_summary(steam_id=None):
    steam_id = steam_id or STEAM_ID
    resp = requests.get(f"{BASE_URL}/ISteamUser/GetPlayerSummaries/v2/", params={
        "key": STEAM_API_KEY,
        "steamids": steam_id
    })
    data = resp.json()
    return data["response"]["players"][0] if data["response"]["players"] else None

def get_owned_games(steam_id=None):
    steam_id = steam_id or STEAM_ID
    resp = requests.get(f"{BASE_URL}/IPlayerService/GetOwnedGames/v1/", params={
        "key": STEAM_API_KEY,
        "steamid": steam_id,
        "include_appinfo": 1,
        "include_played_free_games": 1,
        "format": "json"
    })
    return resp.json()["response"].get("games", [])

def get_recent_games(steam_id=None, count=5):
    steam_id = steam_id or STEAM_ID
    resp = requests.get(f"{BASE_URL}/IPlayerService/GetRecentlyPlayedGames/v1/", params={
        "key": STEAM_API_KEY,
        "steamid": steam_id,
        "count": count,
        "format": "json"
    })
    return resp.json()["response"].get("games", [])

def get_achievements(steam_id=None, appid=440):
    steam_id = steam_id or STEAM_ID
    resp = requests.get(f"{BASE_URL}/ISteamUserStats/GetPlayerAchievements/v1/", params={
        "key": STEAM_API_KEY,
        "steamid": steam_id,
        "appid": appid,
        "l": "schinese"
    })
    return resp.json()

def get_game_news(appid=440, count=5):
    resp = requests.get(f"{BASE_URL}/ISteamNews/GetNewsForApp/v2/", params={
        "appid": appid,
        "count": count,
        "maxlength": 300,
        "format": "json"
    })
    return resp.json()["appnews"]["newsitems"]

# 快速测试
if __name__ == "__main__":
    player = get_player_summary()
    print(f"玩家: {player['personaname']}")
    print(f"等级: {get_player_level()}")
    games = get_owned_games()
    print(f"游戏数量: {len(games)}")

## Bash 一行式

```bash
# 加载环境变量
SKILL_DIR="${SKILL_DIR:-$HOME/.hermes/skills/gaming/steam-web-api}"
source "${SKILL_DIR}/.env"

# 获取玩家昵称
curl -s "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/?key=${STEAM_API_KEY}&steamids=${STEAM_ID}" | jq '.response.players[0].personaname'

# 获取游戏数量
curl -s "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&format=json" | jq '.response.game_count'

# 获取最近玩的游戏
curl -s "https://api.steampowered.com/IPlayerService/GetRecentlyPlayedGames/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&count=3&format=json" | jq '.response.games[].name'

# 获取愿望单
curl -sL "https://store.steampowered.com/wishlist/profiles/${STEAM_ID}/wishlistdata/" \
  -H "User-Agent: Mozilla/5.0" | grep -o '"name":"[^"]*"' | sort -u
```

## 愿望单与促销分析

### 获取愿望单 AppID

```bash
STEAM_ID="${STEAM_ID}"  # 从 .env 读取

# 从 HTML 中提取 AppID（data-appid 属性）
curl -sL "https://store.steampowered.com/wishlist/profiles/${STEAM_ID}/wishlistdata/?p=0" \
  -H "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36" \
  -H "Accept-Language: zh-CN,zh;q=0.9" \
  | grep -o 'data-appid="[0-9]*"' | grep -o '[0-9]*' | sort -u > /tmp/wishlist_appids.txt

wc -l /tmp/wishlist_appids.txt
```

**注意**: 每个 AppID 在 HTML 中出现多次，必须 `sort -u` 去重。

### 批量查询折扣（促销分析）

```python
#!/usr/bin/env python3
"""批量查询愿望单折扣 — 按折扣排序"""
import subprocess, json, time, sys

with open('/tmp/wishlist_appids.txt') as f:
    appids = [line.strip() for line in f if line.strip()]

on_sale = []
for i in range(0, len(appids), 5):
    batch = appids[i:i+5]
    ids_str = ",".join(batch)
    # cc= 改成用户地区: cn=中国, id=印尼, us=美国, jp=日本
    cmd = f'curl -s "https://store.steampowered.com/api/appdetails?appids={ids_str}&cc=id&filters=price_overview" --max-time 15 -H "User-Agent: Mozilla/5.0"'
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
                        "initial": pd.get("initial_formatted", ""),
                        "final": pd.get("final_formatted", "")
                    })
    except (json.JSONDecodeError, KeyError, subprocess.TimeoutExpired) as e:
        pass  # 忽略解析错误或超时
    time.sleep(0.3)

on_sale.sort(key=lambda x: -x["discount"])

# 批量查名称（同样用 cc=id）
for g in on_sale[:30]:
    cmd = f'curl -s "https://store.steampowered.com/api/appdetails?appids={g["appid"]}&cc=id&filters=basic" --max-time 10 -H "User-Agent: Mozilla/5.0"'
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=15)
    try:
        d = json.loads(r.stdout)
        g["name"] = d[g["appid"]]["data"].get("name", "")
    except (json.JSONDecodeError, KeyError, subprocess.TimeoutExpired) as e:
        g["name"] = f"AppID:{g['appid']}"
    time.sleep(0.3)
    print(f"{g['discount']:3d}% OFF | {g['initial']:>15s} → {g['final']:>15s} | {g['name']}")
```

### Store API 区域参数 (cc=)

| cc 值 | 地区 | 货币 |
|-------|------|------|
| `cn` | 中国 | CNY (¥) |
| `id` | 印尼 | IDR (Rp) |
| `us` | 美国 | USD ($) |
| `jp` | 日本 | JPY (¥) |
| `kr` | 韩国 | KRW (₩) |
| `tr` | 土耳其 | TRY (₺) |
| `ar` | 阿根廷 | ARS ($) |

**重要**: `cc=` 参数同时影响价格和游戏名称语言。

## 准备 GitHub 上传（脱敏流程）

**⚠️ 绝对不要覆盖 `.env` 文件！** 正确流程：

```bash
SKILL_DIR="$HOME/.hermes/skills/gaming/steam-web-api"

# 1. 创建脱敏模板（用于 GitHub）
cat > "${SKILL_DIR}/.env.example" << 'EOF'
# Steam Web API Configuration
STEAM_API_KEY=你的API密钥
STEAM_ID=你的SteamID64
STEAM_REGION=id  # 可选: cn/id/us/jp/kr/tr/ar
EOF

# 2. 确保 .env 被 gitignore
echo ".env" >> "${SKILL_DIR}/.gitignore"

# 3. 验证 .env 未被修改
cat "${SKILL_DIR}/.env"  # 应包含真实密钥
```

**错误做法**：直接用占位符覆盖 `.env` → 破坏本地功能，无法恢复（系统会自动脱敏工具输出，agent 无法重新写入真实密钥）

**正确做法**：`.env` 不动 + `.env.example` 放占位符 + `.gitignore` 排除 `.env`

---

## Pitfalls

1. **隐私设置影响返回**:
   - `communityvisibilitystate=1`（私密）时，`GetOwnedGames` 返回空 `games` 数组
   - `GetBadges` 在某些隐私设置下返回 `null`（即使资料公开）
   - 解决：无法绕过，只能提示用户检查隐私设置

2. **游戏时间单位**:
   - `playtime_forever` 和 `playtime_2weeks` 单位是**分钟**
   - 显示时需 `÷ 60` 得到小时
   - jq 示例: `.playtime_forever / 60 | floor`

3. **Steam ID 格式**:
   - 必须是 **Steam ID64**（17位，如 `76561198012345678`）
   - 不是旧格式 `STEAM_0:X:XXXXX`
   - 用 `ResolveVanityURL` 可以从自定义URL获取 ID64

4. **免费游戏默认不包含**:
   - `GetOwnedGames` 默认不返回免费游戏
   - 需设 `include_played_free_games=1`

5. **频率限制**:
   - 官方未公开限制，建议每秒不超过1次
   - 批量查询用逗号分隔 steamids（最多100个）

6. **Web API Key**:
   - 大部分接口需要
   - 公开接口（`GetAppList`, `GetServerInfo`, `GetGlobalAchievementPercentagesForGame`）不需要

7. **愿望单接口非官方**:
   - 官方 Web API **无** GetWishlist 端点
   - Store API `/wishlistdata/` 返回 HTML 而非 JSON
   - 需要浏览器 User-Agent 才能获取数据
   - 提取 AppID 用 `grep -o 'data-appid="[0-9]*"'`，每个 ID 出现多次，必须 `sort -u`

8. **appdetails 批量查询**:
   - 可以一次传多个 appid（逗号分隔），但建议每批 ≤5 个
   - 被限流时返回空或 HTML，加入 `sleep 0.3` 间隔
   - `filters=price_overview` 或 `filters=basic` 可减少返回体积

9. **区域价格差异**:
   - `cc=` 参数决定价格和游戏名称语言
   - 同一款游戏在不同区域价格可能差数倍
   - 部分区域有购买限制（如阿根廷区需要当地支付方式）

10. **系统自动脱敏**:
    - Hermes Agent 会自动脱敏工具输出中的 API Key、密码等
    - agent 无法通过 `write_file`/`terminal` 写入包含真实密钥的文件
    - `.env` 文件需要用户手动创建或通过 `echo 'KEY=value' >> .env` 命令
    - 需要写入密钥时，提示用户手动执行，不要尝试 agent 自动写入

11. **家庭共享游戏**:
    - `GetOwnedGames` 只返回用户自己拥有的游戏，**不包含**家庭共享游戏
    - Steam Web API 没有直接区分"自有"和"家庭共享"的接口
    - 家庭共享游戏需要通过 Steam 客户端或网页查看，无法通过 API 导出

## 常用查询模板

### 查询玩家概览（一次获取所有信息）

```bash
#!/bin/bash
SKILL_DIR="${SKILL_DIR:-$HOME/.hermes/skills/gaming/steam-web-api}"
source "${SKILL_DIR}/.env"

# 玩家基本信息
curl -s "https://api.steampowered.com/ISteamUser/GetPlayerSummaries/v2/?key=${STEAM_API_KEY}&steamids=${STEAM_ID}" | jq '.response.players[0] | {personaname, profileurl, personastate, communityvisibilitystate}'

# Steam等级
curl -s "https://api.steampowered.com/IPlayerService/GetSteamLevel/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}" | jq '.response.player_level'

# 游戏总数
curl -s "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&format=json" | jq '.response.game_count'

# 最近玩的游戏（带时长）
curl -s "https://api.steampowered.com/IPlayerService/GetRecentlyPlayedGames/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&count=5&format=json" | jq '.response.games[]? | {name, playtime_2weeks_h: (.playtime_2weeks / 60)}'
```

### 游戏库按时间排序

```bash
SKILL_DIR="${SKILL_DIR:-$HOME/.hermes/skills/gaming/steam-web-api}"
source "${SKILL_DIR}/.env"
curl -s "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&include_appinfo=1&include_played_free_games=1&format=json" | jq '.response.games | sort_by(-.playtime_forever) | .[:10][] | {name, hours: (.playtime_forever / 60 | floor)}'
```

### 检查玩家是否拥有某游戏

```bash
SKILL_DIR="${SKILL_DIR:-$HOME/.hermes/skills/gaming/steam-web-api}"
source "${SKILL_DIR}/.env"
APPID=730  # CS2
curl -s "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&appids_filter[0]=${APPID}&format=json" | jq '.response.games | length > 0'
```

---

## 游戏详情与评分

### 获取游戏中文名和简介（appdetails）

```bash
# l=schinese 返回中文名和简介，cc=id 返回印尼区价格
curl -s "https://store.steampowered.com/api/appdetails?appids=2358720&l=schinese&cc=id" \
  -H "User-Agent: Mozilla/5.0" | jq '.["2358720"].data | {name, short_description, genres, price_overview}'
```

**注意**: `appdetails` 接口**不返回评分信息**，评分需要用下面的 `/appreviews/` 接口。

### 获取游戏评分（appreviews）

```bash
# 评分信息在 /appreviews/ 端点，不在 /api/appdetails
curl -s "https://store.steampowered.com/appreviews/2358720?json=1&language=schinese&purchase_type=all" \
  -H "User-Agent: Mozilla/5.0" | jq '.query_summary | {review_score_desc, total_reviews, total_positive, total_negative}'
```

**返回字段**:
- `review_score`: 评分等级（0-9）
- `review_score_desc`: 评分描述（如 "Overwhelmingly Positive"、"好评如潮"）
- `total_reviews`: 总评价数
- `total_positive`: 好评数
- `total_negative`: 差评数

**评分等级对照**:
| score | 英文 | 中文 |
|-------|------|------|
| 9 | Overwhelmingly Positive | 好评如潮 |
| 8 | Very Positive | 特别好评 |
| 7 | Mostly Positive | 多半好评 |
| 6 | Mixed | 褒贬不一 |
| 5 | Mostly Negative | 多半差评 |
| 4 | Overwhelmingly Negative | 差评如潮 |

### 导出库存清单（带中文名+评分+简介）

> 完整脚本见 `references/inventory-export.md`
 
### 未玩游戏推荐清单
 
导出未玩游戏，自动获取中文名、Steam 评分、简介，按评分排序。
 
```bash
# 基础用法 — 未玩游戏，按评分排序，前50
python3 scripts/steam_unplayed_recs.py
 
# 只看 80% 以上好评的游戏
python3 scripts/steam_unplayed_recs.py --min-rating 80
 
# 查全部游戏（含已玩的）
python3 scripts/steam_unplayed_recs.py --all --limit 30
 
# 导出到指定路径
python3 scripts/steam_unplayed_recs.py --export /tmp/my_recs.json
```
 
**参数**:
- `--limit N`: 最多显示 N 款（默认 50）
- `--min-rating PCT`: 最低评分百分比（如 80 表示只看 80%+ 好评的）
- `--all`: 包含已有游戏时间的游戏
- `--export FILE`: 导出 JSON 路径（默认 /tmp/steam_unplayed_recs.json）
 
**输出示例**:
```
  1. 半条命
      评分: Overwhelmingly Positive (93.4% / 44000条)
      英文: Half-Life
      类型: 动作 | Rp 18 199
```