# Multi-Pair Trading Bot v5 → v6 Upgrade Methodology

**Version**: 1.0  
**Date**: April 13, 2026  
**Derived from**: Independent Audit Findings  
**Total Duration**: 4-6 weeks  
**Risk Level**: Medium  
**Expected Win Rate Improvement**: +8-15% (NOT +16%)

---

## Executive Summary

This document provides a structured, phased upgrade path from v5.0 to v6.0, derived from independent audit findings. The upgrade addresses critical calculation errors identified in the Sharpe ratio, Calmar ratio, and trade-level parameter inconsistencies.

**Key Constraint**: Total realistic win rate improvement is **+8-15%**, not the originally projected +16%. Upgrade factors should be calibrated accordingly.

---

## Phase 1: v5.0 Base Stabilisation (Week 1-2)

### Goal: Establish reliable baseline before making changes

### Step 1.1 — Logging Infrastructure
Every trade must log:
- Entry/exit price, timestamp, pair
- Signal scores from all 7 indicators (RSI, EMA, MACD, MFI, Bollinger, SuperTrend, ADX)
- Position size, slippage, fees, P&L
- Store in SQLite (minimum) or PostgreSQL (preferred)

### Step 1.2 — Baseline Metrics
After 60+ trades, compute:
- Actual win rate, average win size, average loss size
- Actual reward-to-risk ratio
- Average slippage vs estimated
- Sharpe ratio, max drawdown, average trade duration

### Step 1.3 — Signal Attribution
Track individual accuracy per indicator:
- Which signals are contributing to wins?
- Which are adding noise?

**Profit Impact**: No direct boost, but this data is essential for all subsequent phases.

---

## Phase 2: v5.1 Parameter Optimisation (Week 3-4) — Target +3% Win Rate

### Goal: Tune existing parameters using baseline data

### Step 2.1 — Walk-Forward Optimisation
- Split 3 months of trade logs: training (months 1-2), validation (month 3)
- Test grid of values for: RSI period, EMA lengths, MACD settings, Bollinger band width
- Only keep changes that improve **both** training and validation sets

### Step 2.2 — Dynamic SL/TP (ATR-Based)
Replace fixed 1.5%/3% stops with ATR-based stops:
- **High volatility**: Widen stop to 2× ATR (avoid noise triggers)
- **Low volatility**: Tighten to 1× ATR
- **Expected impact**: +2-4% win rate improvement

### Step 2.3 — Time-of-Day Filtering
- Analyse intraday patterns (Asian session, European open, US open)
- Restrict trading to high-probability windows only

### Step 2.4 — Validation
Run optimised v5.1 on 2+ weeks of paper trading before live deployment.

**Expected Impact**: +2-4% win rate, +5-10% total return improvement.

---

## Phase 3: v5.5 ML Signal Filtering (Week 5-8) — Target +5% Win Rate

### Goal: Add Random Forest classifier to filter trade signals

### Step 3.1 — Feature Engineering
Build training dataset with features:
- All 7 indicator values at entry
- Spread, volume, volatility (ATR)
- Hour of day, day of week
- Time since last trade
- Market regime (bull/bear/range based on 20-day SMA slope)
- Correlation between pair and BTC

### Step 3.2 — Model Training
- **Algorithm**: Random Forest (100 trees, max depth 5)
- **Target**: Binary — trade hit TP (1) or SL (0)
- **Validation**: 5-fold cross-validation
- **Priority**: Precision over recall — reject bad trades, don't chase every good one

### Step 3.3 — Threshold Tuning
- Set threshold so only trades with >60% predicted win probability are taken
- **Expected**: 30-40% fewer trades, but significantly higher win rate

### Step 3.4 — Shadow Deployment
Run v5.5 in shadow mode alongside v5.1 for 2 weeks. Compare what v5.5 would have traded vs v5.1 actuals.

**Expected Impact**: +3-6% win rate, +10-15% net return improvement (offset by reduced trade frequency).

---

## Phase 4: v6.0 AI Execution (Week 9-16) — Target +8% Win Rate

### Goal: LSTM-based price prediction for entry/exit timing

### Step 4.1 — Data Preparation
- Collect 1-minute OHLCV data for all 12 pairs (6+ months back)
- Normalise using log returns or z-scores

### Step 4.2 — LSTM Architecture
- **Input**: 60-minute lookback window (open, high, low, close, volume) for target pair + BTC
- **Output**: Predicted direction and magnitude for next 15-60 minutes
- **Layers**: 2 LSTM layers (64 units each), dropout 0.2, MSE loss

### Step 4.3 — Integration
- LSTM adds timing layer, does NOT replace ensemble
- Ensemble says "buy" → LSTM determines optimal entry timing within the hour
- Ensemble says "take profit" → LSTM can suggest waiting if further upside predicted

### Step 4.4 — Execution Optimisation
- Use LSTM confidence for dynamic position sizing
- High confidence → larger positions (up to Kelly maximum)
- Low confidence → minimum sizing only

### Step 4.5 — Slippage Reduction
- Train separate model on order book data
- Predict optimal order type (market vs limit) and placement
- **Target**: 0.05% slippage reduction per trade

### Step 4.6 — Validation Protocol
- Require 200+ paper trades before live deployment
- Compare Sharpe, drawdown, and win rate against v5.5

**⚠️ Critical Warning**: LSTMs for crypto have high failure rates in live markets due to regime changes. Budget 6-8 weeks (not 4) and expect 3-5 architecture iterations.

**Expected Impact**: +3-5% win rate realistic for first deployment (not +8%). Slippage reduction alone saves ~£5-10 at £1,000 scale over 400 trades.

---

## Realistic Total Upgrade Impact

| Phase | Win Rate Gain | Cumulative |
|-------|--------------|------------|
| v5.1 | +2-4% | +2-4% |
| v5.5 | +3-6% | +5-10% |
| v6.0 | +3-5% | +8-15% |

**Maximum realistic total: +15% (NOT +16%)**

---

## Critical Data Requirements

### Must-Have Before Upgrading
1. **Historical trade logs**: Real trade-by-trade records from v5 on KuCoin (minimum 200 trades)
2. **Simulation source code**: Monte Carlo script checked into repository
3. **Walk-forward validation**: In-sample/out-of-sample split performance

### High Priority
1. **Fat-tailed distributions**: Replace Gaussian noise with Student-t (df 3-5)
2. **Regime transition model**: Markov chain with empirically estimated probabilities
3. **Cross-pair correlation matrix**: Normal AND crash conditions (correlations spike to 0.85-0.95 during drawdowns)

### Medium Priority
1. **Empirical slippage data**: Actual fill price vs expected, across market conditions
2. **Order book depth analysis**: Market impact at £250/trade on altcoin pairs
3. **Full fee accounting**: Maker/taker, funding rates, withdrawal fees

---

## Key Milestones & Timeline

| Week | Milestone | Deliverable |
|------|-----------|-------------|
| 1-2 | v5.0 baseline established | Trade log database, baseline metrics |
| 3-4 | v5.1 deployed | ATR-based SL/TP, walk-forward optimised params |
| 5-8 | v5.5 shadow mode | Random Forest signal filter trained and tested |
| 9-16 | v6.0 paper trading | LSTM integration, 200+ paper trades validated |
| 17+ | v6.0 live (if validated) | Full AI execution deployment |

---

## Bottom Line

The originally projected +16% win rate improvement is not supported by evidence. A realistic +8-15% improvement requires empirical validation at each phase before proceeding to the next. Upgrade factors for Moderate scenario should be **1.08-1.15** (not 1.15 flat) and Optimistic 1.30 only if LSTM performs exceptionally on first deployment (unlikely).
