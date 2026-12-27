# Verification & Sensitivity Log

[中文版本](validation.zh-CN.md) · [Back to README](../README.md)

This log documents automated unit-test checks, full-sample empirical backtest verification (**2013-12-31 to 2026-04-30**, 2,997 trading days), index reconstruction tracking diagnostics, and weekly vs. monthly flow-basket sensitivity checks. All summary tables are stored in [`results/monthly/`](../results/monthly/) and [`results/weekly/`](../results/weekly/).

---

## 1. Data Integrity & Automated Tests

- **Database vs. Parquet Audit:** All 8 core business tables in MySQL (`43,091,758` rows; `43,095,965` including `gold_daily`) matched the local Parquet lake 1:1 on row counts and min/max dates; both backtest SQL views (`backtest_price`, `backtest_fundamentals`) verified readable.
- **Gold Calendar Alignment:** `AU9999.SGE` matched all `2,997` equity backtest sessions with zero nulls or duplicates, producing `17,982` daily rows across 6 fixed-weight overlays (`10%`–`50%`).
- **Unit Test Coverage (`tests/`):**
  - `test_execution_close_and_next_day_exposure`: Verifies causal $T \to T+1 \to T+2$ weight shifting, 10 bps one-way / 20 bps full-switch fee deduction, tie/missing forward-fill, and 50/50 benchmark compounding.
  - `test_rank_uses_only_prior_observations`: Verifies strictly causal trailing percentile calculation (current observation excluded from its own rank window).
  - `test_weekly_members_use_previous_traded_week_across_holiday`: Verifies weekly flow-basket carryover across full-week market holidays (e.g., Lunar New Year).
  - `test_same_gold_weight_in_strategy_and_benchmark`: Verifies daily gold-overlay weighting, matched benchmark pairing, relative NAV ratio, and annual return aggregation.

---

## 2. Equity Style-Rotation Verification (Monthly Baseline)

Backtest window: **2013-12-31 – 2026-04-30** (`2,997` trading days, `10 bps` one-way fee):

| Portfolio / Strategy | CAGR | Ann. Vol | Max Drawdown | Calmar | Sharpe ($R_f=2\%$) | Relative CAGR vs. 50/50 |
|---|---:|---:|---:|---:|---:|---:|
| **Combined Rotation (Dual)** | **42.54%** | **25.01%** | **−32.27%** | **1.32** | **1.62** | **+16.12%** |
| Active Order Flow Only | 34.95% | 26.07% | −48.17% | 0.73 | 1.26 | +9.93% |
| Market Breadth Only | 30.40% | 24.21% | −34.79% | 0.87 | 1.17 | +6.23% |
| 50/50 Daily Rebalanced Benchmark | 22.75% | 23.65% | −41.04% | 0.55 | 0.88 | — |
| Pure Wind Microcap (`8841431.WI`) | 36.87% | 31.06% | −48.17% | 0.77 | 1.12 | — |
| CSI 300 Total Return (`H00300.CSI`) | 8.47% | 21.35% | −46.06% | 0.18 | 0.30 | — |

- Total full style switches: **207** (`16.79×` annualized one-way turnover; average holding period `14.4` trading days).
- Fraction of trading days invested in microcaps: **52.30%**.
- Calendar-year win rate vs. 50/50 benchmark: **13 / 13** (`2014–2026 YTD`).

---

## 3. Microcap Index Reconstruction Diagnostics

Over **2010-01-04 – 2026-04-30**:

- **Daily Return Correlation vs. `8841431.WI`:** `99.49%` (reference report: `99.99%` over its sample).
- **Annualized Tracking Error:** `3.48%` (reference report: `0.44%`).
- **Average Valid Daily Return Coverage:** `99.66%`.
- **Gross Annualized Return (2010–2026):** Reconstructed Bottom-400 `47.80%` vs. Ranks 401–800 `19.69%`.
- **Largest Single-Day Deviation:** `2015-07-10` (simulated `+9.89%` vs. Wind `+6.13%`, `99%` valid coverage), primarily attributable to market-wide trading halts and missing standalone historical suspension/delisting-risk flags. The top 50 daily outliers are archived in [`results/monthly/tracking_outliers.csv`](../results/monthly/tracking_outliers.csv).

---

## 4. Gold Overlay Verification

Illustrative **60% Combined Rotation / 40% Gold (`AU9999.SGE`)** vs. matched 40% Gold benchmark:

| Metric | 60% Rotation + 40% Gold | 60% (50/50 Bench) + 40% Gold | Relative |
|---|---:|---:|---:|
| CAGR | **30.96%** | 19.61% | +9.48% |
| Annualized Volatility | **16.21%** | 15.56% | 7.42% |
| Max Drawdown | **−21.49%** | −27.14% | −11.77% |
| Calmar Ratio | **1.44** | 0.72 | 0.81 |
| Sharpe Ratio ($R_f=2\%$) | **1.79** | 1.13 | — |

Daily return correlation between `AU9999.SGE` and Combined Rotation is **0.0126** (`0.0234` vs. Wind Microcap; `0.0385` vs. CSI 300).

---

## 5. Sensitivity Check: Monthly vs. Weekly Flow Basket

Holding the sample (`2013-12-31 – 2026-04-30`), execution lag, fee rate (`10 bps`), market breadth signals, and benchmark identical, updating the active-flow microcap constituent list weekly instead of monthly improves both return and drawdown while reducing turnover:

| Strategy | Monthly CAGR | Weekly CAGR | Monthly Max DD | Weekly Max DD |
|---|---:|---:|---:|---:|
| Active Order Flow Only | 34.95% | **38.43%** | −48.17% | **−46.19%** |
| Combined Rotation (Dual) | 42.54% | **43.74%** | −32.27% | **−30.18%** |
| Combined + 40% Gold | 30.96% | **31.61%** | −21.49% | **−19.56%** |

Total switches decrease from **207** (monthly) to **193** (weekly). The monthly basket remains the primary baseline to stay aligned with the reference report; pass `--flow-frequency weekly` to run the weekly specification.
