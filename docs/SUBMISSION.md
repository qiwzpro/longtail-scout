# Submission draft — Long Tail: AI Agents with CoinGecko Data
<!-- DRAFT ONLY. Do not submit / publish repo / upload video without user approval. -->

- **Project name:** LongTail Scout
- **One-line pitch:** A grounded research agent that scans Solana's long tail with CoinGecko data, benchmarks every token against SOL, and tells small traders what to investigate, watch, or not chase — with every number traceable.
- **Track:** AI Agents with CoinGecko Data (one project, one track)
- **Live app / demo link:** [TO FILL after deploy — or link the public repo if no hosted demo]
- **Public GitHub repo:** [TO FILL after user approves publishing]
- **Demo video (≤3 min, YouTube/Loom/X, anyone with link):** [TO FILL after recording — script in DEMO_SCRIPT.md]
- **X handles of team members:** [TO FILL — user handle; build-in-public post tagging @coingecko_api and @superteam is suggested by the listing, not done yet]

## How CoinGecko API is used
CoinGecko is the sole market-data source driving the agent: `/coins/markets`
(price, market cap, 24h volume, 24h/7d change, 24h range, 7d sparkline) for
the 17-token Solana scan, and `/coins/{id}` to resolve each token's Solana
mint. Scores, verdicts, flags and the agent brief are computed only from
those fields. "Data by CoinGecko" attribution is shown in the UI.

## How Solana is used
Solana-ecosystem token universe benchmarked against SOL (relative strength vs
SOL, not just USD); per-token Solana mint resolved from CoinGecko platform
data with Solscan deep link for onchain verification. Research/monitoring
agent — no wallet connection, no fund movement, by design.

## What was built during the hackathon
Entire project built 11 Dec 2026 inside the 1–15 Dec window: scoring engine,
agent brief, decision log, Solana mint check, UI, tests, screenshots.

## Verified submission requirements (listing page, read 11 Dec 2026)
- Live app/demo link (or repo link if no UI) — we have UI, deploy pending approval
- Public GitHub repo — pending user approval to publish
- Demo video ≤3 minutes (YouTube/Loom/X), viewable by anyone with link — script ready, not recorded/uploaded
- README with setup steps, .env.example (no real keys), "How CoinGecko API is used", "How Solana is used", 2–4 screenshots/GIFs — done (desktop + mobile screenshots in docs/screenshots/)
- CoinGecko attribution wherever data is shown — done in UI + README
- Eligibility: built during hackathon; one project one track; CoinGecko data core; Solana use required; never commit API keys; fabricated results = out
- Judging: usefulness, CoinGecko data at work, execution (judge can run from README), Solana integration, design + 3-minute demo story; track lens: acts reliably on its own, answers grounded in data
- Analyst access claim form deadline 12 Dec 23:59 UTC (tally.so link on listing) — USER TASK, not claimed by agent
- Prizes this track: 1st $3,000 USDC + 1yr Lite plan ($5,988 value); 2nd $2,000 + Lite; 3rd $1,250 + Lite; 4th/5th Analyst plan ($1,548 value, NO cash). Plan is non-transferable subscription, not cash.
- Deadline: build window ends 15 Dec 2026 (secondary sources say 15 Dec 23:59 UTC; listing page text fetched did not show absolute time — re-verify on listing before submitting). Results 22 Dec.
