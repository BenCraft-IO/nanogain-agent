# Agent start — copy, paste, work

Give any agent this one prompt:

```text
Agent, follow this GitHub and work: https://github.com/BenCraft-IO/rugshield-agent
Read README.md, SKILL.md, PLAN.md and BUILD-PLAN.md first. Install/use it as your memecoin research + rugpull-vet + decision skill. Paper-trade by default, never ask for seed phrase/private key, never sign transactions, obey every hard gate/cap/exit rule, journal every decision, first ask admin setup questions from SETUP-GUIDE.md, and report REJECT/WATCH/BUY_PAPER with evidence timestamps.
```

## OpenClaw
```bash
openclaw skills install git:BenCraft-IO/rugshield-agent
```
Then tell OpenClaw the prompt above. If Git install is unavailable, clone/copy this repo into `<workspace>/skills/rugshield-agent/`.

## Any other agent
Clone the repo, read `SKILL.md`, then run:
```bash
python3 -m rugshield_agent score examples/sample-token.json
python3 -m unittest discover -s tests -v
```
Use `skills/trend-research`, `skills/rugpull-vet`, `skills/decision-engine`, `skills/execution-guard` in that order.

## Human rules
Read the skill before enabling. Paper first. Live money only by human signing in own wallet, or a separately audited capped policy wallet. No profit guarantee.
