from __future__ import annotations

import math
import unittest
from datetime import date
from pathlib import Path

from quant_portfolio.week01_momentum import (
    BacktestConfig,
    PricePoint,
    load_price_csv,
    run_backtest,
    summarize_performance,
)


DATA_PATH = Path(__file__).resolve().parents[1] / "data" / "week01_momentum_prices.csv"


class Week01MomentumTests(unittest.TestCase):
    def test_load_price_csv_normalizes_symbols_and_dates(self) -> None:
        prices = load_price_csv(DATA_PATH)

        self.assertEqual(len(prices), 60)
        self.assertEqual(prices[0].date, date(2024, 1, 31))
        self.assertEqual(prices[0].symbol, "ALPHA")
        self.assertEqual(prices[0].adjusted_close, 100.0)

    def test_run_backtest_ranks_momentum_and_calculates_long_short_return(self) -> None:
        prices = load_price_csv(DATA_PATH)

        results = run_backtest(prices, BacktestConfig(lookback_periods=3, long_count=2, short_count=2))

        self.assertEqual(len(results), 8)
        first = results[0]
        self.assertEqual(first.formation_date, date(2024, 4, 30))
        self.assertEqual(first.exit_date, date(2024, 5, 31))
        self.assertEqual(first.long_symbols, ("ALPHA", "EPSILON"))
        self.assertEqual(first.short_symbols, ("BETA", "DELTA"))
        self.assertAlmostEqual(first.long_return, ((121 / 114 - 1) + (117 / 112 - 1)) / 2)
        self.assertAlmostEqual(first.short_return, ((95 / 96 - 1) + (91 / 92 - 1)) / 2)
        self.assertAlmostEqual(first.portfolio_return, first.long_return - first.short_return)

    def test_backtest_skips_periods_with_too_few_common_symbols(self) -> None:
        prices = [
            PricePoint(date(2024, 1, 31), "AAA", 100),
            PricePoint(date(2024, 1, 31), "BBB", 100),
            PricePoint(date(2024, 2, 29), "AAA", 110),
            PricePoint(date(2024, 2, 29), "BBB", 90),
            PricePoint(date(2024, 3, 31), "AAA", 120),
        ]

        results = run_backtest(prices, BacktestConfig(lookback_periods=1, long_count=1, short_count=1))

        self.assertEqual(results, [])

    def test_summarize_performance_reports_core_metrics(self) -> None:
        prices = load_price_csv(DATA_PATH)
        results = run_backtest(prices, BacktestConfig(lookback_periods=3, long_count=2, short_count=2))

        summary = summarize_performance(results)

        self.assertEqual(summary.observations, 8)
        self.assertGreater(summary.cumulative_return, 0)
        self.assertGreater(summary.annualized_return, 0)
        self.assertGreater(summary.annualized_volatility, 0)
        self.assertTrue(math.isfinite(summary.sharpe_ratio))
        self.assertLessEqual(summary.max_drawdown, 0)
        self.assertGreaterEqual(summary.hit_rate, 0)
        self.assertLessEqual(summary.hit_rate, 1)

    def test_config_validation_rejects_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            run_backtest([], BacktestConfig(lookback_periods=0))


if __name__ == "__main__":
    unittest.main()
