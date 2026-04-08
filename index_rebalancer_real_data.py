import os
import glob
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

warnings.filterwarnings("ignore")

# ============================================================
# CONFIG
# ============================================================
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INITIAL_CAPITAL = 100000
RISK_FREE_RATE = 0.06  # 6% annual
TRADING_DAYS = 252

# Change these if needed after checking your actual file names
PREFERRED_STOCKS = ["RELIANCE", "TCS", "INFY", "HDFCBANK", "ICICIBANK"]

print("=" * 70)
print("STOCK INDEX REPLICATOR & REBALANCER (REAL DATA - LOCAL VERSION)")
print("=" * 70)

# ============================================================
# 1. FIND CSV FILES
# ============================================================
all_csv_files = glob.glob(str(DATA_DIR / "*.csv"))

print(f"\nFound {len(all_csv_files)} CSV files in {DATA_DIR}")
for file in all_csv_files[:10]:
    print(" -", os.path.basename(file))

if not all_csv_files:
    raise FileNotFoundError(
        f"No CSV files found in {DATA_DIR}. Put your stock CSV files inside the data folder."
    )

# ============================================================
# 2. LOAD STOCK FILES
# ============================================================
stock_data = {}

for file_path in all_csv_files:
    try:
        temp = pd.read_csv(file_path)
        temp.columns = [c.strip() for c in temp.columns]

        # Detect date column
        date_col = None
        for c in temp.columns:
            if c.lower() == "date":
                date_col = c
                break

        # Detect close column
        close_col = None
        possible_close_cols = [
            "Adj Close", "Adj_Close", "Adjusted Close",
            "adj close", "Close", "close"
        ]
        for c in possible_close_cols:
            if c in temp.columns:
                close_col = c
                break

        if date_col is None or close_col is None:
            continue

        temp = temp[[date_col, close_col]].copy()
        temp.columns = ["Date", "Close"]
        temp["Date"] = pd.to_datetime(temp["Date"], errors="coerce")
        temp["Close"] = pd.to_numeric(temp["Close"], errors="coerce")
        temp = temp.dropna().sort_values("Date")

        if len(temp) < 50:
            continue

        symbol = Path(file_path).stem.upper()
        stock_data[symbol] = temp

    except Exception as e:
        print(f"Skipping {file_path}: {e}")

print(f"\nUsable stock files loaded: {len(stock_data)}")
print("Sample symbols:", list(stock_data.keys())[:20])

if not stock_data:
    raise ValueError("No usable stock files found.")

# ============================================================
# 3. SELECT STOCKS
# ============================================================
selected_stocks = [s for s in PREFERRED_STOCKS if s in stock_data]

if len(selected_stocks) < 3:
    selected_stocks = list(stock_data.keys())[:5]

print("\nSelected stocks:")
print(selected_stocks)

# ============================================================
# 4. BUILD PRICE MATRIX
# ============================================================
price_frames = []

for symbol in selected_stocks:
    df = stock_data[symbol].copy()
    df = df.rename(columns={"Close": symbol})
    price_frames.append(df.set_index("Date"))

price_matrix = pd.concat(price_frames, axis=1)
price_matrix = price_matrix.sort_index().ffill().dropna()

print("\nPrice matrix shape:", price_matrix.shape)
print(price_matrix.head())

# ============================================================
# 5. REBALANCING LOGIC
# ============================================================
def implement_rebalancing(price_df: pd.DataFrame):
    """
    Equal-weight quarterly rebalancing.
    """
    quarter_ends = pd.date_range(
        start=price_df.index[0],
        end=price_df.index[-1],
        freq="QE-MAR"
    )

    portfolio_values = []
    rebalancing_events = []
    current_holdings = None

    for i, date in enumerate(price_df.index):
        is_rebalance_date = any(abs((date - qd).days) <= 7 for qd in quarter_ends)

        current_prices = price_df.iloc[i].values

        if current_holdings is None:
            n_stocks = len(price_df.columns)
            weights = np.array([1 / n_stocks] * n_stocks)
            capital_per_stock = INITIAL_CAPITAL * weights
            current_holdings = capital_per_stock / current_prices

        elif is_rebalance_date:
            current_portfolio_value = np.sum(current_holdings * current_prices)
            n_stocks = len(price_df.columns)
            weights = np.array([1 / n_stocks] * n_stocks)
            capital_per_stock = current_portfolio_value * weights
            current_holdings = capital_per_stock / current_prices

            rebalancing_events.append({
                "date": date,
                "portfolio_value_before_rebalance": current_portfolio_value,
                "equal_weight_percent": round(100 / n_stocks, 2)
            })

        portfolio_value = np.sum(current_holdings * current_prices)
        portfolio_values.append(portfolio_value)

    portfolio_series = pd.Series(
        portfolio_values,
        index=price_df.index,
        name="Rebalanced_Index_Value"
    )

    return portfolio_series, rebalancing_events

portfolio_values, rebalance_events = implement_rebalancing(price_matrix)

print(f"\nRebalancing events: {len(rebalance_events)}")
print(f"Initial capital: ₹{INITIAL_CAPITAL:,.0f}")
print(f"Final portfolio value: ₹{portfolio_values.iloc[-1]:,.2f}")

# ============================================================
# 6. BENCHMARK
# ============================================================
# Simple benchmark: average normalized value of the selected stocks
normalized_prices = price_matrix / price_matrix.iloc[0]
benchmark_values = normalized_prices.mean(axis=1) * INITIAL_CAPITAL
benchmark_values.name = "Benchmark_Value"

print(f"Benchmark final value: ₹{benchmark_values.iloc[-1]:,.2f}")

# ============================================================
# 7. METRICS
# ============================================================
portfolio_return = ((portfolio_values.iloc[-1] / portfolio_values.iloc[0]) - 1) * 100
benchmark_return = ((benchmark_values.iloc[-1] / benchmark_values.iloc[0]) - 1) * 100
alpha = portfolio_return - benchmark_return

portfolio_daily_returns = portfolio_values.pct_change().dropna()
benchmark_daily_returns = benchmark_values.pct_change().dropna()

portfolio_volatility = portfolio_daily_returns.std() * np.sqrt(TRADING_DAYS) * 100
benchmark_volatility = benchmark_daily_returns.std() * np.sqrt(TRADING_DAYS) * 100

def calc_sharpe(total_return_pct: float, vol_pct: float, rf_rate: float = RISK_FREE_RATE):
    if vol_pct == 0:
        return np.nan
    return (total_return_pct / 100 - rf_rate) / (vol_pct / 100)

def calc_max_drawdown(series: pd.Series):
    running_max = series.cummax()
    drawdown = (series - running_max) / running_max
    return drawdown.min() * 100

portfolio_sharpe = calc_sharpe(portfolio_return, portfolio_volatility)
benchmark_sharpe = calc_sharpe(benchmark_return, benchmark_volatility)

portfolio_max_dd = calc_max_drawdown(portfolio_values)
benchmark_max_dd = calc_max_drawdown(benchmark_values)

correlation = portfolio_values.corr(benchmark_values)

summary_df = pd.DataFrame({
    "Metric": [
        "Total Return (%)",
        "Volatility (% annualized)",
        "Sharpe Ratio",
        "Maximum Drawdown (%)",
        "Correlation with Benchmark",
        "Final Portfolio Value (₹)",
        "Excess Return - Alpha (%)"
    ],
    "Rebalanced Index": [
        round(portfolio_return, 2),
        round(portfolio_volatility, 2),
        round(portfolio_sharpe, 3),
        round(portfolio_max_dd, 2),
        round(correlation, 3),
        round(portfolio_values.iloc[-1], 2),
        round(alpha, 2)
    ],
    "Benchmark": [
        round(benchmark_return, 2),
        round(benchmark_volatility, 2),
        round(benchmark_sharpe, 3),
        round(benchmark_max_dd, 2),
        1.000,
        round(benchmark_values.iloc[-1], 2),
        0.00
    ]
})

print("\nPerformance Summary:")
print(summary_df)

# ============================================================
# 8. VISUALIZATIONS
# ============================================================
print("\nGenerating charts...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle("Stock Index Replicator - Quarterly Rebalancing Analysis", fontsize=16, fontweight="bold")

# Plot 1: Portfolio vs Benchmark
ax1 = axes[0, 0]
ax1.plot(portfolio_values.index, portfolio_values.values / 1000, label="Rebalanced Index", linewidth=2.5)
ax1.plot(benchmark_values.index, benchmark_values.values / 1000, label="Benchmark", linewidth=2.5, alpha=0.85)

for event in rebalance_events:
    ax1.axvline(event["date"], linestyle="--", alpha=0.3, linewidth=1)

ax1.set_title("Portfolio Value vs Benchmark", fontweight="bold")
ax1.set_ylabel("Value (₹ thousands)")
ax1.legend()
ax1.grid(True, alpha=0.3)

# Plot 2: Cumulative Returns
ax2 = axes[0, 1]
port_cum_ret = (portfolio_values / portfolio_values.iloc[0] - 1) * 100
bench_cum_ret = (benchmark_values / benchmark_values.iloc[0] - 1) * 100

ax2.plot(port_cum_ret.index, port_cum_ret.values, label="Rebalanced Index", linewidth=2.5)
ax2.plot(bench_cum_ret.index, bench_cum_ret.values, label="Benchmark", linewidth=2.5, alpha=0.85)
ax2.axhline(0, linewidth=0.8, alpha=0.4)
ax2.set_title("Cumulative Return (%)", fontweight="bold")
ax2.set_ylabel("Return (%)")
ax2.legend()
ax2.grid(True, alpha=0.3)

# Plot 3: Rolling Volatility
ax3 = axes[1, 0]
port_roll_vol = portfolio_daily_returns.rolling(30).std() * np.sqrt(TRADING_DAYS) * 100
bench_roll_vol = benchmark_daily_returns.rolling(30).std() * np.sqrt(TRADING_DAYS) * 100

ax3.plot(port_roll_vol.index, port_roll_vol.values, label="Rebalanced Index", linewidth=2)
ax3.plot(bench_roll_vol.index, bench_roll_vol.values, label="Benchmark", linewidth=2, alpha=0.85)
ax3.set_title("30-Day Rolling Volatility (Annualized)", fontweight="bold")
ax3.set_ylabel("Volatility (%)")
ax3.legend()
ax3.grid(True, alpha=0.3)

# Plot 4: Metrics Comparison
ax4 = axes[1, 1]
metric_names = ["Return (%)", "Volatility (%)", "Sharpe Ratio", "Max Drawdown (%)"]
index_vals = [portfolio_return, portfolio_volatility, portfolio_sharpe, portfolio_max_dd]
bench_vals = [benchmark_return, benchmark_volatility, benchmark_sharpe, benchmark_max_dd]

x = np.arange(len(metric_names))
width = 0.35

bars1 = ax4.bar(x - width / 2, index_vals, width, label="Rebalanced Index", alpha=0.85)
bars2 = ax4.bar(x + width / 2, bench_vals, width, label="Benchmark", alpha=0.85)

ax4.set_title("Performance Metrics Comparison", fontweight="bold")
ax4.set_xticks(x)
ax4.set_xticklabels(metric_names, fontsize=9)
ax4.legend()
ax4.grid(True, alpha=0.3, axis="y")
ax4.axhline(0, linewidth=0.8)

for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax4.text(
            bar.get_x() + bar.get_width() / 2,
            height,
            f"{height:.1f}",
            ha="center",
            va="bottom",
            fontsize=7
        )

plt.tight_layout()
chart_path = OUTPUT_DIR / "index_rebalancer_analysis.png"
plt.savefig(chart_path, dpi=300, bbox_inches="tight")
plt.show()

# ============================================================
# 9. EXPORT OUTPUTS
# ============================================================
summary_path = OUTPUT_DIR / "performance_summary.csv"
summary_df.to_csv(summary_path, index=False)

daily_df = pd.DataFrame({
    "Date": portfolio_values.index,
    "Rebalanced_Index_Value": portfolio_values.values,
    "Benchmark_Value": benchmark_values.values,
    "Rebalanced_Index_Daily_Return_%": (portfolio_values.pct_change() * 100).fillna(0).values,
    "Benchmark_Daily_Return_%": (benchmark_values.pct_change() * 100).fillna(0).values,
    "Relative_Performance_%": ((portfolio_values / benchmark_values - 1) * 100).values
})
daily_path = OUTPUT_DIR / "daily_performance.csv"
daily_df.to_csv(daily_path, index=False)

rebal_df = pd.DataFrame(rebalance_events)
if not rebal_df.empty:
    rebal_path = OUTPUT_DIR / "rebalancing_schedule.csv"
    rebal_df.to_csv(rebal_path, index=False)
else:
    rebal_path = None

print("\nSaved files:")
print(f" - {chart_path}")
print(f" - {summary_path}")
print(f" - {daily_path}")
if rebal_path:
    print(f" - {rebal_path}")

print("\n" + "=" * 70)
print("ANALYSIS COMPLETE")
print("=" * 70)
print(f"Portfolio Return: {portfolio_return:+.2f}%")
print(f"Benchmark Return: {benchmark_return:+.2f}%")
print(f"Alpha: {alpha:+.2f}%")
print(f"Portfolio Volatility: {portfolio_volatility:.2f}%")
print(f"Benchmark Volatility: {benchmark_volatility:.2f}%")
print(f"Portfolio Sharpe: {portfolio_sharpe:.3f}")
print(f"Benchmark Sharpe: {benchmark_sharpe:.3f}")
print(f"Portfolio Max Drawdown: {portfolio_max_dd:.2f}%")
print(f"Benchmark Max Drawdown: {benchmark_max_dd:.2f}%")