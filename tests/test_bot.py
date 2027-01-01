import unittest

from bot.backtest import run, synthetic
from bot.paper import PaperPortfolio
from bot.risk import RiskLimits, kill_switch, position_size
from bot.strategy import evaluate, rsi, sma


class TestBot(unittest.TestCase):
    def test_sma(self):
        self.assertEqual(sma([1, 2, 3, 4], 2), 3.5)
        self.assertIsNone(sma([1], 5))

    def test_rsi_bounds(self):
        value = rsi([float(i) for i in range(1, 40)])
        self.assertTrue(0 <= value <= 100)

    def test_uptrend_signal_not_sell(self):
        # 완만한 상승 + 조정 구간: 과열(RSI>80) 매도가 아닌지 확인
        closes = [100 + i * 0.3 + (2 if i % 5 == 0 else -1) for i in range(60)]
        self.assertIn(evaluate(closes).action, {"BUY", "HOLD"})

    def test_position_size_cap(self):
        self.assertEqual(position_size(10_000, 100, RiskLimits()), 20.0)

    def test_kill_switch(self):
        self.assertIsNotNone(kill_switch(8_900, 10_000, 10_000, RiskLimits()))
        self.assertIsNone(kill_switch(9_900, 10_000, 10_000, RiskLimits()))

    def test_paper_roundtrip(self):
        pf = PaperPortfolio(cash=1_000)
        self.assertTrue(pf.buy(100, 5, "t1"))
        self.assertTrue(pf.sell_all(110, "t2"))
        self.assertGreater(pf.cash, 1_000)

    def test_backtest_runs(self):
        result = run(synthetic(200))
        self.assertIn("final_equity", result)
        self.assertEqual(result["mode"], "paper/backtest only - 실거래 아님")


if __name__ == "__main__":
    unittest.main()
