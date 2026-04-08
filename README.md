
# Stock Index Replicator & Rebalancer (NIFTY Data)

A Python project that simulates **equity index construction and quarterly portfolio rebalancing** using historical NIFTY stock data.

This project demonstrates the core concepts used by index providers and passive investment funds: portfolio construction, rebalancing strategies, and performance analysis.

---

# Project Overview

This project builds a simplified **equity index** using a small set of NIFTY stocks and simulates how the portfolio evolves over time.

The system:

1. Loads historical stock price data from CSV files
2. Constructs an equal-weighted portfolio
3. Implements **quarterly rebalancing**
4. Tracks portfolio value over time
5. Compares the portfolio performance with a benchmark
6. Calculates financial metrics such as return, volatility, Sharpe ratio, and drawdown
7. Generates visualizations and performance reports

---

# Why This Project

Index providers and financial institutions regularly maintain stock indices by adjusting weights and rebalancing portfolios.

This project demonstrates:

- Portfolio construction
- Index methodology concepts
- Rebalancing logic
- Financial performance evaluation
- Time series financial analysis

These concepts are commonly used in index research, asset management, and quantitative finance.

---

# Technology Stack

| Component | Technology | Purpose |
|--------|--------|--------|
| Language | Python | Core implementation |
| Data Processing | Pandas | Financial data manipulation |
| Numerical Computing | NumPy | Portfolio calculations |
| Visualization | Matplotlib | Financial charts |
| Dataset | Kaggle NIFTY stock data | Historical market prices |

---

# Project Structure

```
stock-index-rebalancer/
│
├── data/
│   ├── RELIANCE.csv
│   ├── TCS.csv
│   ├── INFY.csv
│   └── ...
│
├── outputs/
│   ├── performance_summary.csv
│   ├── daily_performance.csv
│   ├── rebalancing_schedule.csv
│   └── index_rebalancer_analysis.png
│
├── index_rebalancer_real_data.py
├── requirements.txt
└── README.md
```

---

# How It Works

## 1. Load Historical Stock Data

The script loads stock CSV files from the `data/` folder and constructs a **price matrix** containing the closing price of each stock over time.

Example columns:

```
Date | RELIANCE | TCS | INFY | HDFCBANK | ICICIBANK
```

---

## 2. Portfolio Construction

The portfolio is initialized using **equal weighting**.

Example:

| Stock | Weight |
|------|------|
Reliance | 20%
TCS | 20%
Infosys | 20%
HDFC Bank | 20%
ICICI Bank | 20%

This means each stock receives the same capital allocation.

---

## 3. Quarterly Rebalancing

Over time, stock prices change and the weights drift away from the original allocation.

To maintain equal weighting, the portfolio is **rebalanced every quarter**.

Quarterly rebalancing months:

- March
- June
- September
- December

Rebalancing ensures:

- overperforming stocks are partially sold
- underperforming stocks are bought

This keeps the portfolio aligned with the intended allocation.

---

# Financial Metrics Calculated

The project calculates several common financial metrics.

### Total Return

Measures overall portfolio growth.

Return = (Final Value / Initial Value − 1)

---

### Volatility

Annualized volatility measures the risk of the portfolio.

Volatility = StdDev(Daily Returns) × √252

---

### Sharpe Ratio

Measures risk-adjusted returns.

Sharpe Ratio = (Return − Risk Free Rate) / Volatility

---

### Maximum Drawdown

Shows the largest decline from peak portfolio value.

This helps measure downside risk.

---

### Alpha

Measures the excess return relative to the benchmark.

Alpha = Portfolio Return − Benchmark Return

---

# Output Files

After running the script, the following files are generated in `outputs/`.

### Performance Summary

`performance_summary.csv`

Contains:

- return
- volatility
- Sharpe ratio
- drawdown
- alpha

---

### Daily Performance Data

`daily_performance.csv`

Tracks:

- daily portfolio value
- benchmark value
- daily returns

---

### Rebalancing Schedule

`rebalancing_schedule.csv`

Contains all quarterly rebalance dates.

---

### Performance Visualization

`index_rebalancer_analysis.png`

The chart includes:

- portfolio vs benchmark value
- cumulative returns
- rolling volatility
- performance metric comparison

---

# How to Run

### 1. Clone the repository

```
git clone https://github.com/yourusername/stock-index-rebalancer.git
cd stock-index-rebalancer
```

### 2. Install dependencies

```
pip install pandas numpy matplotlib
```

or

```
pip install -r requirements.txt
```

### 3. Add dataset

Place your Kaggle stock CSV files inside the `data/` folder.

Example:

```
data/
RELIANCE.csv
TCS.csv
INFY.csv
```

### 4. Run the script

```
python index_rebalancer_real_data.py
```

---

# Key Learning Outcomes

This project demonstrates understanding of:

- equity index construction
- portfolio weighting
- periodic portfolio rebalancing
- financial performance metrics
- time series financial analysis
- Python for quantitative finance

---

# Possible Extensions

Future improvements could include:

- transaction cost modeling
- market-cap weighted portfolios
- risk parity portfolios
- additional financial ratios
- real NIFTY index benchmark integration
- automated data ingestion using financial APIs

---

# Author

Buena Peninnah Quadros  
B.Tech Information Technology  
Manipal Institute of Technology
