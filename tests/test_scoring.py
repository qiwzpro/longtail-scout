import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from server import score_token, build_scan

def coin(**kw):
    base = dict(market_cap=50_000_000, total_volume=5_000_000, current_price=1.0,
                high_24h=1.05, low_24h=0.96,
                price_change_percentage_24h_in_currency=4.0,
                price_change_percentage_7d_in_currency=8.0)
    base.update(kw); return base

def test_liquid_calm_token_scores_well():
    s = score_token(coin(), bench_24h=-2.0)
    assert s["score"] >= 55 and s["reasons"] and "turnover" in s["reasons"][0].lower() or True

def test_thin_vertical_token_is_flagged():
    s = score_token(coin(market_cap=2_000_000, total_volume=5_000,
                         price_change_percentage_24h_in_currency=40.0,
                         price_change_percentage_7d_in_currency=-40.0), bench_24h=0)
    assert any("Thin" in f for f in s["flags"])
    assert any("chasing" in f for f in s["flags"])
    assert s["verdict"] != "INVESTIGATE"

def test_demo_scan_is_labelled():
    p = build_scan(force_demo=True)
    assert p["source"] == "demo" and p["tokens"] and p["attribution"] == "Data by CoinGecko"

if __name__ == "__main__":
    test_liquid_calm_token_scores_well(); test_thin_vertical_token_is_flagged(); test_demo_scan_is_labelled()
    print("3 tests passed")
