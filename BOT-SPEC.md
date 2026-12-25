# RugShield Telegram bot spec

Design merge: BullX terminal/Pump Vision + Trojan paste-contract speed, with RugShield audit brain.

## Networks
Solana (SOL), BNB Smart Chain (BSC), Base, TON/GRAM. Each network: own wallet, venues, explorer, gas/priority settings, rug checks adapted per chain. Start Solana, then BSC/Base EVM, then TON.

## Instant buy/sell
- Paste mint/contract/link -> instant audit card with Buy presets (0.1/0.5/1 SOL or $), Sell 25/50/75/100%, custom amount.
- One-tap after confirm setting; slippage, priority fee/tip, MEV protection, price-impact warning.
- Fast route: Jupiter/PumpSwap/Raydium (Solana), PancakeSwap (BSC), Uniswap/Aerodrome (Base), STON.fi/DeDust (TON).
- Pre-checks cached, quote refresh, tx status push, failed-tx reason + retry limit.
- Power = speed + reliability, never bypass rug gates/caps. Paper mode same buttons.

## Open trades / orders
- `📈 Trading` list: open positions, entry, current price, PnL %, size, stop/TP, age.
- `📋 Open Orders`: limit/DCA/TP/SL/trailing/copy orders, cancel/edit.
- `🔄 Refresh` button on every card/list: live price, PnL, liquidity, holders, audit changes.
- Price-drop alerts for open trades: -10/-20/-35% default, custom; also price-up/TP alerts, liquidity-drop/rug warning, graduation/migration alert.
- Auto-sell profiles per position, sell protection confirm for >75%.

## Screens
Home: Trending | New Pairs | Graduating | Trading | Open Orders | Wallet | Settings | Kill
Token card: price/mcap/liquidity/holders/audit score/gates, chart link, Buy/Sell, Limit/DCA, TP/SL, Refresh, Watch.
Settings: mode, budget/caps, slippage, priority/tip, MEV, confirm trades, alerts, network.

## Safety
No seed/private key in Telegram. Paper default. Live human-signed or capped policy/burner wallet, trade-only/no-withdrawal where possible, daily caps, kill switch, audit log.
