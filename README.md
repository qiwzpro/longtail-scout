# LongTail Scout — a grounded Solana research agent

**Long Tail hackathon (CoinGecko API × Superteam), AI Agents track. Built 11 Dec 2026, inside the 1–15 Dec build window. New project, built from scratch for this hackathon.**

Small traders don't lose money on Solana's long tail because they lack charts.
They lose it chasing vertical candles in thin tokens they cannot exit, with no
record of why they entered. LongTail Scout is an autonomous research agent that
scans Solana-ecosystem tokens, benchmarks every one against SOL, and answers
three questions with traceable numbers: *what is worth investigating, what
should I only watch, and what must I not chase right now?*

It never trades, never promises profit, and never invents a figure. Every
reason on every card is computed from a CoinGecko field shown next to it.

**Live demo:** https://qiwzpro.github.io/longtail-scout/ — static build, fetches CoinGecko
directly from your browser (labelled DEMO SAMPLE fallback if the API is unreachable).
**Repo:** https://github.com/qiwzpro/longtail-scout

![Desktop](docs/screenshots/desktop.png)
![Mobile](docs/screenshots/mobile.png)

## Run it (judge path, no dependencies)

Requires Python 3.10+. No pip install, no build step.

```bash
git clone https://github.com/qiwzpro/longtail-scout.git && cd longtail-scout
python3 server.py
# open http://localhost:8765
```

The scan runs automatically on load. Without an API key it uses the public
CoinGecko API (rate-limited, cached 60s server-side). If the API is
unreachable, the UI switches to a **clearly labelled DEMO SAMPLE** — sample
numbers are never presented as live.

Optional key (higher limits / Analyst endpoints): copy `.env.example` to
`.env`, set `COINGECKO_API_KEY` and `COINGECKO_PLAN=demo|pro`, export them,
restart. **Never commit a real key.**

Tests: `python3 tests/test_scoring.py` (3 tests, stdlib only).

## How the agent works

1. **Scan** — fetches 17 Solana-ecosystem tokens + SOL benchmark from
   CoinGecko `/coins/markets` (price, market cap, 24h volume, 24h/7d change,
   24h high/low, 7d sparkline).
2. **Score (0–100, deterministic and explainable)** —
   Liquidity 34% (log volume + volume/market-cap turnover),
   Momentum quality 26% (24h move relative to SOL, vertical moves penalised),
   Stability 22% (24h range, 7d drawdown), Size 18% (long-tail sweet spot).
3. **Verdict + flags** — INVESTIGATE (≥68, no chase/thin-liquidity flag),
   WATCH (≥50), otherwise AVOID CHASING. Flags fire on thin turnover (<1%),
   extreme turnover (>45%), vertical 24h moves (>+18%), 7d drawdowns
   (<−25%) and micro market caps (<$5M).
4. **Agent brief** — one paragraph: what to investigate first, what not to
   chase, and "nothing clears the bar" when that is the honest answer.
5. **Decision log** — log a verdict + price before acting (browser
   localStorage), export JSON, audit the agent later.
6. **Solana identity check** — per token, asks CoinGecko `/coins/{id}` for
   its Solana mint and links to Solscan. If CoinGecko returns no mint, the
   agent says so instead of inventing an address.

## How CoinGecko API is used

CoinGecko is the product's only market-data source and drives every score:
`/coins/markets` for the scan (including `price_change_percentage=24h,7d`
and `sparkline=true`) and `/coins/{id}` for Solana mint identity. Attribution
"Data by CoinGecko" is shown in the UI wherever data appears. With a
hackathon Analyst key the same code path gains higher limits; onchain pool
endpoints (megafilter) are the planned next data layer.

## How Solana is used

The tracked universe is Solana-ecosystem tokens, benchmarked against SOL;
relative strength is measured versus SOL, not USD alone. Each token's Solana
mint address is resolved from CoinGecko platform data and deep-linked to
Solscan for onchain verification. The agent is research/monitoring only — it
does not connect a wallet or move funds, by design.

## Architecture

```
index.html           static live demo (GitHub Pages): same scoring, CoinGecko fetched client-side
server.py            stdlib HTTP server + CoinGecko client + scoring engine
public/index.html    single-file UI (no build step)
tests/test_scoring.py
docs/                submission draft, demo script, screenshots
```

## Honest limitations

- Market-cap/volume data is aggregated, not pool-level; a token can look
  liquid in aggregate while a specific Solana pool is thin. Pool-level checks
  need Analyst onchain endpoints.
- Scores are a transparent heuristic, not a prediction. Past momentum is
  shown as context, never as a promise.
- Public API rate limits apply without a key; the 60s cache keeps a judge
  session well inside them.

Data by CoinGecko. Not financial advice.
