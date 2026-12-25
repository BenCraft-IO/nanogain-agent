# rugshield-agent — operating plan

Goal: **maximize expected profit under hard loss caps.** No guarantee; most memecoins fail, so the edge is selection + sizing + exits + fees discipline, not prediction magic.

## Best inputs kept

- Filter new pairs, then vet liquidity/holders/authorities/LP/sellability/socials; filters make a watchlist, not safety proof.
- Narrative/trend is one signal, never the decision.
- Deterministic rules, small size, staged exits, fee/trade-count caps, kill switch.
- Paper first, journal everything, measure before live money.
- See `BUILD-PLAN.md` for the strong-agent roadmap.

## The engine

```
trend-research (LLM) ──► candidate + evidence + trend_score
rugpull-vet   (LLM+APIs) ──► token JSON (liquidity, holders, authorities, LP, sellability…)
decision-engine (Python) ──► REJECT / WATCH / BUY_PAPER + size + exit plan
execution-guard ──► paper journal, or human-approval intent JSON (never signs)
journal review ──► weekly scorecard: win rate, avg win/loss, fees, gate failures, rule breaks
```

### Scoring (0–100, only after all hard gates pass)
Trend 30 · liquidity depth 20 · holder distribution 20 · buy/sell momentum quality 15 · verified socials 15. Buy threshold 65.

### Position sizing
Risk-per-trade % of budget, scaled by conviction, capped by max position $ and % of budget. Default: $100 budget → ≤$5/trade. Small accounts: fees/slippage are a real % — if size < $1, skip.

### Exits (pre-committed)
Stop −35% · TP tiers +50/+150/+400% · trailing −30% from peak after +50% · 24h time exit · daily loss/trade caps stop the day.

### Expected-value honesty
With a −35% stop and staged TPs, the system needs occasional multi-x winners to pay for many small losses. Paper-trade at least 30–50 decisions and measure: hit rate, average win vs loss, fee drag, and whether gates actually filtered rugs. Only then consider tiny live size with human approval per trade.

## Roadmap
- v0.1 (this): skills + deterministic engine + paper portfolio + CLI + tests
- v0.2: data fetchers (DexScreener/RugCheck/Jupiter/RPC) producing token JSON, with caching + rate limits
- v0.3: trend scanner producing ranked candidates with source citations and fake-engagement checks
- v0.4: backtest/replay on recorded snapshots; weekly scorecard generator
- Later, only with evidence: human-approved live intent → optional capped policy-wallet adapter (separate, audited, opt-in)

## Non-goals
No pump-and-dump, wash trading, front-running, self-referral, copycat/impersonation coins, leverage by default, influencer-mention auto-buy, or profit guarantees.
