# Timing China's Microcaps: Developing and Backtesting a Dual-Dimension Style-Rotation Strategy with Gold Diversification

**Empirical Replication, Execution Stress Testing, and Multi-Asset Risk Budgeting (2013–2026)**

[中文版研究报告](report.zh-CN.md) · [Back to README](../README.md) · [Download PDF](../reports/China_Microcap_Rotation_Report_EN.pdf)

---

## Executive Summary

China's A-share microcap universe—the smallest 400 non-ST stocks by total market capitalization—has generated extraordinary long-run returns (**36.87% CAGR**, 47.9× wealth growth from December 2013 through April 2026), yet regulatory reforms and crowded quantitative positioning have severely intensified its left-tail crash risk. Relative to an equal-weight A-share market proxy, microcap relative maximum drawdown deepened from **−8.90%** (2013–2016) to **−26.45%** (2024–April 2026), highlighted by a **−46.73%** peak-to-trough collapse during the early-2024 quant/DMA liquidity unwind. Permanent buy-and-hold exposure is therefore increasingly unsuitable for risk-constrained mandates.

We construct, empirically test, and stress-test a suite of systematic equity style-rotation strategies—**Market Breadth Only**, **Active Order Flow Only**, **Dual-Dimension Combined Rotation**, and a **Core-Satellite Gold Overlay**—rotating between the Wind Microcap Index (`8841431.WI`) and CSI 300 Total Return (`H00300.CSI`) under a strictly causal $T \to T+1 \to T+2$ execution lag and 10 bps one-way transaction costs (20 bps per full switch). Across 2,997 trading days (December 31, 2013 – April 30, 2026), **Combined Rotation** achieves a **42.54% CAGR**, **−32.27% maximum drawdown**, **1.32 Calmar ratio**, **1.62 Sharpe ratio** ($R_f=2\%$; 1.52 arithmetic), **2.30 Sortino ratio**, and **1.31 Information Ratio** against the 50/50 daily rebalanced benchmark (22.75% CAGR, −41.04% MDD, 0.88 Sharpe), outperforming in **all 13 calendar years** while holding microcaps on only 52.30% of trading days. Pairing equity rotation with an illustrative **40% domestic gold overlay** (`AU9999.SGE`, daily correlation **0.0126**) compresses volatility to **16.21%**, narrows maximum drawdown to **−21.49%**, and lifts the Sharpe ratio to **1.79** (Sortino 2.59) at a **30.96% CAGR**. Fee sensitivity analysis establishes one-way breakeven costs of **54.2 bps** versus the 50/50 benchmark and **22.0 bps** versus static microcaps, framing clear boundaries for institutional deployment.

---

## 1. Introduction and Investment Problem

China's onshore equity market exhibits one of the strongest empirical size premia worldwide. Over the 12.33-year sample from December 31, 2013 to April 30, 2026, the Wind Microcap Index (`8841431.WI`) compounded at **36.87% per annum** (47.9×), outpacing the large-cap CSI 300 Total Return Index (`H00300.CSI`) at **8.47%** (2.7×) by more than 28 percentage points annually. Three economic and portfolio-construction mechanisms underpin this persistent premium:

1. **Composite Distress, Illiquidity, and Information Risk Premia:** Extreme small-cap issuers exhibit higher financial fragility, tighter financing constraints, thin institutional coverage, and substantial trading friction—requiring investors to demand systematic compensation for default/distress risk (Chan & Chen, 1991), illiquidity (Amihud & Mendelson, 1986; Amihud, 2002), and incomplete investor recognition (Merton, 1987).
2. **Positive Skewness ("Lottery Effect"):** Low valuation bases generate highly right-skewed cross-sectional return distributions driven by restructurings, thematic catalysts, and retail flows (De Moor & Sercu, 2013).
3. **Systematic Reconstitution Turnover:** Continuously rotating into the bottom 400 names harvests stocks that graduate upward in market capitalization while re-entering oversold small caps, maintaining pure extreme-size exposure.

However, the risk profile of static microcap ownership has undergone a structural regime shift. Prior to 2017, restricted IPO supply under China's approval-based listing system endowed microcaps with substantial "shell value"—effectively an implicit put option cushioning downside risk. Subsequent registration-based IPO reforms and strict delisting rules eroded this floor, while rapid growth in leveraged quantitative market-neutral and Direct Market Access (DMA) funds amplified synchronized crowding risk. Relative to an equal-weight all-A proxy, microcap relative maximum drawdown expanded from **−8.90%** (2013–2016) to **−21.68%** (2017–2023) and **−26.45%** (2024–April 2026). Over the same regimes, the worst 1% daily relative return worsened from **−1.75%** and **−1.56%** to **−5.56%**, and down-day relative volatility nearly tripled from 5.20% to 15.18%. During the January–February 2024 quant/DMA liquidity crisis alone, Wind Microcap plunged **−46.73%** peak-to-trough.

**Research Question:** Can a transparent, rules-based trading strategy—grounded in observable market breadth and marginal active order flow—capture China's microcap return premium while systematically sidestepping severe liquidity drawdowns, and how effectively does a low-correlation gold overlay improve portfolio-level risk-adjusted performance? Our three-pillar architecture—**Capture, Rotate, Diversify**—addresses this question directly.

---

## 2. Data and Trading Strategy Methodology

### 2.1 Data Architecture and Sample Scope

We build an auditable daily A-share research panel spanning **2009 through April 30, 2026** (43.09 million records across eight relational tables): Sina Finance unadjusted stock prices and market capitalization, Juyuan stock-level active buying and selling turnover, QDC backward adjustment factors (matched causally via as-of effective dates), Wind Microcap (`8841431.WI`), CSI 300 Total Return (`H00300.CSI`) with exact daily constituent histories, and Shanghai Gold Exchange spot bullion (`AU9999.SGE`). Pre-2014 records provide warm-up history for rolling percentile rankings and microcap basket reconstruction (from January 2010). The trading strategy backtest covers **December 31, 2013 through April 30, 2026** (**2,997 trading days**, 12.33 calendar years), with strict one-to-one calendar alignment across equity and gold series. Compound annual growth rates (CAGR) are computed over exact calendar days ($\text{NAV}_T^{365.25/\Delta d}-1$); annualized volatility scales daily return standard deviation by $\sqrt{252}$.

### 2.2 Dual-Dimension Signal Construction

Adapting the quantitative framework of Industrial Securities (2026), we develop two independent signal families—each capturing a distinct economic condition required for microcap outperformance—and evaluate them both standalone and combined:

**Dimension 1 — Market Breadth (50% weight):** Measures whether equity gains are diffusing broadly across stocks and sectors (favorable for realizing microcap lottery skewness) rather than concentrating in mega-cap leaders:
1. *MA20 Trend Breadth ($B^{\text{MA20}}_t$):* Fraction of non-ST A-share stocks listed $>180$ calendar days whose backward-adjusted close $P^{\text{adj}}_{i,t}$ exceeds its 20-day simple moving average:
   $$B^{\text{MA20}}_t = \frac{1}{N_t}\sum_{i \in U_t}\mathbf{1}\!\left(P^{\text{adj}}_{i,t} > \frac{1}{20}\sum_{k=0}^{19}P^{\text{adj}}_{i,t-k}\right)$$
2. *Weight Diffusion ($B^{\text{Spread}}_t$):* 20-day compounded return of a local equal-weight all-A portfolio (using strictly consecutive trading-session returns to prevent suspension-reopening distortion) minus the 20-day CSI 300 Total Return.
3. *Industry Diffusion ($B^{\text{Ind}}_t$):* Fraction of Shenwan Level-1 industries posting positive 20-day equal-weight compounded returns.

**Dimension 2 — Marginal Active Order Flow (50% weight):** Measures whether active, buyer-initiated trading capital is flowing into microcaps relative to large caps. Each month's microcap basket (`Micro`) locks the bottom 400 eligible stocks (non-ST, opened post-IPO, positive market cap, not delisted) ranked at the *prior month-end close*, while the large-cap control (`CSI300`) uses exact daily CSI 300 constituents. For basket $g \in \{\text{Micro}, \text{CSI300}\}$, 5-day cumulative net active buying intensity over stocks with valid active flow ($\text{NetBuy}_{i,s}$, converted from thousands to RMB) and positive turnover ($\text{Amt}_{i,s}$) is:

$$F_{g,t} = \frac{\sum_{s=t-4}^{t}\sum_{i \in g}\text{NetBuy}_{i,s}}{\sum_{s=t-4}^{t}\sum_{i \in g}\text{Amt}_{i,s}}$$

To suppress daily microstructure noise, both order-flow indicators are smoothed with an exponential moving average ($\text{EMA}_{10}$, $\alpha = 2/11$): *microcap buying intensity*, $\widetilde{L}_t = \text{EMA}_{10}(F_{\text{Micro},t})$, and *relative flow momentum*, computed from the daily spread $D_t = F_{\text{Micro},t} - F_{\text{CSI300},t}$ relative to its strictly lagged 20-day mean ($\ge 10$ valid observations):

$$\widetilde{\Delta}_t = \text{EMA}_{10}\!\left(D_t - \frac{1}{20}\sum_{k=1}^{20} D_{t-k}\right)$$

**Causal Percentile Normalization and Composite Score:** Each of the five indicators $X_t$ is transformed into a strictly causal trailing 5-year percentile rank $P_t(X) \in [0,1]$ using only observations prior to day $t$ ($[t-5\text{Y}, t)$, minimum 252 valid days, mid-rank tie-breaking):

$$P_t(X) = \frac{\sum_{\tau < t}\mathbf{1}(X_\tau < X_t) + 0.5\sum_{\tau < t}\mathbf{1}(X_\tau = X_t)}{N_t}, \qquad S_t = 0.50\, S^{\text{Breadth}}_t + 0.50\, S^{\text{Flow}}_t$$

where $S^{\text{Breadth}}_t$ averages the three breadth percentiles and $S^{\text{Flow}}_t$ averages $P_t(\widetilde{L})$ and $P_t(\widetilde{\Delta})$.

### 2.3 Execution Protocol, Transaction Costs, and Gold Overlay

Every trading strategy obeys a strict **$T \to T+1 \to T+2$** execution protocol eliminating look-ahead bias:
- **Signal ($T$ close):** If $S_T > 0.50$, target 100% Wind Microcap (`1`); if $S_T < 0.50$, target 100% CSI 300 Total Return (`0`). Exact ties (`0.50`) or missing values carry forward the prior signal; the portfolio initializes in CSI 300 on December 31, 2013.
- **Execution ($T+1$ close):** Rebalancing occurs at the next session's close. Two-way nominal turnover is $\text{TO}_t = 2\,|w^{\text{close}}_t - w^{\text{ret}}_t|$ (200% on a full style switch), incurring a **10 bps one-way fee per equity leg** ($f = 0.001$, or 20 bps per full switch).
- **Return Accrual ($T+2$):** Net daily portfolio return is $r^{\text{net}}_t = (1 + w^{\text{ret}}_t r_{\text{micro},t} + (1 - w^{\text{ret}}_t) r_{\text{csi},t})(1 - f \cdot \text{TO}_t) - 1$.

Our primary equity benchmark is a **50/50 Daily Rebalanced** portfolio of Wind Microcap and CSI 300 TR. Because equity style rotation cannot hedge systemic cross-market deleveraging (when microcap–large-cap correlation spikes toward one), we evaluate a **Core-Satellite Gold Overlay** combining $(1-w_G)$ in net-of-fee Combined Rotation with $w_G \in \{10\%, 20\%, 25\%, 30\%, 40\%, 50\%\}$ in daily-rebalanced `AU9999.SGE`, benchmarked against a matched $w_G$-gold / $(1-w_G)$ 50/50 mix.

---

## 3. Empirical Backtest Results and Risk-Adjusted Evaluation

### 3.1 Equity Strategy Comparison and Dual-Dimension Synergy

Table 1 reports full-sample performance across all active trading strategies and passive equity benchmarks. Following standard portfolio evaluation, Sharpe is computed as $(\text{CAGR}-R_f)/\sigma$ and Sortino as $(\text{CAGR}-R_f)/\text{DD}_0$ with $R_f = 2.0\%$ and downside deviation below zero ($\text{DD}_0$); arithmetic Sharpe ratios are reported alongside in the table notes.

**Table 1: Equity Trading Strategies vs. Benchmarks (Dec 31, 2013 – Apr 30, 2026; 10 bps One-Way Fee)**

| Portfolio / Strategy | CAGR | Ann. Vol | Max DD | Calmar | Sharpe ($R_f$=2%) | Sortino ($R_f$=2%) | IR vs. 50/50 | Wealth Mult. |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Combined Rotation (Dual)** | **42.54%** | **25.01%** | **−32.27%** | **1.32** | **1.62** | **2.30** | **1.31** | **79.0×** |
| Market Breadth Only | 30.40% | 24.21% | −34.79% | 0.87 | 1.17 | 1.64 | 0.50 | 26.4× |
| Active Order Flow Only | 34.95% | 26.07% | −48.17% | 0.73 | 1.26 | 1.77 | 0.80 | 40.2× |
| 50/50 Daily Rebalanced (Bench.) | 22.75% | 23.65% | −41.04% | 0.55 | 0.88 | 1.20 | — | 12.5× |
| Pure Wind Microcap | 36.87% | 31.06% | −48.17% | 0.77 | 1.12 | 1.51 | 0.94 | 47.9× |
| CSI 300 Total Return | 8.47% | 21.35% | −46.06% | 0.18 | 0.30 | 0.42 | −0.95 | 2.7× |

*Notes:* Arithmetic Sharpe ($R_f=2\%$) is **1.52** for Combined (1.70 at $R_f=0\%$), **0.93** for 50/50, and **1.14** for Pure Microcap. Tracking error vs. 50/50 is **12.31%** for Combined, yielding an Information Ratio of **1.31** (geometric relative CAGR 16.12% / TE; arithmetic IR = **1.29**). Combined holds microcaps on **52.30%** of trading days, confirming that outperformance reflects timing skill rather than permanent microcap overweighting.

![Cumulative Wealth and Drawdowns](../assets/charts/01_equity_curves.png)

Combined Rotation compounds capital **79.0×** (vs. 12.5× for 50/50 and 47.9× for Pure Microcap), delivering **+19.79% annual excess return** over the 50/50 benchmark and **+5.67% over buy-and-hold microcaps**, while reducing maximum drawdown by nearly 16 percentage points relative to pure microcaps (−32.27% vs. −48.17%). Most notably, the two timing dimensions exhibit **strict Pareto synergy**: Market Breadth alone curbs crash severity (−34.79% MDD) at moderate return (30.40% CAGR), whereas Active Order Flow captures stronger upside (34.95% CAGR) but fails to avert the full −48.17% microcap crash. Integrating both signals simultaneously elevates CAGR to **42.54%** *and* compresses maximum drawdown to **−32.27%**, nearly doubling the Calmar ratio (1.32 vs. 0.73–0.87) and lifting Sharpe to **1.62**.

### 3.2 Regime Resilience and Calendar-Year Consistency

A critical concern in Chinese equity backtests is dependence on the 2015 retail boom-bust cycle. While Combined Rotation earned **+294.96%** in 2015 (vs. +90.61% for 50/50), excluding 2015 entirely leaves strong compounding: from **January 2016 through April 2026**, Combined Rotation still grew **11.13×** compared with **3.92×** for 50/50 and **8.16×** for Pure Microcap. Furthermore, Combined Rotation outperformed the 50/50 benchmark in **all 13 calendar years (2014–2026 YTD)**:
- **Broad Bear Markets:** Limited losses to **−6.81%** in 2018 (vs. −18.26% for 50/50 and −23.64% for CSI 300) and stayed positive in 2022 (**+1.80%** vs. −3.11% for 50/50).
- **Early-2024 Quant/DMA Crash:** Shifted defensively ahead of cascading liquidations, holding January–February 2024 maximum drawdown to **−9.93%** versus **−46.73%** for Wind Microcap and **−26.96%** for 50/50; full-year 2024 return reached **+34.06%** (full-year MDD −17.06%) versus +10.00% for Pure Microcap and +16.72% for 50/50.

![Calendar Year Performance](../assets/charts/02_annual_returns.png)

### 3.3 Robustness Tests and Transaction Cost Stress Analysis

We conduct three formal robustness and implementation stress tests:
1. **Fee-Adjusted Execution Replay:** Replaying archived signals through a standalone mark-to-market accounting engine—which charges 10 bps per leg on *both* the active strategy and the 50/50 benchmark's daily rebalancing—produces **42.74%** vs. **22.64%** CAGR (relative wealth CAGR **16.38%**). The +20 bps difference relative to Table 1's 42.54% stems solely from inheriting the pre-2014 signal position on Day 1 rather than forcing an initial CSI 300 holding.
2. **Weekly vs. Monthly Flow-Basket Membership:** Updating the active-flow microcap basket weekly (prior trading week-end close) instead of monthly *reduces* total switches from **207 to 193** (15.65× one-way turnover), raises CAGR from **42.54% to 43.74%**, cuts MDD from **−32.27% to −30.18%**, and improves Sharpe (**1.62 → 1.67**) and Calmar (**1.32 → 1.45**)—confirming parameter robustness rather than fragile monthly overfitting.
3. **Turnover and Transaction Cost Sensitivity:** Over 12.33 years, the baseline Combined strategy executes **207 style switches** (**16.79×** annualized one-way turnover; average holding period **14.4 trading days**), generating a −4.87% annual drag at 10 bps (gross 0 bp CAGR = 47.41%). Table 2 evaluates net performance up to 75 bps one-way cost.

**Table 2: Transaction Cost Stress Test — Combined Rotation (207 Switches; 16.79× One-Way Annual Turnover)**

| One-Way Fee (Per Switch) | Net CAGR | Ann. Vol | Max DD | Calmar | Sharpe ($R_f$=2%) | Excess vs. 50/50 |
|---|---:|---:|---:|---:|---:|---:|
| 0 bps (Gross) | 47.41% | 24.99% | −32.14% | 1.48 | 1.82 | +24.66% |
| **10 bps (20 bps, Base)** | **42.54%** | **25.01%** | **−32.27%** | **1.32** | **1.62** | **+19.79%** |
| 20 bps (40 bps) | 37.81% | 25.06% | −32.41% | 1.17 | 1.43 | +15.06% |
| 30 bps (60 bps) | 33.24% | 25.13% | −32.54% | 1.02 | 1.24 | +10.49% |
| 50 bps (100 bps) | 24.52% | 25.36% | −32.81% | 0.75 | 0.89 | +1.77% |
| 75 bps (150 bps) | 14.37% | 25.73% | −40.63% | 0.35 | 0.48 | −8.38% |

![Fee Sensitivity Stress Test](../assets/charts/04_fee_sensitivity.png)

Exact breakeven one-way transaction costs are **54.2 bps** (108.4 bps per switch) against the 50/50 benchmark and **22.0 bps** (44.1 bps per switch) against static Wind Microcap. While the strategy retains substantial alpha margin over a balanced passive benchmark even under harsh friction, outperforming buy-and-hold microcaps net of fees requires disciplined execution below 22 bps one-way.

### 3.4 Multi-Asset Gold Overlay and Diversification Benefit

The worst equity drawdown (−32.27%) occurred during the June–July 2015 market-wide deleveraging, when both microcaps and large caps plunged simultaneously. Domestic spot gold (`AU9999.SGE`, standalone 12.53% CAGR, 14.88% vol, −25.61% MDD) exhibits virtually **zero daily correlation** with Combined Rotation (**0.0126**; 0.0234 vs. Wind Microcap; 0.0385 vs. CSI 300), providing highly efficient risk reduction. Table 3 summarizes fixed-weight overlays from 0% to 50%.

**Table 3: Core-Satellite Gold Overlay Performance (Dec 31, 2013 – Apr 30, 2026; Daily Rebalanced)**

| Gold Weight | Strategy CAGR | Strategy Vol | Strategy MDD | Calmar | Sharpe ($R_f$=2%) | Sortino ($R_f$=2%) | Wealth Mult. | Matched Bench. (CAGR / MDD / Sharpe) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0% | 42.54% | 25.01% | −32.27% | 1.32 | 1.62 | 2.30 | 79.0× | 22.75% / −41.04% / 0.88 |
| 10% | 39.72% | 22.58% | −29.68% | 1.34 | 1.67 | 2.38 | 61.8× | 22.10% / −37.72% / 0.94 |
| 20% | 36.85% | 20.26% | −27.03% | 1.36 | 1.72 | 2.46 | 47.8× | 21.35% / −34.29% / 1.01 |
| 25% | 35.39% | 19.17% | −25.67% | 1.38 | 1.74 | 2.50 | 41.9× | 20.95% / −32.54% / 1.04 |
| 30% | 33.92% | 18.12% | −24.30% | 1.40 | 1.76 | 2.54 | 36.6× | 20.52% / −30.77% / 1.07 |
| **40% (Illust.)** | **30.96%** | **16.21%** | **−21.49%** | **1.44** | **1.79** | **2.59** | **27.8×** | **19.61% / −27.14% / 1.13** |
| 50% | 27.95% | 14.63% | −18.61% | 1.50 | 1.77 | 2.59 | 20.9× | 18.62% / −23.42% / 1.17 |

![Gold Overlay Frontier](../assets/charts/03_gold_frontier.png)

At an illustrative **60% Equity Rotation / 40% Gold** allocation (selected for risk-budgeting illustration, not ex-post optimization), volatility drops 35% (25.01% → **16.21%**), maximum drawdown falls by one-third (−32.27% → **−21.49%**), and geometric Sharpe reaches its sample peak at **1.79** (arithmetic $R_f=2\%$: 1.52 → **1.69**; Sortino **2.59**; Calmar **1.44**), outperforming the matched 40%-gold benchmark (19.61% CAGR, −27.14% MDD, 1.13 Sharpe) in every calendar year.

### 3.5 Microcap Return Anatomy and Rebalancing Attribution

Independent bottom-up reconstruction from January 2010 explains why microcap excess returns are so heavily concentrated at the bottom tier:
- **Extreme Size Cliff:** Reconstructed bottom-400 gross CAGR is **47.80%** versus **19.69%** for ranks 401–800.
- **Right-Tail Lottery Distribution:** Across monthly stock-months ($N=76,476$ vs. $76,700$), bottom-400 stocks display more than triple the skewness (**9.68** vs. **3.01**), higher 99th-percentile monthly return (**54.97%** vs. **46.54%**), and higher incidence of $>50\%$ monthly surges (**1.21%** vs. **0.83%**).
- **Rebalancing Frequency Attribution:** Decomposing annualized log-return gains from faster rebalancing shows **+8.84% p.a.** moving from quarterly to monthly (+9.81% constituent replacement, −0.97% equal-weight reset) and **+7.76% p.a.** from monthly to weekly (+11.88% replacement, −4.12% reset), whereas weekly to daily turns slightly negative (**−0.54% p.a.**) as **+1.52%** replacement gain is outweighed by **−2.06%** daily reweighting drag—indicating that weekly-to-monthly reconstitution captures the bulk of the structural premium without excessive churn.

![Regime Risk and Rebalancing Attribution](../assets/charts/05_regime_and_attribution.png)

---

## 4. Practical Implications and Methodological Limitations

### 4.1 Implications for Institutional Portfolio Management

Translating these empirical findings into a live mandate requires three practical adaptations:
1. **Risk-Budgeted Multi-Asset Sizing:** Rather than optimizing gold weight in-sample, managers should calibrate $w_G$ directly to mandate volatility or drawdown budgets (e.g., 30%–40% gold to target ~16%–18% volatility and ~20%–24% max drawdown).
2. **Turnover and Whipsaw Mitigation:** Because binary `0/1` switching around a 0.50 threshold generates 16.79× annual turnover, live portfolios should introduce a **hysteresis buffer** (e.g., enter microcaps above 0.55, exit below 0.45) or **continuous score-proportional allocation** to cut transaction drag while keeping exposure responsive.
3. **Executable Instruments and Staggered Trading:** The large-cap sleeve can be executed almost frictionlessly via liquid CSI 300 ETFs or index futures (`IF`). The microcap sleeve—lacking a liquid single-ticker ETF—should employ liquidity-screened baskets executed via multi-day VWAP/TWAP schedules to stay safely below the **22.0 bps** one-way breakeven against static microcaps.

### 4.2 Honest Assessment of Limitations

Five data and market-structure caveats temper direct extrapolation of backtest returns:
1. **Index Backfill History:** Wind launched `8841431.WI` live in **March 2021**; earlier values are backfilled. Although post-2021 live performance remained robust (outperforming 50/50 every year from 2021 through April 2026), pre-2021 results carry standard backfill caveats.
2. **Reconstruction Tracking Error:** Our locally simulated bottom-400 series achieves **99.49%** daily correlation with `8841431.WI` but **3.48% annualized tracking error** (largest single-day deviation on July 10, 2015: +9.89% simulated vs. +6.13% Wind), driven by missing historical suspension/resumption and standalone delisting-risk warning records; zero-return imputation for missing sessions can understate reopening gaps and delisting losses.
3. **Fixed-Snapshot Sector Classification:** Shenwan Level-1 industries are backfilled from a fixed snapshot, introducing mild look-ahead risk into the industry diffusion sub-indicator ($B^{\text{Ind}}_t$).
4. **Price Limits and Capacity Constraints:** A-share daily ±10%/±20% limit-down lockouts can prevent full $T+1$ exits during microcap panics, pushing realized slippage above 10 bps and capping institutional AUM capacity in bottom-400 stocks.
5. **Gold Rebalancing Friction and FX Exposure:** Daily gold rebalancing assumes zero cross-asset trading cost (mitigated in practice by threshold rebalancing in liquid onshore gold ETFs), and `AU9999.SGE` embeds RMB/USD exchange-rate effects alongside global bullion returns.

---

## 5. Conclusion

China's A-share microcap market offers potent structural return premia rooted in distress/illiquidity compensation, positive skewness, and reconstitution turnover, yet regulatory evolution and quantitative crowding have made passive buy-and-hold exposure increasingly vulnerable to catastrophic drawdowns. Our development, replication, and stress testing of a causal **Capture, Rotate, Diversify** trading architecture across 2013–2026 demonstrates that integrating market breadth with marginal active order flow delivers strict two-dimensional synergy (**42.54% CAGR**, **−32.27% MDD**, **1.62 Sharpe**, **1.31 IR**, and **13/13 winning calendar years** vs. the 50/50 benchmark). Layering an uncorrelated **40% gold overlay** (daily correlation 0.0126) further transforms the portfolio into an institutional balanced profile (**30.96% CAGR**, **16.21% volatility**, **−21.49% MDD**, **1.79 Sharpe**, **2.59 Sortino**). Provided live execution respects capacity constraints and keeps one-way slippage well below the 22 bps microcap breakeven, systematic style rotation paired with macro gold diversification represents a disciplined, empirically grounded framework for harvesting A-share microcap alpha.

---

## References

- Amihud, Y. (2002). Illiquidity and stock returns: Cross-section and time-series effects. *Journal of Financial Markets*, 5(1), 31–56.
- Amihud, Y., & Mendelson, H. (1986). Asset pricing and the bid-ask spread. *Journal of Financial Economics*, 17(2), 223–249.
- Chan, K. C., & Chen, N.-F. (1991). Structural and return characteristics of small and large firms. *The Journal of Finance*, 46(4), 1467–1484.
- De Moor, L., & Sercu, P. (2013). The smallest firm effect: An international study. *Journal of International Money and Finance*, 32, 129–155.
- Industrial Securities (Zheng, Z., Gong, M., & Luo, Y.). (2026, October 13). *How to Time China's Microcap Allocation Window? Historical Review, Return Decomposition, and Dual-Dimension Timing* [Research Report]. Industrial Securities Co., Ltd.
- Merton, R. C. (1987). A simple model of capital market equilibrium with incomplete information. *The Journal of Finance*, 42(3), 483–510.
