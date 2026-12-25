# rugshield-agent 🛡️

A paper-first agent skill engine for OpenClaw or any AgentSkills-compatible agent to research trending memecoins, vet rugpull risk, and decide **buy (paper) / watch / reject** — maximizing expected profit under hard loss caps, never promising profit.

## Agent, follow this GitHub and work

```text
Agent, follow this GitHub and work: https://github.com/BenCraft-IO/rugshield-agent
Read README.md, SKILL.md, PLAN.md and BUILD-PLAN.md first. Paper-trade by default, never ask for seed phrase/private key, never sign transactions, obey every hard gate/cap/exit rule, journal every decision. First ask admin setup questions from SETUP-GUIDE.md.
```

OpenClaw: `openclaw skills install git:BenCraft-IO/rugshield-agent` — full start guide: [AGENT-START.md](AGENT-START.md)

> Most memecoins go to zero. This tool's job is to say **no** most of the time, size small when it says yes, and exit by rule instead of emotion. See [DISCLAIMER.md](DISCLAIMER.md).

## Design: LLM researches, code decides

Design rule: agents given free-form strategy and wallet keys overtrade and pay huge fees. RugShield keeps narrative as one signal and puts deterministic gates, caps and exits in code.

So rugshield-agent splits the job:

| Layer | Who | Job |
|---|---|---|
| Trend research | LLM skill | Find narratives early, grade source quality, flag fake engagement |
| Rugpull vetting | LLM skill + data APIs | Collect liquidity/holders/authorities/LP/sellability evidence |
| Decision | **Deterministic Python** | Hard gates + score + position size. LLM cannot override a failed gate |
| Execution | Human | Paper by default. Live = human reviews an intent JSON and signs in their own wallet |
| Journal | Code | Every decision/outcome logged, no cherry-picking |

**There is no signing code in this repo. No private keys, no seed phrases, ever.**

## Quick start

```bash
python3 -m rugshield_agent score examples/sample-token.json
python3 -m rugshield_agent simulate examples/sample-token.json --budget 100 --exit-price 0.0008
python3 -m rugshield_agent intent examples/sample-token.json --config config.example.json
python3 -m unittest discover -s tests -v
```

Python 3.10+, standard library only.

## Hard gates (any failure = REJECT)

Liquidity, market-cap range, holder count, top-10 concentration, dev holding, LP locked/burned evidence, mint + freeze authority revoked, sellability probe, sell price impact, pair age window, 1h volume, volume/liquidity wash-trading smell test, impersonation flag, kill switch. Defaults in `config.example.json` — tune them, but understand every loosened gate is bought with rugpull risk.

## Exit rules (decided before entry)

- Stop-loss −35%
- Take-profit tiers: +50% sell 40%, +150% sell 35%, +400% sell 25% (of original)
- Trailing stop: after +50% peak, exit rest on −30% from peak
- Time exit: 24h max hold
- Daily caps: max trades, max daily loss, max open positions — hit a cap, stop for the day

## Skills

- `SKILL.md` (root) — OpenClaw entry skill: `rugshield-agent`
- `skills/trend-research/` — internet/X/Telegram/DexScreener trend + narrative research
- `skills/rugpull-vet/` — evidence checklist (DexScreener, RugCheck, Jupiter quote, Solana RPC)
- `skills/decision-engine/` — how the agent must use the deterministic engine
- `skills/execution-guard/` — paper default, human-approval intent, wallet safety

Install (OpenClaw): `openclaw skills install git:BenCraft-IO/rugshield-agent` or copy this folder into `<workspace>/skills/rugshield-agent/`. Read every skill file before enabling — third-party skills are untrusted code, including this one.

## Modes

1. **Paper** (default) — simulate, journal, review weekly.
2. **Suggest** — agent proposes, human decides.
3. **Human-approved live** — human signs each trade in their own wallet.
4. Capped autonomous — *not implemented here.* If you build it, use an isolated capped wallet or policy API with per-tx/daily limits, never your main wallet or seed phrase. See [SECURITY.md](SECURITY.md).

## Plan

See [BOT-SPEC.md](BOT-SPEC.md) for Telegram bot design. See [PLAN.md](PLAN.md) for the profit-maximizing operating plan, research synthesis, and roadmap.

## License

MIT — see [LICENSE](LICENSE). Not financial advice.
