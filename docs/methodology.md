# Methodology & Implementation Conventions

[中文版本](methodology.zh-CN.md) · [Back to README](../README.md)

This document specifies the exact mathematical definitions, universe eligibility rules, causal lag conventions, and attribution formulas implemented in `microcap/`. The framework adapts and empirically replicates Industrial Securities' dual-dimension microcap timing methodology (*"How to Time China's Microcap Allocation Window? Historical Review, Return Decomposition, and Dual-Dimension Timing"*, 2026) over the sample **2009-01-05 to 2026-04-30** (backtest window: **2013-12-31 to 2026-04-30**).

---

## 1. Microcap Universe Reconstruction

- **Daily Eligibility Screening:** At each trading day close $T$, all A-share stocks are filtered to exclude:
  1. Special Treatment (`is_st == True`) stocks;
  2. Unopened post-IPO stocks (a stock becomes eligible only after its first observed non-limit-up session);
  3. Non-positive total market capitalization (`total_market_cap <= 0`);
  4. Delisted stocks (`date >= delisting_date`).
- **Size Ranking:** Eligible stocks are sorted ascending by closing `total_market_cap` (with `code` as deterministic tie-breaker). Ranks `1–400` form the reconstructed microcap basket (`micro`), and ranks `401–800` form the adjacent small-cap control group (`adjacent`).
- **Return Accrual & Missing Sessions:** Portfolios determined at close $T$ earn returns starting on trading session $T+1$. Adjusted prices use the latest effective backward adjustment factor (`hfq_factor`, matched causally via `join_asof`). Only strictly consecutive trading-session returns (`session_t - session_{t-1} == 1`) are counted to prevent suspension-reopening distortions; missing next-session constituent returns are booked as zero, with daily coverage reported separately.
- **Known Reconstruction Caveats:** Standalone historical delisting-risk warning (`*ST`/delisting warning) and suspension/resumption tables are not included in the local dataset; Shenwan Level-1 industries are backfilled from a fixed snapshot (introducing mild look-ahead risk into industry diffusion).

---

## 2. Dual-Dimension Timing Signals

Five daily sub-indicators are grouped into two equally weighted dimensions:

| Dimension | Indicator | Exact Implementation |
|---|---|---|
| **Market Breadth (50%)** | **MA20 Trend Breadth** | Fraction of non-ST stocks listed `> 180` calendar days whose backward-adjusted close exceeds its 20-session simple moving average. |
| **Market Breadth (50%)** | **Weight Diffusion** | 20-session compounded return of the local equal-weight all-A proxy minus the 20-session compounded return of CSI 300 Total Return (`H00300.CSI`). |
| **Market Breadth (50%)** | **Industry Diffusion** | Equal-weight daily return within each Shenwan Level-1 industry, compounded over 20 sessions; fraction of industries with positive 20-session return. |
| **Active Order Flow (50%)** | **Microcap Net Buying Intensity** | 5-day cumulative net active buying (`(active_buy - active_sell) * 1000` in RMB) divided by 5-day cumulative turnover (`amount`) across matched stocks in the monthly microcap basket, smoothed with $\text{EMA}_{10}$ (`span=10, adjust=False`). |
| **Active Order Flow (50%)** | **Relative Flow Momentum (20D)** | Daily strength spread (`micro_strength - csi_strength`) minus its strictly lagged 20-day moving average (minimum 10 valid observations), smoothed with $\text{EMA}_{10}$. |

### Active-Flow Basket Membership
- **Monthly Baseline (`--flow-frequency monthly`, default):** Uses the bottom-400 microcap constituents ranked at the **final trading close of the previous calendar month** for the entire current month. The large-cap control group uses exact daily CSI 300 constituents (`000300.SH_members`).
- **Weekly Sensitivity (`--flow-frequency weekly`):** Uses the bottom-400 constituents ranked at the **final trading close of the previous traded calendar week** (automatically carrying forward across full-week market holidays). This flag only alters the active-flow microcap basket.

### Causal Percentile Scoring
- Each of the five sub-indicators is converted into a strictly causal trailing **5-year** percentile rank (`[t - 5Y, t)`), excluding observation $t$ itself, requiring at least **252 valid prior observations**, and applying mid-rank (`0.5` weight) tie-breaking.
- Within-group scores are equal-weighted averages (`width_score` over 3 breadth percentiles; `flow_score` over 2 flow percentiles).
- The composite score is `combined_score = 0.5 * width_score + 0.5 * flow_score`.

---

## 3. Style-Rotation Backtest Engine

- **Initialization:** Initial NAV is `1.0` on `2013-12-31`, initialized in 100% CSI 300 Total Return (`weight = 0`).
- **Strict $T \to T+1 \to T+2$ Lag:**
  - **Day $T$ close:** Score $S_T > 0.50 \implies \text{target} = 1$ (100% Wind Microcap `8841431.WI`); $S_T < 0.50 \implies \text{target} = 0$ (100% CSI 300 Total Return `H00300.CSI`). Exact ties (`0.50`) or missing scores carry forward the previous target.
  - **Day $T+1$ close:** Portfolio rebalances to day $T$'s target weight (`close_weight = target.shift(1)`). Two-way nominal turnover is $\text{TO}_t = 2 \cdot |w^{\text{close}}_t - w^{\text{ret}}_t|$ (200% on a full style switch), incurring `one_way_fee = 0.001` (10 bps per leg, or 20 bps per full switch).
  - **Day $T+2$:** Portfolio accrues index returns under the newly executed weight (`return_weight = target.shift(2)`):
    $$r^{\text{net}}_t = \left(1 + w^{\text{ret}}_t r_{\text{micro},t} + (1 - w^{\text{ret}}_t) r_{\text{csi},t}\right)(1 - f \cdot \text{TO}_t) - 1$$
- **Benchmark & Metrics:** The primary equity benchmark is a daily rebalanced **50/50** portfolio of Wind Microcap and CSI 300 Total Return. CAGR uses exact calendar days ($\text{NAV}_T^{365.25/\Delta d} - 1$); annualized volatility scales daily return standard deviation by $\sqrt{252}$.

---

## 4. Return Decomposition & Tail-Risk Attribution

- **Rebalancing Frequency Decomposition:** Compares adjacent frequency pairs (`quarter -> month`, `month -> week`, `week -> day`) via three portfolios:
  1. Slow-frequency equal-weight portfolio;
  2. Intermediate portfolio that updates constituents at the fast frequency while preserving drifted weights of retained stocks and distributing sale proceeds equally across additions (resetting to equal weights only on slow rebalance dates);
  3. Fast-frequency equal-weight portfolio.
  Daily log-return differences are annualized (`252 / (N - 1)`) into additive **constituent replacement (`selection`)** and **equal-weight reset (`equal_weight`)** components.
- **Lottery-Effect Skewness:** Evaluates month-end to next-month-end stock returns across bottom-400 (`micro`) vs. ranks 401–800 (`adjacent`), reporting sample skewness, 99th-percentile return (`p99`), and tail-event frequencies (`> +50%`, `< -10%`, `< 0%`).
- **Phase Tail-Risk Analysis:** Splits 2013–2026 into three structural regimes (`2013–2016`, `2017–2023`, `2024–2026`) and measures Wind Microcap relative maximum drawdown, down-day relative volatility, and worst 1% daily relative return against the local equal-weight all-A proxy.

---

## 5. Multi-Asset Gold Overlay

- Spot gold prices (`AU9999.SGE`, RMB/gram) are strictly 1:1 aligned to the 2,997 equity backtest trading dates (raising an error on missing, duplicate, or non-positive prices).
- Tested fixed gold weights: `10%, 20%, 25%, 30%, 40%, 50%` (configurable in `config/research.json`).
- Daily rebalanced returns combine $(1 - w_G)$ in net-of-fee Combined Rotation with $w_G$ in `AU9999.SGE`, benchmarked against a matched $(1 - w_G)$ 50/50 equity mix plus $w_G$ gold. Cross-asset gold rebalancing assumes zero additional trading fee.
