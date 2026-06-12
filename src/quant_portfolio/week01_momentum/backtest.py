"""Cross-sectional momentum backtest utilities.

The strategy ranks assets by trailing total return, buys the strongest names,
shorts the weakest names, and holds the equal-weight long/short book for the
next period. Inputs are intentionally simple so the research workflow is easy
to audit and test.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from statistics import mean, pstdev


@dataclass(frozen=True)
class PricePoint:
    """Adjusted close observation for one asset on one date."""

    date: date
    symbol: str
    adjusted_close: float


@dataclass(frozen=True)
class BacktestConfig:
    """Configuration for the cross-sectional momentum strategy."""

    lookback_periods: int = 3
    holding_periods: int = 1
    long_count: int = 2
    short_count: int = 2
    periods_per_year: int = 12

    def validate(self) -> None:
        if self.lookback_periods < 1:
            raise ValueError("lookback_periods must be at least 1")
        if self.holding_periods < 1:
            raise ValueError("holding_periods must be at least 1")
        if self.long_count < 1:
            raise ValueError("long_count must be at least 1")
        if self.short_count < 1:
            raise ValueError("short_count must be at least 1")
        if self.periods_per_year < 1:
            raise ValueError("periods_per_year must be at least 1")


@dataclass(frozen=True)
class PortfolioReturn:
    """One rebalance period result for the long/short momentum book."""

    formation_date: date
    exit_date: date
    long_symbols: tuple[str, ...]
    short_symbols: tuple[str, ...]
    long_return: float
    short_return: float
    portfolio_return: float


@dataclass(frozen=True)
class PerformanceSummary:
    """Aggregate performance metrics for a return stream."""

    observations: int
    cumulative_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe_ratio: float
    max_drawdown: float
    hit_rate: float


def load_price_csv(path: str | Path) -> list[PricePoint]:
    """Load a long-form adjusted-close CSV.

    Expected columns are ``date``, ``symbol``, and ``adjusted_close``.
    """

    rows: list[PricePoint] = []
    with Path(path).open(newline="") as handle:
        reader = csv.DictReader(handle)
        required_columns = {"date", "symbol", "adjusted_close"}
        if set(reader.fieldnames or []) < required_columns:
            missing = sorted(required_columns - set(reader.fieldnames or []))
            raise ValueError(f"missing required columns: {', '.join(missing)}")

        for row_number, row in enumerate(reader, start=2):
            try:
                close = float(row["adjusted_close"])
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid adjusted_close on row {row_number}") from exc
            if close <= 0:
                raise ValueError(f"adjusted_close must be positive on row {row_number}")

            rows.append(
                PricePoint(
                    date=date.fromisoformat(row["date"]),
                    symbol=row["symbol"].strip().upper(),
                    adjusted_close=close,
                )
            )

    return rows


def run_backtest(
    prices: list[PricePoint],
    config: BacktestConfig | None = None,
) -> list[PortfolioReturn]:
    """Run the long/short cross-sectional momentum strategy."""

    config = config or BacktestConfig()
    config.validate()

    price_matrix = _build_price_matrix(prices)
    dates = sorted(price_matrix)
    results: list[PortfolioReturn] = []

    for formation_index in range(config.lookback_periods, len(dates) - config.holding_periods):
        lookback_date = dates[formation_index - config.lookback_periods]
        formation_date = dates[formation_index]
        exit_date = dates[formation_index + config.holding_periods]

        common_symbols = set(price_matrix[lookback_date])
        common_symbols &= set(price_matrix[formation_date])
        common_symbols &= set(price_matrix[exit_date])
        required_assets = config.long_count + config.short_count
        if len(common_symbols) < required_assets:
            continue

        momentum = {
            symbol: price_matrix[formation_date][symbol] / price_matrix[lookback_date][symbol] - 1.0
            for symbol in common_symbols
        }
        ranked = sorted(momentum, key=lambda symbol: (-momentum[symbol], symbol))
        long_symbols = tuple(ranked[: config.long_count])
        short_symbols = tuple(ranked[-config.short_count :])

        period_returns = {
            symbol: price_matrix[exit_date][symbol] / price_matrix[formation_date][symbol] - 1.0
            for symbol in common_symbols
        }
        long_return = mean(period_returns[symbol] for symbol in long_symbols)
        short_return = mean(period_returns[symbol] for symbol in short_symbols)

        results.append(
            PortfolioReturn(
                formation_date=formation_date,
                exit_date=exit_date,
                long_symbols=long_symbols,
                short_symbols=short_symbols,
                long_return=long_return,
                short_return=short_return,
                portfolio_return=long_return - short_return,
            )
        )

    return results


def summarize_performance(
    returns: list[PortfolioReturn],
    periods_per_year: int = 12,
) -> PerformanceSummary:
    """Calculate standard performance metrics for backtest results."""

    if periods_per_year < 1:
        raise ValueError("periods_per_year must be at least 1")
    if not returns:
        return PerformanceSummary(
            observations=0,
            cumulative_return=0.0,
            annualized_return=0.0,
            annualized_volatility=0.0,
            sharpe_ratio=0.0,
            max_drawdown=0.0,
            hit_rate=0.0,
        )

    series = [item.portfolio_return for item in returns]
    equity_curve = _equity_curve(series)
    cumulative_return = equity_curve[-1] - 1.0
    annualized_return = equity_curve[-1] ** (periods_per_year / len(series)) - 1.0
    volatility = pstdev(series) * math.sqrt(periods_per_year) if len(series) > 1 else 0.0
    period_mean = mean(series)
    sharpe = period_mean / pstdev(series) * math.sqrt(periods_per_year) if len(series) > 1 and pstdev(series) else 0.0
    max_drawdown = _max_drawdown(equity_curve)
    hit_rate = sum(1 for value in series if value > 0) / len(series)

    return PerformanceSummary(
        observations=len(series),
        cumulative_return=cumulative_return,
        annualized_return=annualized_return,
        annualized_volatility=volatility,
        sharpe_ratio=sharpe,
        max_drawdown=max_drawdown,
        hit_rate=hit_rate,
    )


def _build_price_matrix(prices: list[PricePoint]) -> dict[date, dict[str, float]]:
    matrix: dict[date, dict[str, float]] = {}
    for point in prices:
        if point.adjusted_close <= 0:
            raise ValueError("adjusted_close must be positive")
        matrix.setdefault(point.date, {})[point.symbol] = point.adjusted_close
    return matrix


def _equity_curve(returns: list[float]) -> list[float]:
    equity = 1.0
    curve = []
    for value in returns:
        equity *= 1.0 + value
        curve.append(equity)
    return curve


def _max_drawdown(equity_curve: list[float]) -> float:
    peak = equity_curve[0]
    max_drawdown = 0.0
    for equity in equity_curve:
        peak = max(peak, equity)
        drawdown = equity / peak - 1.0
        max_drawdown = min(max_drawdown, drawdown)
    return max_drawdown
