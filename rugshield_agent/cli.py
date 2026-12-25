"""CLI: score a token JSON, simulate a paper trade, emit approval intent."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine import Config, PaperPortfolio, evaluate_exit, execution_intent, score_token


def _load(path: str) -> dict:
    return json.loads(Path(path).read_text())


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="rugshield-agent", description="Paper-first memecoin decision engine. No live execution.")
    sub = p.add_subparsers(dest="cmd", required=True)

    for name in ("score", "intent", "simulate"):
        sp = sub.add_parser(name)
        sp.add_argument("token_json")
        sp.add_argument("--config", default=None, help="config JSON (see config.example.json)")
        sp.add_argument("--budget", type=float, default=None)
        if name == "simulate":
            sp.add_argument("--exit-price", type=float, required=True, help="hypothetical exit price USD")
            sp.add_argument("--hold-minutes", type=float, default=60.0)

    args = p.parse_args(argv)
    token = _load(args.token_json)
    cfg = Config.from_file(args.config) if args.config else Config()
    if args.budget is not None:
        cfg.budget_usd = args.budget

    decision = score_token(token, cfg)

    if args.cmd == "score":
        print(json.dumps(decision.to_dict(), indent=2))
        return 0
    if args.cmd == "intent":
        print(json.dumps(execution_intent(token, decision), indent=2))
        return 0

    # simulate
    pf = PaperPortfolio(cfg)
    buy = pf.buy(token, decision)
    out: dict = {"decision": decision.to_dict(), "buy": buy}
    if buy.get("ok"):
        mint = str(token.get("mint", "UNKNOWN"))
        pos = pf.positions[mint]
        pos.opened_at -= args.hold_minutes * 60.0
        exit_check = evaluate_exit(pos, args.exit_price, cfg)
        out["exit_check"] = exit_check
        if exit_check["action"] in ("SELL_ALL", "SELL_PARTIAL"):
            out["sell"] = pf.sell(mint, args.exit_price,
                                  exit_check["sell_pct_of_remaining"], exit_check["reason"])
        else:
            out["sell"] = pf.sell(mint, args.exit_price, 100.0, "simulation end (forced close for accounting)")
    out["portfolio"] = pf.summary()
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
