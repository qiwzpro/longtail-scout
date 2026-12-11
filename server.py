#!/usr/bin/env python3
"""LongTail Scout — a grounded Solana long-tail research agent.

Stdlib only. Run:  python3 server.py   ->  http://localhost:8765
Optional CoinGecko key: COINGECKO_API_KEY=... COINGECKO_PLAN=demo|pro
Without a key it uses the public CoinGecko API (rate-limited). If the API
is unreachable it serves clearly-labelled DEMO SAMPLE data instead of
pretending sample numbers are live.
"""
import json, math, os, time, urllib.parse, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
PUBLIC = ROOT / "public"
PORT = int(os.environ.get("PORT", "8765"))

# Solana-ecosystem tokens tracked by the agent. SOL is the benchmark;
# the rest are the long tail the agent actually scores. IDs verified
# against CoinGecko /coins/markets on 2026-12-11.
TOKEN_IDS = [
    "solana", "jupiter-exchange-solana", "pyth-network", "raydium", "grass",
    "bonk", "dogwifcoin", "kamino", "jito-governance-token", "orca",
    "fartcoin", "helium", "popcat", "cat-in-a-dogs-world",
    "goatseus-maximus", "marinade", "drift-protocol", "helium-mobile",
]
BENCHMARK_ID = "solana"

_cache = {"at": 0, "payload": None}


def cg_get(path, params):
    key = os.environ.get("COINGECKO_API_KEY", "").strip()
    plan = os.environ.get("COINGECKO_PLAN", "demo").strip().lower()
    if key and plan == "pro":
        base, headers = "https://pro-api.coingecko.com/api/v3", {"x-cg-pro-api-key": key}
    elif key:
        base, headers = "https://api.coingecko.com/api/v3", {"x-cg-demo-api-key": key}
    else:
        base, headers = "https://api.coingecko.com/api/v3", {}
    url = f"{base}{path}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "longtail-scout/1.0",
                                                "Accept": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def clamp(v, lo=0.0, hi=100.0):
    return max(lo, min(hi, v))


def score_token(c, bench_24h):
    """Deterministic, explainable scoring. Every reason cites a number
    that came from CoinGecko; the agent never invents a figure."""
    mcap = c.get("market_cap") or 0
    vol = c.get("total_volume") or 0
    ch24 = c.get("price_change_percentage_24h_in_currency")
    if ch24 is None:
        ch24 = c.get("price_change_percentage_24h") or 0
    ch7 = c.get("price_change_percentage_7d_in_currency") or 0
    turnover = (vol / mcap) if mcap else 0          # volume / market cap
    rel = ch24 - (bench_24h or 0)                    # vs SOL, percentage points
    high, low, price = c.get("high_24h"), c.get("low_24h"), c.get("current_price")
    range_pct = ((high - low) / price * 100) if (high and low and price) else None

    # Liquidity: can you actually exit? log-scaled volume + turnover.
    liquidity = clamp(18 * math.log10(max(vol, 1)) - 55 + clamp(turnover * 120, 0, 30))
    # Momentum quality: up vs SOL is good, vertical is a chase risk.
    momentum = clamp(50 + rel * 4 - max(0, abs(ch24) - 18) * 1.6)
    # Stability: narrower 24h range = calmer; 7d drawdown penalised.
    stability = clamp(88 - (range_pct or 10) * 3.2 + min(ch7, 0) * 0.7)
    # Size: long tail sweet spot $5M-$800M; dust and mega-caps score lower.
    size = clamp(100 - abs(math.log10(max(mcap, 1)) - 7.7) * 42)
    total = round(0.34 * liquidity + 0.26 * momentum + 0.22 * stability + 0.18 * size)

    reasons, flags = [], []
    reasons.append(f"24h volume ${vol:,.0f} = {turnover*100:.1f}% of market cap")
    reasons.append(f"24h {ch24:+.2f}% vs SOL {bench_24h:+.2f}% ({rel:+.2f} pts relative)")
    reasons.append(f"7d {ch7:+.2f}%, market cap ${mcap:,.0f}")
    if range_pct is not None:
        reasons.append(f"24h range {range_pct:.1f}% of price")
    if turnover < 0.01:
        flags.append("Thin turnover (<1% of mcap/day): exits may move the price")
    if turnover > 0.45:
        flags.append("Very high turnover (>45% of mcap/day): churn / speculation risk")
    if ch24 > 18:
        flags.append("Vertical 24h move (>+18%): chasing risk, wait for a base")
    if ch7 < -25:
        flags.append("7d drawdown beyond -25%: falling-knife risk")
    if mcap and mcap < 5_000_000:
        flags.append("Micro market cap (<$5M): manipulation risk")

    if total >= 68 and not any("chasing" in f or "Thin" in f for f in flags):
        verdict = "INVESTIGATE"
    elif total >= 50:
        verdict = "WATCH"
    else:
        verdict = "AVOID CHASING"
    return {
        "score": total, "verdict": verdict,
        "parts": {"liquidity": round(liquidity), "momentum": round(momentum),
                  "stability": round(stability), "size": round(size)},
        "turnover_pct": round(turnover * 100, 2), "rel_vs_sol_pts": round(rel, 2),
        "range_pct": round(range_pct, 2) if range_pct is not None else None,
        "reasons": reasons, "flags": flags,
    }


DEMO = [  # Illustrative only — labelled DEMO SAMPLE in API + UI.
    {"id": "demo-alpha", "symbol": "dalpha", "name": "Demo Alpha (sample)", "current_price": 0.42,
     "market_cap": 48_000_000, "total_volume": 6_200_000, "high_24h": 0.45, "low_24h": 0.39,
     "price_change_percentage_24h_in_currency": 6.4, "price_change_percentage_7d_in_currency": 11.2, "image": ""},
    {"id": "demo-beta", "symbol": "dbeta", "name": "Demo Beta (sample)", "current_price": 0.018,
     "market_cap": 3_100_000, "total_volume": 19_000, "high_24h": 0.021, "low_24h": 0.016,
     "price_change_percentage_24h_in_currency": 24.0, "price_change_percentage_7d_in_currency": -31.0, "image": ""},
    {"id": "solana", "symbol": "sol", "name": "Solana (sample benchmark)", "current_price": 100.0,
     "market_cap": 50_000_000_000, "total_volume": 2_000_000_000, "high_24h": 104.0, "low_24h": 97.0,
     "price_change_percentage_24h_in_currency": -2.0, "price_change_percentage_7d_in_currency": -5.0, "image": ""},
]


def build_scan(force_demo=False):
    now = time.time()
    if not force_demo and _cache["payload"] and now - _cache["at"] < 60:
        return _cache["payload"]
    source, raw, error = "live", None, None
    if not force_demo:
        try:
            raw = cg_get("/coins/markets", {
                "vs_currency": "usd", "ids": ",".join(TOKEN_IDS), "per_page": 50,
                "price_change_percentage": "24h,7d", "sparkline": "true"})
            if not raw:
                raise ValueError("empty CoinGecko response")
        except Exception as e:  # network / rate limit -> honest demo fallback
            source, raw, error = "demo", DEMO, f"{type(e).__name__}: {e}"
    else:
        source, raw = "demo", DEMO
    bench = next((c for c in raw if c["id"] == BENCHMARK_ID), {})
    bench_24h = bench.get("price_change_percentage_24h_in_currency")
    if bench_24h is None:
        bench_24h = bench.get("price_change_percentage_24h") or 0
    tokens = []
    for c in raw:
        if c["id"] == BENCHMARK_ID:
            continue
        t = {k: c.get(k) for k in ("id", "symbol", "name", "image", "current_price",
             "market_cap", "total_volume", "high_24h", "low_24h", "market_cap_rank")}
        t["ch24"] = c.get("price_change_percentage_24h_in_currency", c.get("price_change_percentage_24h"))
        t["ch7"] = c.get("price_change_percentage_7d_in_currency")
        spark = (c.get("sparkline_in_7d") or {}).get("price") or []
        t["sparkline"] = [round(x, 8) for x in spark[::6]][-28:]
        t.update(score_token(c, bench_24h))
        tokens.append(t)
    tokens.sort(key=lambda x: -x["score"])
    payload = {"source": source, "error": error, "fetched_at": int(now),
               "benchmark": {"id": "solana", "ch24": bench_24h,
                             "price": bench.get("current_price")},
               "attribution": "Data by CoinGecko",
               "tokens": tokens}
    if source == "live":
        _cache.update(at=now, payload=payload)
    return payload


def token_detail(coin_id):
    """Solana identity check: mint address as returned by CoinGecko."""
    data = cg_get(f"/coins/{urllib.parse.quote(coin_id)}", {
        "localization": "false", "tickers": "false", "market_data": "true",
        "community_data": "false", "developer_data": "false"})
    platforms = data.get("platforms") or {}
    mint = platforms.get("solana") or None
    md = data.get("market_data") or {}
    return {"id": data.get("id"), "name": data.get("name"), "symbol": data.get("symbol"),
            "solana_mint": mint,
            "solscan_url": f"https://solscan.io/token/{mint}" if mint else None,
            "homepage": ((data.get("links") or {}).get("homepage") or [None])[0],
            "ath_change_pct": (md.get("ath_change_percentage") or {}).get("usd"),
            "attribution": "Data by CoinGecko"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(u.query)
        try:
            if u.path == "/api/health":
                return self.send_json({"ok": True, "app": "longtail-scout"})
            if u.path == "/api/scan":
                return self.send_json(build_scan(force_demo=q.get("demo") == ["1"]))
            if u.path.startswith("/api/token/"):
                return self.send_json(token_detail(u.path.split("/api/token/")[1]))
            name = "index.html" if u.path in ("/", "") else u.path.lstrip("/")
            f = (PUBLIC / name).resolve()
            if PUBLIC.resolve() not in f.parents and f != PUBLIC.resolve():
                return self.send_json({"error": "not found"}, 404)
            if not f.is_file():
                return self.send_json({"error": "not found"}, 404)
            body = f.read_bytes()
            ctype = "text/html; charset=utf-8" if f.suffix == ".html" else "text/plain"
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except Exception as e:
            self.send_json({"error": f"{type(e).__name__}: {e}"}, 502)


if __name__ == "__main__":
    print(f"LongTail Scout -> http://localhost:{PORT}  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
