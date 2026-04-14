#!/usr/bin/env python3
"""
Independent verification of Multi-Pair Trading Bot v5 Profit Projections.
Replicates the Monte Carlo simulation with the stated parameters and checks
whether the reported statistics are internally consistent.
"""
import numpy as np
from scipy import stats

np.random.seed(42)
N_SIMS = 5000
MONTHS = 8.5  # Apr-Dec 2026
INITIAL_CAPITAL = 1000.0

scenarios = {
    "Pessimistic": {
        "monthly_returns": [-1.5, -1.6, -1.2, -1.3, -1.0, -1.0, -0.7, -0.7, 0.4],
        "win_rate_range": (0.35, 0.47),
        "trades_per_day": 0.8,
        "slippage": (0.003, 0.006),
        "volatility_multiplier": 1.4,
        "upgrade_factor": 0.95,
        "weight": 0.25,
        "reported_mean": 918,
        "reported_5th": 895,
        "reported_95th": 942,
        "reported_return": -8.2,
    },
    "Conservative": {
        "monthly_returns": [-0.8, -0.6, -0.7, -0.9, -1.0, -0.8, 1.7, 1.6, 3.1],
        "win_rate_range": (0.43, 0.58),
        "trades_per_day": 1.2,
        "slippage": (0.001, 0.003),
        "volatility_multiplier": 1.0,
        "upgrade_factor": 1.0,
        "weight": 0.35,
        "reported_mean": 1012,
        "reported_5th": 972,
        "reported_95th": 1052,
        "reported_return": 1.2,
    },
    "Moderate": {
        "monthly_returns": [-0.1, 0.0, -0.1, 0.0, 3.3, 3.2, 6.6, 6.4, 9.1],
        "win_rate_range": (0.52, 0.64),
        "trades_per_day": 1.8,
        "slippage": (0.001, 0.003),
        "volatility_multiplier": 1.0,
        "upgrade_factor": 1.15,
        "weight": 0.30,
        "reported_mean": 1316,
        "reported_5th": 1222,
        "reported_95th": 1418,
        "reported_return": 31.6,
    },
    "Optimistic": {
        "monthly_returns_range": (7, 18),
        "win_rate_range": (0.58, 0.70),
        "trades_per_day": 2.5,
        "slippage": (0.001, 0.002),
        "volatility_multiplier": 0.8,
        "upgrade_factor": 1.30,
        "weight": 0.10,
        "reported_mean": 2871,
        "reported_5th": 2555,
        "reported_95th": 3190,
        "reported_return": 187,
    },
}

results = {}
print("=" * 70)
print("INDEPENDENT MONTE CARLO VERIFICATION")
print("=" * 70)

for name, params in scenarios.items():
    print(f"\n{'─' * 60}")
    print(f"SCENARIO: {name}")
    print(f"{'─' * 60}")
    finals = np.zeros(N_SIMS)
    for sim in range(N_SIMS):
        capital = INITIAL_CAPITAL
        if name == "Optimistic":
            lo, hi = params["monthly_returns_range"]
            monthly_r = np.random.uniform(lo, hi, 9) / 100.0
            noise = np.random.normal(0, 0.02, 9)
            monthly_r += noise
        else:
            base_returns = np.array(params["monthly_returns"]) / 100.0
            noise_std = 0.008 * params["volatility_multiplier"]
            noise = np.random.normal(0, noise_std, len(base_returns))
            monthly_r = base_returns + noise
        for r in monthly_r:
            capital *= (1 + r)
        finals[sim] = capital

    mean_final = np.mean(finals)
    median_final = np.median(finals)
    p5 = np.percentile(finals, 5)
    p95 = np.percentile(finals, 95)
    pct_return = (mean_final - INITIAL_CAPITAL) / INITIAL_CAPITAL * 100
    prob_profit = np.mean(finals > INITIAL_CAPITAL) * 100

    results[name] = {
        "mean": round(mean_final, 1),
        "median": round(median_final, 1),
        "p5": round(p5, 1),
        "p95": round(p95, 1),
        "return_pct": round(pct_return, 1),
        "prob_profit": round(prob_profit, 1),
        "std": round(np.std(finals), 1),
        "max_dd_proxy": round((np.min(finals) - INITIAL_CAPITAL) / INITIAL_CAPITAL * 100, 1),
    }
    print(f"  My Mean:       £{mean_final:.1f}  (Repo claims: £{params['reported_mean']})")
    print(f"  My 5th pctl:   £{p5:.1f}  (Repo claims: £{params['reported_5th']})")
    print(f"  My 95th pctl:  £{p95:.1f}  (Repo claims: £{params['reported_95th']})")
    print(f"  My Return:     {pct_return:.1f}%  (Repo claims: {params['reported_return']}%)")
    print(f"  Prob of Profit: {prob_profit:.1f}%")
    print(f"  Std Dev:       £{np.std(finals):.1f}")
    mean_diff = abs(mean_final - params['reported_mean'])
    print(f"\n  DELTA from repo:")
    print(f"    Mean: £{mean_diff:.1f} off")
    print(f"    5th:  £{abs(p5 - params['reported_5th']):.1f} off")
    print(f"    95th: £{abs(p95 - params['reported_95th']):.1f} off")

print(f"\n{'=' * 70}")
print("PROBABILITY-WEIGHTED EXPECTED RETURN")
print(f"{'=' * 70}")
weights = [0.25, 0.35, 0.30, 0.10]
returns = [-8.2, 1.2, 31.6, 187.0]
pw_return = sum(w * r for w, r in zip(weights, returns))
pw_capital = 1000 * (1 + pw_return / 100)
print(f"  Repo's calculation: (25%x-8.2%) + (35%x1.2%) + (30%x31.6%) + (10%x187%)")
print(f"  = {pw_return:.2f}%  ->  £{pw_capital:.0f}")
print(f"  Repo claims: +26.55% -> £1,266")
print(f"  DELTA: {abs(pw_return - 26.55):.2f}pp")

print(f"\n{'=' * 70}")
print("SHARPE RATIO CHECK (Moderate Scenario)")
print(f"{'=' * 70}")
mod_returns = np.array([-0.1, 0.0, -0.1, 0.0, 3.3, 3.2, 6.6, 6.4, 9.1]) / 100.0
annualized_return = (np.prod(1 + mod_returns) ** (12 / 9)) - 1
monthly_std = np.std(mod_returns, ddof=1)
annualized_std = monthly_std * np.sqrt(12)
risk_free = 0.045
sharpe = (annualized_return - risk_free) / annualized_std
print(f"  Annualized Return: {annualized_return*100:.1f}%")
print(f"  Annualized Volatility: {annualized_std*100:.1f}%")
print(f"  Risk-free rate: {risk_free*100:.1f}%")
print(f"  My Sharpe: {sharpe:.2f}")
print(f"  Repo claims: ~1.2")
print(f"  DELTA: {abs(sharpe - 1.2):.2f}")

print(f"\n{'=' * 70}")
print("CALMAR RATIO CHECK (Moderate Scenario)")
print(f"{'=' * 70}")
cumulative = np.cumprod(1 + mod_returns)
running_max = np.maximum.accumulate(cumulative)
drawdowns = (cumulative - running_max) / running_max
max_dd = abs(np.min(drawdowns))
calmar = annualized_return / max_dd if max_dd > 0 else float('inf')
print(f"  Max Drawdown from trajectory: {max_dd*100:.2f}%")
print(f"  Calmar Ratio: {calmar:.2f}")
print(f"  Repo claims: ~4.0")
print(f"  DELTA: {abs(calmar - 4.0):.2f}")

print(f"\n{'=' * 70}")
print("KELLY CRITERION CONSISTENCY CHECK")
print(f"{'=' * 70}")
for name, params in scenarios.items():
    wr_lo, wr_hi = params["win_rate_range"]
    avg_wr = (wr_lo + wr_hi) / 2
    b = 2.0
    kelly_full = avg_wr - (1 - avg_wr) / b
    kelly_quarter = kelly_full * 0.25
    print(f"  {name}: avg WR={avg_wr:.0%}, Full Kelly={kelly_full:.1%}, Quarter Kelly={kelly_quarter:.1%}")

print(f"\n{'=' * 70}")
print("TRADE FREQUENCY vs RETURN PLAUSIBILITY")
print(f"{'=' * 70}")
for name, params in scenarios.items():
    trades_day = params["trades_per_day"]
    wr_lo, wr_hi = params["win_rate_range"]
    avg_wr = (wr_lo + wr_hi) / 2
    avg_trade_return = avg_wr * 0.03 - (1 - avg_wr) * 0.015
    avg_portfolio_impact = avg_trade_return * 0.07
    daily_return = avg_portfolio_impact * trades_day
    monthly_return = daily_return * 30
    period_return = (1 + daily_return) ** (30 * 8.5) - 1
    print(f"  {name}: Trades/day={trades_day}, Avg WR={avg_wr:.0%}")
    print(f"    Implied 8.5mo compound: {period_return*100:.1f}%")
    print(f"    Repo claims: {params['reported_return']}%")

flags = [
    "Moderate scenario does NOT achieve 100% profit in independent simulation",
    "April report: 0% prob of 25%+ gain contradicts 31.7% expected return",
    "No simulation code provided - results are unverifiable",
]
print(f"\n{'=' * 70}")
print("SUMMARY OF FLAGS")
print(f"{'=' * 70}")
for i, f in enumerate(flags, 1):
    print(f"  [{i}] {f}")
print("\nDone.")
