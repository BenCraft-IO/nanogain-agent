import copy
import json
import unittest
from pathlib import Path

from rugshield_agent import Config, PaperPortfolio, Position, evaluate_exit, execution_intent, score_token

SAMPLE = json.loads((Path(__file__).parent.parent / "examples" / "sample-token.json").read_text())


def token(**over):
    t = copy.deepcopy(SAMPLE)
    t.update(over)
    return t


class Gates(unittest.TestCase):
    def test_sample_passes_as_paper_buy(self):
        d = score_token(token(), Config())
        self.assertEqual(d.action, "BUY_PAPER")
        self.assertGreater(d.score, 65)
        self.assertGreater(d.position_usd, 0)
        self.assertLessEqual(d.position_usd, 5)

    def test_low_liquidity_rejected(self):
        self.assertEqual(score_token(token(liquidity_usd=500), Config()).action, "REJECT")

    def test_concentrated_holders_rejected(self):
        self.assertEqual(score_token(token(top10_holder_pct=80), Config()).action, "REJECT")

    def test_authority_not_revoked_rejected(self):
        self.assertEqual(score_token(token(mint_authority_revoked=False), Config()).action, "REJECT")

    def test_not_sellable_rejected(self):
        self.assertEqual(score_token(token(sellable=False), Config()).action, "REJECT")

    def test_unknown_lp_rejected_by_default(self):
        t = token()
        del t["lp_locked_or_burned_pct"]
        self.assertEqual(score_token(t, Config()).action, "REJECT")

    def test_kill_switch_rejects_everything(self):
        self.assertEqual(score_token(token(), Config(kill_switch=True)).action, "REJECT")

    def test_weak_trend_is_watch_not_buy(self):
        d = score_token(token(trend_score_0_100=0, social_verified=False, has_socials=False,
                              buys_1h=10, sells_1h=90), Config())
        self.assertIn(d.action, ("WATCH", "REJECT"))
        self.assertEqual(d.position_usd, 0)


class SizingAndPaper(unittest.TestCase):
    def test_position_never_exceeds_caps(self):
        cfg = Config(budget_usd=1000, max_position_usd=5, max_position_pct_budget=5)
        d = score_token(token(trend_score_0_100=100), cfg)
        self.assertLessEqual(d.position_usd, 5)

    def test_paper_round_trip_accounts_fees(self):
        cfg = Config()
        pf = PaperPortfolio(cfg)
        d = score_token(token(), cfg)
        buy = pf.buy(token(), d)
        self.assertTrue(buy["ok"])
        sell = pf.sell(token()["mint"], token()["price_usd"], 100, "test")
        self.assertTrue(sell["ok"])
        self.assertLess(sell["pnl_usd"], 0)  # flat price minus fees/slippage must lose

    def test_daily_trade_cap(self):
        cfg = Config(max_trades_per_day=1, max_open_positions=5)
        pf = PaperPortfolio(cfg)
        d = score_token(token(), cfg)
        self.assertTrue(pf.buy(token(), d)["ok"])
        pf.sell(token()["mint"], token()["price_usd"], 100, "x")
        self.assertFalse(pf.buy(token(), d)["ok"])


class Exits(unittest.TestCase):
    def pos(self):
        return Position("M", "S", entry_price_usd=1.0, quantity=10, cost_usd=10)

    def test_stop_loss(self):
        self.assertEqual(evaluate_exit(self.pos(), 0.6, Config())["action"], "SELL_ALL")

    def test_take_profit_partial(self):
        r = evaluate_exit(self.pos(), 1.6, Config())
        self.assertEqual(r["action"], "SELL_PARTIAL")
        self.assertGreater(r["sell_pct_of_remaining"], 0)

    def test_trailing_stop(self):
        p = self.pos()
        evaluate_exit(p, 2.0, Config())  # peak +100%
        self.assertEqual(evaluate_exit(p, 1.3, Config())["action"], "SELL_ALL")

    def test_time_exit(self):
        p = self.pos()
        p.opened_at -= 2000 * 60
        self.assertEqual(evaluate_exit(p, 1.1, Config())["action"], "SELL_ALL")

    def test_hold(self):
        self.assertEqual(evaluate_exit(self.pos(), 1.1, Config())["action"], "HOLD")


class Intent(unittest.TestCase):
    def test_intent_never_signs(self):
        d = score_token(token(), Config())
        i = execution_intent(token(), d)
        self.assertTrue(i["requires_human_approval"])
        self.assertIn("none", i["signing"])


if __name__ == "__main__":
    unittest.main()
