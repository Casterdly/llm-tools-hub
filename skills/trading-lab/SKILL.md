---
name: trading-lab
description: >
  Perpetual futures strategy exploration lab. Use when the user wants to
  backtest, paper trade, search RSI/volume/volume-profile patterns, define
  rule-based strategies in YAML, sweep parameters, or validate trading ideas
  on BTC/ETH/SOL/XRP with venue friction (Hyperliquid, Drift, Jupiter).
metadata:
  short-description: "Trading strategy research lab"
---

# Trading Strategy Lab

Rule-based perp strategy exploration — no fixed strategies, pure rules only.

## Project location

Default path: `~/Trading stratagy claud` (or repo root if cloned elsewhere).

## Setup

```bash
cd "Trading stratagy claud"
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Core commands

```bash
python run.py list                                          # rule reference
python run.py fetch --asset BTC --days 60                   # download OHLCV
python run.py explore --config configs/experiments/my.yaml  # param sweep
python run.py explore --config ... --walk-forward           # IS/OOS validate
python run.py search --assets BTC,ETH --days 90             # RSI+volume+VP patterns
python run.py validate --config configs/experiments/vah_rejection_validated.yaml
python run.py cross-validate --params-file experiments/.../best_params.json --assets ETH,SOL
```

## Define a new strategy (YAML)

Copy `configs/experiments/_template.yaml`. Structure:

- `indicators` — rsi, ema, vp_poc, rel_volume, etc.
- `entry_long` / `entry_short` — rule trees (`all`, `gt`, `cross_above`, `near`, `was_below`)
- `exit_long` / `exit_short`
- `stop_long` / `stop_short`
- `sweep` — parameter grid to explore

## Workflow

1. Hypothesis → YAML rules
2. `explore` or `search` across params/assets
3. `catalog` / compare results
4. Walk-forward validate survivors
5. Cross-asset check before any live capital

## Venues (paper friction, no KYC)

hyperliquid, drift, jupiter — fees and slippage modeled in backtests.