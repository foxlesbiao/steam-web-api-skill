#!/usr/bin/env python3
"""Steam 未玩游戏推荐清单 — 中文名、评分、简介，按评分排序。

用法:
    python3 scripts/steam_unplayed_recs.py [--limit N] [--min-rating PCT] [--export FILE] [--all]

环境: 从同目录 .env 读取 STEAM_API_KEY 和 STEAM_ID。
"""
import argparse, json, sys, time
from pathlib import Path

try:
    import requests
except ImportError:
    print("需要 requests: pip install requests", file=sys.stderr)
    sys.exit(1)

SKILL_DIR = Path(__file__).resolve().parent.parent
env_file = SKILL_DIR / ".env"
my_key = None
my_id = None

if env_file.exists():
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip()
            if k == "STEAM_API_KEY":
                my_key = v
            elif k == "STEAM_ID":
                my_id = v

if not my_key:
    print("错误: STEAM_API_KEY 未设置", file=sys.stderr); sys.exit(1)
if not my_id:
    print("错误: STEAM_ID 未设置", file=sys.stderr); sys.exit(1)

STORE = "https://store.steampowered.com"
API_URL = "https://api.steampowered.com"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}


def get_owned_games():
    resp = requests.get(f"{API_URL}/IPlayerService/GetOwnedGames/v1/", params={
        "key": my_key, "steamid": my_id,
        "include_appinfo": 1, "include_played_free_games": 1, "format": "json"
    }, headers=UA, timeout=15)
    return resp.json().get("response", {}).get("games", [])


def get_app_details(appid):
    try:
        r = requests.get(f"{STORE}/api/appdetails",
            params={"appids": appid, "l": "schinese", "cc": "id"},
            headers=UA, timeout=10)
        d = r.json().get(str(appid), {})
        if not d.get("success"):
            return None
        info = d["data"]
        return {
            "name_cn": info.get("name", ""),
            "desc": info.get("short_description", "")[:200],
            "genres": [g["description"] for g in info.get("genres", [])],
            "price": info.get("price_overview", {}).get("final_formatted",
                "Free" if info.get("is_free") else "N/A")
        }
    except Exception:
        return None


def get_review(appid):
    try:
        r = requests.get(f"{STORE}/appreviews/{appid}",
            params={"json": "1", "language": "schinese", "purchase_type": "all"},
            headers=UA, timeout=10)
        qs = r.json().get("query_summary", {})
        total = qs.get("total_reviews", 0)
        pos = qs.get("total_positive", 0)
        pct = round(pos / total * 100, 1) if total > 0 else 0
        return {"desc": qs.get("review_score_desc", "N/A"), "total": total, "pct": pct}
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description="Steam 未玩游戏推荐清单")
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--min-rating", type=float, default=0)
    ap.add_argument("--export", type=str)
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()

    print(f"正在获取游戏库 ({my_id})...")
    games = get_owned_games()
    if not games:
        print("获取失败或游戏库为空", file=sys.stderr); sys.exit(1)

    targets = games if args.all else [g for g in games if g.get("playtime_forever", 0) == 0]
    unplayed_n = len([g for g in games if g.get("playtime_forever", 0) == 0])
    print(f"总游戏: {len(games)} | 未玩: {unplayed_n} | 本次: {len(targets)}")
    print(f"约需 {len(targets) * 0.4 / 60:.1f} 分钟...\n")

    results = []
    for i, g in enumerate(targets):
        appid = g["appid"]
        name = g.get("name", "?")
        sys.stdout.write(f"\r  [{i+1}/{len(targets)}] {name[:45]}...")
        sys.stdout.flush()
        det = get_app_details(appid)
        rev = get_review(appid)
        results.append({
            "appid": appid, "name_en": name,
            "name_cn": det["name_cn"] if det else name,
            "review_desc": rev["desc"] if rev else "N/A",
            "review_pct": rev["pct"] if rev else 0,
            "review_total": rev["total"] if rev else 0,
            "desc": det["desc"] if det else "",
            "genres": det["genres"] if det else [],
            "price": det["price"] if det else "N/A",
            "playtime": g.get("playtime_forever", 0)
        })
        time.sleep(0.3)

    results.sort(key=lambda r: -r["review_pct"])
    if args.min_rating > 0:
        results = [r for r in results if r["review_pct"] >= args.min_rating]
    results = results[:args.limit]

    print(f"\n{'='*60}")
    print(f"  未玩游戏推荐（按评分排序，{len(results)} 款）")
    print(f"{'='*60}\n")
    for i, r in enumerate(results, 1):
        gstr = ", ".join(r["genres"][:3])
        rvstr = f"{r['review_desc']} ({r['review_pct']}%/{r['review_total']}条)"
        print(f"  {i:2d}. {r['name_cn']}")
        print(f"      评分: {rvstr}")
        print(f"      英文: {r['name_en']}")
        if gstr:
            print(f"      类型: {gstr} | {r['price']}")
        if r["desc"]:
            print(f"      简介: {r['desc'][:80]}...")
        print()

    ep = args.export or "/tmp/steam_unplayed_recs.json"
    with open(ep, "w", encoding="utf-8") as f:
        json.dump({"steam_id": my_id, "total": len(games),
            "unplayed": unplayed_n, "shown": len(results),
            "games": results}, f, ensure_ascii=False, indent=2)
    print(f"已导出: {ep}")


if __name__ == "__main__":
    main()
