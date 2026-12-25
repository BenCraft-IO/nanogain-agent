---
name: rugpull-vet
description: Collect rugpull-risk evidence for a memecoin (liquidity, holders, authorities, LP, sellability) into the token JSON the deterministic engine gates on. Unknown means fail.
---

# Rugpull vet

No single score proves safety. Cross-check at least: DexScreener (pool liquidity, volume, age, market cap), RugCheck (risk flags, top holders, LP locked %, creator history), Jupiter quote (sellability probe + price impact for your size), Solana RPC/DAS (mint/freeze authority, top holders).

## Evidence checklist → token JSON fields
- `liquidity_usd`, `market_cap_usd`, `pair_age_minutes`, `volume_1h_usd`, `buys_1h`, `sells_1h`, `price_usd`
- `holders`, `top10_holder_pct`, `dev_holding_pct` (include bundled/related wallets when detectable)
- `lp_locked_or_burned_pct` — evidence required; unknown fails by default
- `mint_authority_revoked`, `freeze_authority_revoked` — verify on-chain, not from marketing
- `sellable`, `sell_price_impact_pct` — quote token→SOL at your intended size; no route or absurd impact = honeypot risk
- `has_socials`, `social_verified` — links resolve to active, genuine accounts (not copied/fake)
- `impersonation_risk` — copycat ticker/branding of a known coin or person
- `trend_score_0_100` from trend-research

## Red flags (report even if gates pass)
Creator history of rugs, liquidity that can be pulled in one transaction, volume ≫ liquidity (wash trading), holders that sold far more than they bought, socials created minutes ago, paid promotion presented as organic.

Record source + checked-at time for each field. Stale data (>15 min for a fast pair) must be refreshed before a decision.
