# Steam 库存清单导出

## 方式一：未玩游戏推荐清单（推荐）

独立脚本 `scripts/steam_unplayed_recs.py`，从 `.env` 读取密钥，自动获取中文名、评分、简介。

```bash
# 基础 — 未玩游戏按评分排序
python3 scripts/steam_unplayed_recs.py

# 只看高分游戏
python3 scripts/steam_unplayed_recs.py --min-rating 85

# 查全部游戏
python3 scripts/steam_unplayed_recs.py --all --limit 30
```

### 依赖

```bash
pip install requests
```

### 数据来源

| 信息 | 接口 | 参数 |
|------|------|------|
| 游戏列表 | `IPlayerService/GetOwnedGames` | API Key |
| 中文名+简介 | `/api/appdetails` | `l=schinese&cc=id` |
| 评分 | `/appreviews/{appid}` | `language=schinese` |

### 输出

- 终端彩色输出（按评分排序）
- JSON 导出到 `/tmp/steam_unplayed_recs.json`（可通过 `--export` 自定义）

## 方式二：快速一行式

适合只需要游戏列表、不需要评分的场景：

```bash
SKILL_DIR="$HOME/.hermes/skills/gaming/steam-web-api"
source "${SKILL_DIR}/.env"

# 导出游戏名列表
curl -s "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/?key=${STEAM_API_KEY}&steamid=${STEAM_ID}&include_appinfo=1&format=json" \
  | jq -r '.response.games[] | "\(.appid)\t\(.name)\t\(.playtime_forever/60|floor)h"' \
  | sort -t$'\t' -k3 -n > /tmp/steam_inventory.tsv
```

## 关键技术点

1. **评分接口**: `/appreviews/{appid}` 而非 `/api/appdetails`（后者不返回评分）
2. **中文参数**: `l=schinese` 获取中文名和简介
3. **区域价格**: `cc=id` 获取印尼区价格（可改为 `cn`/`us`/`jp`）
4. **速率限制**: 每次请求间隔 0.3 秒
5. **密钥安全**: 从 `.env` 读取，不硬编码
