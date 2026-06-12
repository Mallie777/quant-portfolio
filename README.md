# Quant Portfolio

A collection of quantitative finance projects, research tools, backtests, and risk models.

## Projects

### Week 01: Cross-Sectional Momentum Backtest

The first weekly project is a dependency-free Python implementation of a long/short cross-sectional momentum strategy. It ranks assets by trailing return, buys the strongest names, shorts the weakest names, and reports standard performance metrics.

- Code: `src/quant_portfolio/week01_momentum/`
- Data: `data/week01_momentum_prices.csv`
- Tests: `tests/test_week01_momentum.py`
- Notes: `docs/week01_momentum.md`

Run the example:

```bash
PYTHONPATH=src python3 -m quant_portfolio.week01_momentum.cli
```

Run the tests:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

## Disclaimer

These projects are for educational and research purposes only. They do not constitute financial advice.
