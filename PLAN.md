# rugshield-agent — operating plan

Goal: **maximize expected profit under hard loss caps.** No guarantee; most memecoins fail, so the edge is selection + sizing + exits + fees discipline, not prediction magic.

## What the research taught us (`research/`)

1. **DexScreener method video:** filter new pairs → vet (RugCheck, holders, liquidity, socials) → small entries → staged exits at market-cap milestones. Filters make a watchlist, not a safety proof.
2. **Persona-agent video:** an OpenClaw "Alex Becker" agent picked tokens by narrative with no scoring formula, no sell/stop/rugpull rules, no key safeguards, no verified results. Lesson: narrative/persona is *one signal*, never the decision.
3. **$10k overnight OpenClaw video:** free-form agent strategy → 90 trades, $1,000 sleeve ≈ −97%, fees ate the account; the $10k sleeve made +$23. Creator's own fix: feed bots a preselected human strategy. Lesson: deterministic rules, trade-count and fee caps, isolated capped wallet, kill switch.
4. **OpenClaw skill ecosystem:** many trading skills demand a local wallet secret and can bypass their own gates in "full AI control" mode; security scans flag remote-script execution and credential risks. Safer pattern: scoped policy wallet / human-approved unsigned intent, paper first, audit log.
5. **Tournament reality:** pump.fun's Christmas Comp paid 30 of 50,000+ entrants; top-30 cutoff ≈ $20k PnL on a $10k scoring balance. Big earners use big capital, speed, and attention (callout/creator/referral fees). A small account cannot copy size — it can copy risk management and build audience/trust.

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
