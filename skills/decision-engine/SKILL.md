---
name: decision-engine
description: Run the deterministic rugshield-agent engine to decide REJECT/WATCH/BUY_PAPER with position sizing and pre-committed exits. The LLM explains; it never overrides gates.
---

# Decision engine

```bash
python3 -m rugshield_agent score token.json --config config.example.json --budget 100
python3 -m rugshield_agent simulate token.json --budget 100 --exit-price <hypothetical>
```

## Rules
- Any hard-gate failure = **REJECT**. Do not override, re-weight, or argue around it. If data is missing, fetch it or reject.
- Score < threshold = **WATCH** with a specific re-check trigger (e.g. liquidity ≥ $X, holders ≥ Y), not vague hope.
- **BUY_PAPER** includes position size from caps (risk % of budget, conviction scaling, max $ and % caps). Never increase size beyond engine output.
- State the exit plan before entry: stop-loss, take-profit tiers, trailing stop, time exit, daily caps.
- Account for fees + slippage in every PnL statement. A flat exit loses money; say so.
- Journal the decision and outcome, including rejects and watches, for the weekly scorecard.

## Making its own decision with given money
Given a budget, the agent may rank gate-passing candidates by score, allocate within caps, and paper-trade autonomously. Live money always requires human approval per trade in this version. "Maximize profit" means maximize expected value under the caps — never remove caps to chase a target.
