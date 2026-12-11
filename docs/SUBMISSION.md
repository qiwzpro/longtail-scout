# Submission — Long Tail: AI Agents with CoinGecko Data

- **Project name:** LongTail Scout
- **One-line pitch:** A grounded research agent that scans Solana's long tail with CoinGecko data, benchmarks every token against SOL, and tells small traders what to investigate, watch, or not chase — with every number traceable.
- **Track:** AI Agents with CoinGecko Data (one project, one track)
- **Live app / demo link:** https://qiwzpro.github.io/longtail-scout/
- **Public GitHub repo:** https://github.com/qiwzpro/longtail-scout
- **Demo video (≤3 min):** local file `demo/longtail-scout-demo.mp4` (1:39, 1920×1080) — parent uploads to YouTube, then paste the public link here / in the form.
- **Superteam Earn profile:** https://superteam.fun/earn/t/qiw
- **X handles of team members:** (none provided — leave blank in the form)

## Video title (ready to upload)
LongTail Scout — a grounded Solana research agent (CoinGecko × Superteam Long Tail demo)

## Video description (ready to paste)
LongTail Scout scans 17 Solana-ecosystem tokens with live CoinGecko data, benchmarks every token against SOL, and gives a traceable verdict: INVESTIGATE, WATCH, or AVOID CHASING. Every reason on every card is computed from a CoinGecko field shown next to it. It logs decisions for later audit and verifies each token's Solana mint via CoinGecko + Solscan. It never trades and never promises profit.

Live demo: https://qiwzpro.github.io/longtail-scout/
Repo: https://github.com/qiwzpro/longtail-scout
Built during the Long Tail hackathon (1–15 Dec 2026), AI Agents track.
Data by CoinGecko. Not financial advice.

## How CoinGecko API is used
CoinGecko is the sole market-data source driving the agent: `/coins/markets`
(price, market cap, 24h volume, 24h/7d change, 24h range, 7d sparkline) for
the 17-token Solana scan, and `/coins/{id}` to resolve each token's Solana
mint. Scores, verdicts, flags and the agent brief are computed only from
those fields. The live demo fetches CoinGecko directly from the browser
(labelled DEMO SAMPLE fallback if the API is unreachable); the local Python
server uses the same endpoints with an optional Analyst/demo key from env.
"Data by CoinGecko" attribution is shown in the UI wherever data appears.

## How Solana is used
Solana-ecosystem token universe benchmarked against SOL (relative strength vs
SOL, not just USD); per-token Solana mint resolved from CoinGecko platform
data with a Solscan deep link for onchain verification. Research/monitoring
agent — no wallet connection, no fund movement, by design.

## What was built during the hackathon
Entire project built 11 Dec 2026 inside the 1–15 Dec window: scoring engine
(Python + static JS port), agent brief, decision log, Solana mint check, UI,
tests, screenshots, live demo, demo video.

## Verified requirements / status (11 Dec 2026)
- Live app/demo link — DONE, verified loading with LIVE CoinGecko data (17 tokens)
- Public GitHub repo — DONE, https://github.com/qiwzpro/longtail-scout
- Demo video ≤3 minutes — DONE locally (1:39), upload pending (parent, via user's browser)
- README setup + .env.example (no real keys) + How CoinGecko / How Solana + screenshots — DONE
- CoinGecko attribution — DONE in UI, README, video end card
- Analyst access claim — SUBMITTED by user approval 11 Dec; key arrives by email, never commit it
- Deadline: submit project via Superteam Earn by 15 Dec 2026, 23:59 UTC. Results 22 Dec.
- Prizes this track: 1st $3,000 USDC + Lite plan; 2nd $2,000 + Lite; 3rd $1,250 + Lite; 4th/5th Analyst plan only (no cash).
