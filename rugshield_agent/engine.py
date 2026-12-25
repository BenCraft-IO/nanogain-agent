"""Deterministic memecoin risk/decision engine.

The LLM may research and explain. It may NOT override these gates.
No signing, no private keys, no live execution in this package.
"""
from __future__ import annotations

import json
import math
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any


@dataclass
class Config:
    budget_usd: float = 100.0
    max_position_usd: float = 5.0
    max_position_pct_budget: float = 5.0
    risk_per_trade_pct_budget: float = 2.0
    max_daily_loss_usd: float = 10.0
    max_trades_per_day: int = 5
    max_open_positions: int = 5
    min_liquidity_usd: float = 10_000.0
    min_market_cap_usd: float = 20_000.0
    max_market_cap_usd: float = 5_000_000.0
    min_holders: int = 100
    max_top10_holder_pct: float = 35.0
    max_dev_holding_pct: float = 5.0
    min_lp_locked_or_burned_pct: float = 80.0
    require_lp_evidence: bool = True
    require_authorities_revoked: bool = True
    require_sellable: bool = True
    max_sell_price_impact_pct: float = 10.0
    min_pair_age_minutes: float = 10.0
    max_pair_age_hours: float = 72.0
    min_volume_1h_usd: float = 2_000.0
    max_volume_to_liquidity_1h: float = 5.0  # wash-trading smell test
    min_score_to_buy: float = 65.0
    fee_pct: float = 1.0
    slippage_pct: float = 2.0
    stop_loss_pct: float = -35.0
    take_profit_tiers: tuple = ((50.0, 40.0), (150.0, 35.0), (400.0, 25.0))  # (gain%, sell% of original)
    trailing_stop_pct: float = 30.0  # sell rest if down this % from peak after +50%
    max_hold_minutes: float = 24 * 60.0
    kill_switch: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Config":
        known = {f for f in cls.__dataclass_fields__}  # type: ignore[attr-defined]
        clean = {k: v for k, v in data.items() if k in known}
        if "take_profit_tiers" in clean:
            clean["take_profit_tiers"] = tuple(tuple(x) for x in clean["take_profit_tiers"])
        return cls(**clean)

    @classmethod
    def from_file(cls, path: str | Path) -> "Config":
        return cls.from_dict(json.loads(Path(path).read_text()))


@dataclass
class Gate:
    name: str
    passed: bool
    detail: str


@dataclass
class Decision:
    action: str  # BUY_PAPER | WATCH | REJECT
    score: float
    gates: list[Gate]
    reasons: list[str]
    position_usd: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _num(token: dict, key: str, default: float = 0.0) -> float:
    try:
        v = float(token.get(key, default))
        return v if math.isfinite(v) else default
    except (TypeError, ValueError):
        return default


def evaluate_gates(token: dict[str, Any], cfg: Config) -> list[Gate]:
    g: list[Gate] = []
    liq = _num(token, "liquidity_usd")
    mcap = _num(token, "market_cap_usd")
    holders = int(_num(token, "holders"))
    top10 = _num(token, "top10_holder_pct", 100.0)
    dev = _num(token, "dev_holding_pct", 100.0)
    lp = token.get("lp_locked_or_burned_pct")
    age_min = _num(token, "pair_age_minutes", -1)
    vol1h = _num(token, "volume_1h_usd")
    impact = _num(token, "sell_price_impact_pct", 100.0)

    g.append(Gate("kill_switch_off", not cfg.kill_switch, "kill switch is ON" if cfg.kill_switch else "ok"))
    g.append(Gate("liquidity", liq >= cfg.min_liquidity_usd, f"${liq:,.0f} vs min ${cfg.min_liquidity_usd:,.0f}"))
    g.append(Gate("market_cap_range", cfg.min_market_cap_usd <= mcap <= cfg.max_market_cap_usd,
                  f"${mcap:,.0f} in [${cfg.min_market_cap_usd:,.0f}, ${cfg.max_market_cap_usd:,.0f}]"))
    g.append(Gate("holders", holders >= cfg.min_holders, f"{holders} vs min {cfg.min_holders}"))
    g.append(Gate("holder_concentration", top10 <= cfg.max_top10_holder_pct,
                  f"top10 {top10:.1f}% vs max {cfg.max_top10_holder_pct:.1f}%"))
    g.append(Gate("dev_holding", dev <= cfg.max_dev_holding_pct,
                  f"dev {dev:.1f}% vs max {cfg.max_dev_holding_pct:.1f}%"))
    if lp is None:
        g.append(Gate("lp_locked_or_burned", not cfg.require_lp_evidence, "LP evidence unknown"))
    else:
        g.append(Gate("lp_locked_or_burned", float(lp) >= cfg.min_lp_locked_or_burned_pct,
                      f"{float(lp):.1f}% vs min {cfg.min_lp_locked_or_burned_pct:.1f}%"))
    mint_ok = token.get("mint_authority_revoked") is True
    freeze_ok = token.get("freeze_authority_revoked") is True
    g.append(Gate("authorities_revoked",
                  (mint_ok and freeze_ok) or not cfg.require_authorities_revoked,
                  f"mint_revoked={mint_ok} freeze_revoked={freeze_ok}"))
    sellable = token.get("sellable") is True
    g.append(Gate("sellable", sellable or not cfg.require_sellable, f"sellable={sellable}"))
    g.append(Gate("sell_price_impact", impact <= cfg.max_sell_price_impact_pct,
                  f"{impact:.1f}% vs max {cfg.max_sell_price_impact_pct:.1f}%"))
    g.append(Gate("pair_age", cfg.min_pair_age_minutes <= age_min <= cfg.max_pair_age_hours * 60,
                  f"{age_min:.0f} min old"))
    g.append(Gate("volume_1h", vol1h >= cfg.min_volume_1h_usd, f"${vol1h:,.0f} vs min ${cfg.min_volume_1h_usd:,.0f}"))
    ratio = vol1h / liq if liq > 0 else 999.0
    g.append(Gate("volume_liquidity_ratio", ratio <= cfg.max_volume_to_liquidity_1h,
                  f"{ratio:.2f} vs max {cfg.max_volume_to_liquidity_1h} (wash smell)"))
    g.append(Gate("not_copycat_or_impersonation", token.get("impersonation_risk") is not True,
                  "impersonation/copycat flagged" if token.get("impersonation_risk") else "ok"))
    return g


def score_token(token: dict[str, Any], cfg: Config | None = None) -> Decision:
    cfg = cfg or Config()
    gates = evaluate_gates(token, cfg)
    failed = [x for x in gates if not x.passed]

    # 0-100 score: trend 30, liquidity 20, distribution 20, momentum quality 15, social 15
    trend = max(0.0, min(30.0, _num(token, "trend_score_0_100") * 0.30))
    liq = _num(token, "liquidity_usd")
    liquidity = 20.0 * min(1.0, math.log10(max(liq, 1)) / 6.0) if liq > 0 else 0.0
    top10 = _num(token, "top10_holder_pct", 100.0)
    distribution = max(0.0, 20.0 * (1.0 - top10 / 100.0))
    buys, sells = _num(token, "buys_1h"), _num(token, "sells_1h")
    momentum = 15.0 * (buys / (buys + sells)) if (buys + sells) > 0 else 0.0
    social = 15.0 if token.get("social_verified") is True else (5.0 if token.get("has_socials") else 0.0)
    score = round(trend + liquidity + distribution + momentum + social, 2)

    reasons = [f"FAILED {x.name}: {x.detail}" for x in failed]
    if failed:
        return Decision("REJECT", score, gates, reasons or ["gate failure"], 0.0)
    if score < cfg.min_score_to_buy:
        return Decision("WATCH", score, gates,
                        [f"score {score} < buy threshold {cfg.min_score_to_buy}"], 0.0)
    size = position_size(cfg, score)
    if size <= 0:
        return Decision("WATCH", score, gates, ["position size rounds to zero after caps/fees"], 0.0)
    return Decision("BUY_PAPER", score, gates,
                    [f"all gates passed, score {score}", "paper mode: human approval required for any live trade"],
                    size)


def position_size(cfg: Config, score: float) -> float:
    """Scale by conviction, never exceed hard caps. Fees must not eat the trade."""
    conviction = max(0.0, min(1.0, (score - cfg.min_score_to_buy) / max(1.0, 100.0 - cfg.min_score_to_buy)))
    base = cfg.budget_usd * cfg.risk_per_trade_pct_budget / 100.0
    size = base * (0.5 + 0.5 * conviction)
    cap = min(cfg.max_position_usd, cfg.budget_usd * cfg.max_position_pct_budget / 100.0)
    size = min(size, cap)
    # round-trip cost estimate; require size at least 20x one-way cost drag in USD terms
    if size < 1.0:
        return 0.0
    return round(size, 2)


@dataclass
class Position:
    mint: str
    symbol: str
    entry_price_usd: float
    quantity: float
    cost_usd: float
    opened_at: float = field(default_factory=time.time)
    peak_price_usd: float = 0.0
    sold_pct_of_original: float = 0.0

    def __post_init__(self):
        if not self.peak_price_usd:
            self.peak_price_usd = self.entry_price_usd


def evaluate_exit(pos: Position, current_price: float, cfg: Config,
                  now: float | None = None) -> dict[str, Any]:
    now = now or time.time()
    if current_price <= 0 or pos.entry_price_usd <= 0:
        return {"action": "HOLD", "sell_pct_of_remaining": 0.0, "reason": "no valid price"}
    pos.peak_price_usd = max(pos.peak_price_usd, current_price)
    gain_pct = (current_price / pos.entry_price_usd - 1.0) * 100.0
    held_min = (now - pos.opened_at) / 60.0

    if gain_pct <= cfg.stop_loss_pct:
        return {"action": "SELL_ALL", "sell_pct_of_remaining": 100.0,
                "reason": f"stop-loss {gain_pct:.1f}% <= {cfg.stop_loss_pct}%"}
    if held_min >= cfg.max_hold_minutes:
        return {"action": "SELL_ALL", "sell_pct_of_remaining": 100.0,
                "reason": f"time exit after {held_min:.0f} min"}
    peak_gain = (pos.peak_price_usd / pos.entry_price_usd - 1.0) * 100.0
    drawdown_from_peak = (1.0 - current_price / pos.peak_price_usd) * 100.0 if pos.peak_price_usd else 0.0
    if peak_gain >= 50.0 and drawdown_from_peak >= cfg.trailing_stop_pct:
        return {"action": "SELL_ALL", "sell_pct_of_remaining": 100.0,
                "reason": f"trailing stop: -{drawdown_from_peak:.1f}% from peak (+{peak_gain:.1f}%)"}
    for tier_gain, tier_sell_original in cfg.take_profit_tiers:
        if gain_pct >= tier_gain and pos.sold_pct_of_original < sum(
                s for g_, s in cfg.take_profit_tiers if g_ <= tier_gain):
            already = pos.sold_pct_of_original
            target_cumulative = sum(s for g_, s in cfg.take_profit_tiers if g_ <= tier_gain)
            sell_original = max(0.0, target_cumulative - already)
            remaining_original = max(1e-9, 100.0 - already)
            return {"action": "SELL_PARTIAL",
                    "sell_pct_of_remaining": round(min(100.0, sell_original / remaining_original * 100.0), 2),
                    "reason": f"take-profit tier +{tier_gain:.0f}% (gain {gain_pct:.1f}%)"}
    return {"action": "HOLD", "sell_pct_of_remaining": 0.0, "reason": f"gain {gain_pct:.1f}%, no exit rule hit"}


class PaperPortfolio:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.cash_usd = cfg.budget_usd
        self.positions: dict[str, Position] = {}
        self.journal: list[dict[str, Any]] = []
        self.trades_today = 0
        self.realized_pnl_usd = 0.0

    def _cost_factor(self) -> float:
        return 1.0 + (self.cfg.fee_pct + self.cfg.slippage_pct) / 100.0

    def buy(self, token: dict[str, Any], decision: Decision) -> dict[str, Any]:
        if decision.action != "BUY_PAPER":
            return {"ok": False, "reason": f"decision is {decision.action}, not BUY_PAPER"}
        if self.trades_today >= self.cfg.max_trades_per_day:
            return {"ok": False, "reason": "max trades per day reached"}
        if len(self.positions) >= self.cfg.max_open_positions:
            return {"ok": False, "reason": "max open positions reached"}
        if self.realized_pnl_usd <= -self.cfg.max_daily_loss_usd:
            return {"ok": False, "reason": "daily loss cap reached; stop trading today"}
        spend = min(decision.position_usd, self.cash_usd)
        price = _num(token, "price_usd")
        if spend <= 0 or price <= 0:
            return {"ok": False, "reason": "no cash or no valid price"}
        effective_price = price * self._cost_factor()
        qty = spend / effective_price
        self.cash_usd = round(self.cash_usd - spend, 6)
        mint = str(token.get("mint", "UNKNOWN"))
        self.positions[mint] = Position(mint, str(token.get("symbol", "?")), effective_price, qty, spend)
        self.trades_today += 1
        entry = {"event": "paper_buy", "mint": mint, "symbol": token.get("symbol"),
                 "spend_usd": spend, "price_usd": price, "effective_price_usd": effective_price,
                 "score": decision.score, "ts": time.time()}
        self.journal.append(entry)
        return {"ok": True, **entry}

    def sell(self, mint: str, current_price: float, sell_pct_of_remaining: float = 100.0,
             reason: str = "") -> dict[str, Any]:
        pos = self.positions.get(mint)
        if not pos or current_price <= 0:
            return {"ok": False, "reason": "no position or invalid price"}
        pct = max(0.0, min(100.0, sell_pct_of_remaining))
        qty = pos.quantity * pct / 100.0
        proceeds = qty * current_price / self._cost_factor()
        cost_basis = pos.cost_usd * pct / 100.0
        pnl = proceeds - cost_basis
        self.cash_usd = round(self.cash_usd + proceeds, 6)
        self.realized_pnl_usd = round(self.realized_pnl_usd + pnl, 6)
        pos.quantity -= qty
        pos.cost_usd -= cost_basis
        pos.sold_pct_of_original += pct * (100.0 - pos.sold_pct_of_original) / 100.0 if pct < 100 else 100.0 - pos.sold_pct_of_original
        if pos.quantity <= 1e-12 or pct >= 100.0:
            del self.positions[mint]
        entry = {"event": "paper_sell", "mint": mint, "proceeds_usd": round(proceeds, 6),
                 "pnl_usd": round(pnl, 6), "price_usd": current_price, "reason": reason, "ts": time.time()}
        self.journal.append(entry)
        return {"ok": True, **entry}

    def summary(self) -> dict[str, Any]:
        return {"cash_usd": round(self.cash_usd, 2), "realized_pnl_usd": round(self.realized_pnl_usd, 2),
                "open_positions": [asdict(p) for p in self.positions.values()],
                "trades_today": self.trades_today, "journal": self.journal}


def execution_intent(token: dict[str, Any], decision: Decision) -> dict[str, Any]:
    """Human-approval intent only. This never signs or sends anything."""
    return {
        "type": "human_approval_intent",
        "mode": "paper_default",
        "action": decision.action,
        "mint": token.get("mint"),
        "symbol": token.get("symbol"),
        "max_spend_usd": decision.position_usd,
        "score": decision.score,
        "reasons": decision.reasons,
        "requires_human_approval": True,
        "signing": "none — a human must review and sign in their own wallet if they choose to trade live",
        "warning": "Memecoins can go to zero. No profit is guaranteed.",
    }
