# RugShield strong-agent build plan

Principle: LLM finds/explains; deterministic code decides; human/policy wallet executes. Profit is an outcome to measure, never promise.

## Best inputs kept
- Filter first: liquidity, age, volume quality, holders, social proof; filters create watchlist, not safety.
- Vet hard: mint/freeze authority, LP locked/burned evidence, top holders/dev/bundles, sellability + price impact, impersonation.
- Narrative/trend is one signal only; verify mint from primary source, fake engagement checks.
- Small size, staged exits, pre-committed stop/trailing/time exit.
- Fee/slippage/trade-count caps; overtrading destroys edge.
- Paper first, journal every decision with rationale, weekly scorecard, strategy versioning.
- Strategy tournament: run competing sleeves in paper, promote only with enough sample; avoid survivorship bias.
- Concentrate only on strongest verified signal within caps; never unattended leverage.
- Core/satellite sizing: most capital stays safe/core, small satellite for memecoin risk; no-trade is a valid position.
- Autonomous keys, if ever used: trade-only, no withdrawal, segregated capped account, kill switch.
- Telegram UX: paste mint -> audit card -> paper/confirm; limit/DCA/TP/SL/copy signals, wallet tracking, alerts.
- No seed/private key in chat/repo/Telegram; isolated capped wallet/policy API only for autonomous mode.

## Build phases
1. Data layer: DexScreener, RugCheck, Jupiter quote, Solana RPC/DAS fetchers; cache, rate limit, stale-data rejection, snapshot recorder.
2. Trend scanner: X/Telegram/web/DexScreener, source scoring, duplicate/impersonation detection, ranked candidates with evidence timestamps.
3. Decision v2: calibrated score from paper outcomes, expected-value estimate, correlation/open-position limits, cooldown after losses.
4. Paper arena: multiple strategy sleeves, replay/backtest on snapshots, fee/slippage model, 30-50+ decisions before live discussion.
5. Telegram bot (see `BOT-SPEC.md`): instant buy/sell, Trading/Open Orders lists, Refresh button, price-drop/up alerts, Solana+BSC+Base+TON/GRAM; /scan /trending /paper /positions /pnl /settings /kill; workers for alerts, limit/TP/SL/trailing, wallet tracking, copy signals.
6. Human-approved execution: unsigned intent/deep link, confirm card with route/fees/impact, user signs.
7. Optional capped autonomous: policy wallet, per-trade/daily caps in server code, venue allowlist, kill switch, audit log, KMS/HSM secrets, withdrawal limits.
8. Reliability: idempotency, tx confirmation/retry limits, RPC failover, queue workers, Postgres/Redis, monitoring, backups, failure drills, security review.

## Quality gates
Unit tests for every gate/cap/exit; replay tests; devnet; tiny canary only after paper evidence; no live mode if data stale, sellability unknown, or caps missing.
