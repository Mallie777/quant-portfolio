"""Command line report for the Week 01 momentum backtest."""

from __future__ import annotations

import argparse
from pathlib import Path

from .backtest import BacktestConfig, load_price_csv, run_backtest, summarize_performance


DEFAULT_DATA_PATH = Path(__file__).resolve().parents[3] / "data" / "week01_momentum_prices.csv"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the Week 01 momentum backtest.")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA_PATH, help="CSV with date,symbol,adjusted_close columns.")
    parser.add_argument("--lookback", type=int, default=3, help="Formation lookback periods.")
    parser.add_argument("--long-count", type=int, default=2, help="Number of assets to hold long.")
    parser.add_argument("--short-count", type=int, default=2, help="Number of assets to hold short.")
    args = parser.parse_args(argv)

    config = BacktestConfig(
        lookback_periods=args.lookback,
        long_count=args.long_count,
        short_count=args.short_count,
    )
    prices = load_price_csv(args.data)
    returns = run_backtest(prices, config)
    summary = summarize_performance(returns, periods_per_year=config.periods_per_year)

    print("Week 01: Cross-Sectional Momentum Backtest")
    print(f"Data: {args.data}")
    print(f"Observations: {summary.observations}")
    print(f"Cumulative return: {_format_percent(summary.cumulative_return)}")
    print(f"Annualized return: {_format_percent(summary.annualized_return)}")
    print(f"Annualized volatility: {_format_percent(summary.annualized_volatility)}")
    print(f"Sharpe ratio: {summary.sharpe_ratio:.2f}")
    print(f"Max drawdown: {_format_percent(summary.max_drawdown)}")
    print(f"Hit rate: {_format_percent(summary.hit_rate)}")
    print()
    print("Rebalance history")
    for item in returns:
        longs = ", ".join(item.long_symbols)
        shorts = ", ".join(item.short_symbols)
        print(
            f"{item.formation_date} -> {item.exit_date} | "
            f"long [{longs}] short [{shorts}] | "
            f"return {_format_percent(item.portfolio_return)}"
        )

    return 0


def _format_percent(value: float) -> str:
    return f"{value * 100:.2f}%"


if __name__ == "__main__":
    raise SystemExit(main())
