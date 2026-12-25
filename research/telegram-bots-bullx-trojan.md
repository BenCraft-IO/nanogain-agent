# BullX / Trojan research (2026-12-25)

## BullX (@BullXNeoBot)
- Telegram login + web terminal, generated wallets, Pump Vision new/graduating/graduated, filters, bubble maps, sniper/audit panels, limit/DCA/auto-sell, wallet tracking, multi-wallet.
- Fee reported ~1% (0.9% referral). Trading reported paused since 2026-06-01; verify live before relying.
- Custody ambiguity in sources: exportable keys, but bot-generated hot wallet. Treat as custodial-adjacent until exported; trading-only funds.

## Trojan (@solana_trojanbot older, @trojan current docs)
- Paste contract -> token/audit panel, market/limit/DCA, auto buy/sell profiles, copy trade, sniper/migration, MEV protection/tips, sell protection, confirm trades, portfolio/watchlist/trending.
- Fee 1%, 20% cashback in bot (~0.8% effective), plus priority/Jito/venue fees.
- Hot wallet, keys encrypted/stored and exportable; Secure Action Password/2FA. Trading-only wallet, sweep profits.

## RugShield Telegram bot plan (100% working = reliable, not profit)
Phase 1 paper bot: /start /scan <mint> /trending /paper buy|sell /positions /pnl /settings /kill. DexScreener+RugCheck+Jupiter quote+RPC checks, deterministic gates, journal.
Phase 2 alerts: new pairs/graduations, wallet tracking, limit/TP/SL/trailing/time alerts, copy-trade signals (no auto execution).
Phase 3 human-approved execution: unsigned intent/deep link, user signs in own wallet; confirm screen with fees/slippage/impact.
Phase 4 optional capped autonomous: isolated burner wallet or policy API only, per-trade/daily caps in server code, allowlist venues, kill switch, audit log, key in KMS/HSM/env secret never repo/chat, withdrawal disabled if provider supports.
Infra: Telegram webhook, queue/workers for orders/copy/sniper/alerts, Postgres, Redis, Solana RPC websocket/gRPC, Jupiter/PumpSwap routing, Jito tips, idempotency keys, tx confirmation/retry limits, rate limits, monitoring/backups.
Tests: unit gates, paper replay, devnet, tiny live canary, failure drills (RPC down, stale price, failed tx, duplicate update), security review before public money.
Never: seed phrase in Telegram, main wallet, leverage default, wash/pump-dump/front-run, profit guarantee.
