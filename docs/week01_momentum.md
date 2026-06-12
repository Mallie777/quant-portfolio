# Week 01: Cross-Sectional Momentum Backtest

This project implements a small, auditable long/short momentum strategy.

## Research Question

Do assets with stronger trailing returns continue to outperform assets with weaker trailing returns over the next rebalance period?

## Strategy

1. Use monthly adjusted closes in long format: `date`, `symbol`, `adjusted_close`.
2. At each rebalance date, rank assets by trailing total return over the lookback window.
3. Buy the top `N` assets and short the bottom `N` assets with equal weights.
4. Hold the book for one period.
5. Evaluate cumulative return, annualized return, volatility, Sharpe ratio, max drawdown, and hit rate.

The sample dataset is synthetic and deterministic. It is designed for reproducible tests and research workflow examples, not live trading.

## Run

```bash
PYTHONPATH=src python3 -m quant_portfolio.week01_momentum.cli
```

Custom parameters:

```bash
PYTHONPATH=src python3 -m quant_portfolio.week01_momentum.cli --lookback 3 --long-count 2 --short-count 2
```

## Test

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Notes

- The implementation uses only the Python standard library.
- The backtest requires a symbol to have prices on the lookback date, formation date, and exit date.
- Transaction costs, borrow costs, liquidity limits, taxes, and corporate action data quality are out of scope for this first project.
- The next natural extension is to add realistic market data ingestion and compare momentum against a long-only benchmark.
