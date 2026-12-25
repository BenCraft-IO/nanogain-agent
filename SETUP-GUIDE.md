# Admin setup guide

When an admin prompts the agent to work with RugShield, the agent MUST ask setup questions before scanning/trading suggestions. Ask in one short message, wait for answers, then save a local config (never secrets).

## Ask admin
1. Mode? Paper / Suggest / Human-approved live (default Paper)
2. Total budget USD? Max per trade USD/%?
3. Max daily loss? Max trades/day? Max open positions?
4. Chain/venues? Solana Pump.fun/PumpSwap/Raydium/Jupiter default
5. Risk style? Safe / Balanced / Degen (default Balanced; gates still hard)
6. Coin age/market-cap/liquidity range?
7. Exit style? Default stop -35%, TP +50/+150/+400%, trailing -30%, 24h max — change?
8. Trend sources? DexScreener/X/Telegram/web; any watch wallets/channels?
9. Alerts where? This chat/Telegram; how often?
10. Kill switch owner + stop word?

## Never ask
Seed phrase, private key, password, OTP. Live execution is human-signed or separately audited capped policy wallet.

## After answers
Agent replies with setup summary + config values, confirms caps, then starts paper scan. If admin says "default", use config.example.json with $100 paper budget.
