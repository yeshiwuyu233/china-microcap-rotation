<div align="center">

# Timing China's Microcaps: Dual-Dimension Style Rotation & Gold Diversification

**A Quantitative Research & Backtesting Framework for China A-Share Microcap Timing (2013–2026)**

**English** · [简体中文](README.zh-CN.md)

[![Sample](https://img.shields.io/badge/Sample-2013--2026-1B365D?style=flat-square)](results/monthly/metrics.csv)
[![Engine](https://img.shields.io/badge/Engine-Polars-2A7B88?style=flat-square)](requirements.txt)
[![Deliverables](https://img.shields.io/badge/Reports-EN_%2B_ZH_PDF_%2B_Deck-C8962E?style=flat-square)](reports)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-64748B?style=flat-square)](LICENSE)

[Overview](#overview) · [Empirical Highlights](#key-empirical-highlights-dec-2013--apr-2026) · [Visual Walkthrough](#visual-walkthrough) · [Architecture](#strategy-architecture) · [Quick Start](#quick-start)

[Research Report (EN PDF)](reports/China_Microcap_Rotation_Report_EN.pdf) · [研究报告 (中文 PDF)](reports/China_Microcap_Rotation_Report_ZH.pdf) · [Presentation Deck (PDF)](reports/China_Microcap_Rotation_Deck.pdf) · [Methodology](docs/methodology.md)

</div>

---

**Author:** Chenhao Xi (NYU Stern MS in Quantitative Finance)  
**Backtest Window:** `2013-12-31` to `2026-04-30` (`2,997` trading days · strict `T → T+1 → T+2` causal execution · `10 bps` one-way transaction cost)

## Overview

China's A-share microcap universe—the smallest 400 non-ST stocks by total market capitalization—has historically delivered an extraordinary size premium (**36.87% CAGR**, `47.9×` wealth growth from December 2013 to April 2026). Yet registration-based IPO reforms, stricter delisting enforcement, and crowded leveraged quantitative positioning have sharply deepened left-tail crash risk, highlighted by a **−46.73%** peak-to-trough collapse during the early-2024 quant/DMA liquidity unwind.

This repository implements, validates, and stress-tests an auditable, strictly causal (**T → T+1 → T+2**) three-pillar strategy—**Capture, Rotate, Diversify**:

1. **Capture:** Reconstruct the bottom-400 microcap universe from 43M+ daily A-share records (2009–2026) and decompose its structural premium (size cliff, right-tail lottery skewness, and rebalancing attribution).
2. **Rotate:** Dynamically switch between the **Wind Microcap Index (`8841431.WI`)** and **CSI 300 Total Return (`H00300.CSI`)** using two independent observable signal dimensions: **Market Breadth (50%)** and **Marginal Active Order Flow (50%)**, normalized via strictly causal trailing 5-year percentiles.
3. **Diversify:** Overlay domestic spot gold (**`AU9999.SGE`**, daily correlation **0.0126** with equity rotation) to hedge systemic cross-market deleveraging and compress portfolio volatility and drawdown.

---

## Key Empirical Highlights (Dec 2013 – Apr 2026)

*Backtest spans 2,997 trading days with strict T → T+1 → T+2 execution lag and 10 bps one-way transaction costs (20 bps per full switch). Sharpe and Sortino ratios use Rf = 2.0%.*

| Portfolio / Strategy | CAGR | Ann. Vol | Max Drawdown | Calmar | Sharpe (Rf=2%) | Sortino (Rf=2%) | Wealth Mult. |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Combined Rotation (Dual-Dimension)** | **42.54%** | **25.01%** | **−32.27%** | **1.32** | **1.62** | **2.30** | **79.0×** |
| **60% Rotation + 40% Gold (Illustrative)** | **30.96%** | **16.21%** | **−21.49%** | **1.44** | **1.79** | **2.59** | **27.8×** |
| Active Order Flow Only | 34.95% | 26.07% | −48.17% | 0.73 | 1.26 | 1.77 | 40.2× |
| Market Breadth Only | 30.40% | 24.21% | −34.79% | 0.87 | 1.17 | 1.64 | 26.4× |
| 50/50 Daily Rebalanced Benchmark | 22.75% | 23.65% | −41.04% | 0.55 | 0.88 | 1.20 | 12.5× |
| Pure Wind Microcap (`8841431.WI`) | 36.87% | 31.06% | −48.17% | 0.77 | 1.12 | 1.51 | 47.9× |
| CSI 300 Total Return (`H00300.CSI`) | 8.47% | 21.35% | −46.06% | 0.18 | 0.30 | 0.42 | 2.7× |

- **Strict Two-Dimensional Synergy:** Breadth alone curbs drawdowns (−34.79%) at moderate return (30.40%); Order Flow alone captures upside (34.95%) but suffers the full −48.17% crash. Combining both achieves higher CAGR (**42.54%**) *and* lower max drawdown (**−32.27%**), holding microcaps on only **52.30%** of trading days.
- **13 / 13 Winning Calendar Years:** Combined Rotation outperformed the 50/50 benchmark in every single calendar year from **2014 through 2026 YTD** (Information Ratio **1.31**). Excluding 2015 entirely, Jan 2016 – Apr 2026 still compounded **11.13×** vs. **3.92×** for 50/50.
- **2024 Quant/DMA Crash Defense:** Held Jan–Feb 2024 peak-to-trough drawdown to **−9.93%** vs. **−46.73%** for Wind Microcap and **−26.96%** for 50/50, finishing 2024 at **+34.06%**.
- **Weekly Basket Robustness:** Refreshing the active-flow microcap basket weekly (`--flow-frequency weekly`) reduces switches (`207 → 193`), raises CAGR to **43.74%**, and trims max drawdown to **−30.18%**.

---

## Visual Walkthrough

### 1. Cumulative Wealth & Drawdowns (2013–2026)

![Cumulative Wealth and Drawdowns](assets/charts/01_equity_curves.png)

### 2. Calendar-Year Consistency Across Regimes (13/13 Outperformance)

![Calendar Year Performance](assets/charts/02_annual_returns.png)

### 3. Multi-Asset Gold Overlay: Risk–Return Frontier & Sharpe Peak

Domestic spot gold (`AU9999.SGE`) exhibits a **0.0126** daily return correlation with Combined Rotation. At an illustrative **40% gold weight**, annualized volatility falls 35% (`25.01% → 16.21%`), max drawdown compresses by one-third (`−32.27% → −21.49%`), and Sharpe peaks at **1.79** (`Sortino 2.59`).

![Gold Overlay Frontier](assets/charts/03_gold_frontier.png)

### 4. Execution Cost Stress Test & Breakeven Analysis

Across **207** full style switches (`16.79×` annualized one-way turnover), one-way breakeven transaction costs are **54.2 bps** (`108.4 bps/switch`) vs. the 50/50 benchmark and **22.0 bps** (`44.1 bps/switch`) vs. static Wind Microcap.

![Transaction Cost Sensitivity](assets/charts/04_fee_sensitivity.png)

### 5. Microcap Tail-Risk Regime Shift & Return Anatomy

Why rotate instead of holding microcaps permanently? Relative max drawdown against an equal-weight all-A proxy deepened from **−8.90%** (2013–2016) to **−26.45%** (2024–2026). Meanwhile, bottom-up rebalancing attribution shows **+8.84% p.a.** (Quarterly → Monthly) and **+7.76% p.a.** (Monthly → Weekly) from constituent replacement, whereas Weekly → Daily turns negative (**−0.54% p.a.**) as equal-weight reset drag outweighs replacement gain.

![Regime Risk and Attribution](assets/charts/05_regime_and_attribution.png)

---

## Strategy Architecture

```text
Daily A-Share Panel (2009–2026)
 ├── Dimension 1: Market Breadth (50%)
 │    ├── MA20 Trend Breadth       (% non-ST stocks listed >180d above 20D MA)
 │    ├── Weight Diffusion         (20D Equal-Weight All-A minus CSI 300 TR)
 │    └── Industry Diffusion       (% Shenwan L1 industries with positive 20D return)
 │
 └── Dimension 2: Marginal Active Order Flow (50%)
      ├── Microcap Net Buy Ratio   (5D net active buy / 5D turnover, EMA10 smoothed)
      └── Relative Flow Momentum   ((Micro - CSI300 strength) vs. lagged 20D mean, EMA10)
             │
             ▼  Causal Trailing 5-Year Percentile Rank ([t-5Y, t), min 252 obs)
      Composite Score S_t = 0.50 * Breadth_t + 0.50 * Flow_t
             │
             ├── S_t > 0.50  ──► Target 100% Wind Microcap (8841431.WI)
             └── S_t < 0.50  ──► Target 100% CSI 300 Total Return (H00300.CSI)
             │
             ▼  Strict T (Signal) -> T+1 Close (Trade, 10 bps/leg) -> T+2 (Return)
      Optional Core-Satellite Gold Overlay (10%–50% AU9999.SGE, daily rebalanced)
```

---

## Repository Structure

```text
china-microcap-rotation/
├── README.md                              # English overview (this file)
├── README.zh-CN.md                        # Simplified Chinese documentation
├── LICENSE                                # MIT License
├── config/
│   ├── research.json                      # Backtest dates, rolling window, fee, gold weights
│   └── mysql.example.json                 # Sanitized MySQL template (optional audit only)
├── microcap/                              # Polars-based quantitative research engine
│   ├── __main__.py                        # CLI entry point (audit / baseline / run)
│   ├── data.py                            # Parquet scanning, index alignment & optional audit
│   ├── signals.py                         # Stock panel, breadth, active flow & causal scoring
│   ├── backtest.py                        # Causal T->T+1->T+2 rotation & fee accounting
│   ├── gold.py                            # Multi-asset AU9999.SGE overlay engine
│   └── attribution.py                     # Reconstructed index, tracking, phase risk & attribution
├── tests/                                 # Unit tests for lag, fees, holiday carryover & gold
├── scripts/
│   └── generate_charts.py                 # Reproducible chart generator from backtest CSVs
├── results/
│   ├── monthly/                           # Auditable summary CSVs (monthly baseline)
│   └── weekly/                            # Auditable summary CSVs (weekly sensitivity)
├── assets/charts/                         # High-DPI charts embedded in README & reports
├── docs/
│   ├── report.md / report.zh-CN.md        # Full bilingual research paper (Markdown)
│   ├── methodology.md / methodology.zh-CN.md  # Exact formulas & implementation rules
│   ├── validation.md / validation.zh-CN.md    # Verification log & sensitivity checks
│   └── data_schema.md / data_schema.zh-CN.md  # Data dictionary for local data prep
└── reports/
    ├── China_Microcap_Rotation_Report_EN.pdf  # Typeset English research report
    ├── China_Microcap_Rotation_Report_ZH.pdf  # Typeset Chinese research report
    ├── China_Microcap_Rotation_Deck.pdf       # 21-slide visual presentation deck (PDF)
    └── China_Microcap_Rotation_Deck.pptx      # 21-slide editable presentation deck (PPTX)
```

---

## Quick Start

### 1. Environment & Unit Tests (No Raw Market Data Required)

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\activate
pip install -r requirements.txt

# Verify causal execution lag, fee deduction, percentile scoring, and gold overlay
python -m unittest discover -s tests -v
```

### 2. Full Backtest Reproduction

Due to third-party market data licensing and size (~828 MB across 60 Parquet files), raw market data is not included in the repository. Place your Parquet files under `data/` following [`docs/data_schema.md`](docs/data_schema.md), then run:

```bash
# Baseline indices & 50/50 daily rebalanced benchmark
python -m microcap baseline

# Full dual-dimension strategy, gold overlays, reconstruction & attribution (monthly baseline)
python -m microcap run

# Weekly active-flow basket sensitivity test
python -m microcap run --flow-frequency weekly

# Optional: audit local Parquet against a synchronized MySQL mirror (requires config/mysql.local.json)
python -m microcap audit

# Regenerate all 5 publication charts from a run output directory
python scripts/generate_charts.py --run-dir outputs/run-<timestamp> --out-dir assets/charts
```

---

## Honest Limitations, Research Disclaimer & License

- **Index Backfill History:** Wind launched `8841431.WI` live in March 2021; earlier levels are backfilled (post-2021 live years still outperformed 50/50 in every year through April 2026).
- **Reconstruction Tracking Error:** Our locally simulated bottom-400 index achieves **99.49%** daily correlation with `8841431.WI` and **3.48%** annualized tracking error (largest deviation on `2015-07-10`) due to missing standalone historical suspension/resumption and delisting-risk warning tables.
- **Fixed-Snapshot Industry Mapping:** Shenwan Level-1 industries are backfilled from a fixed snapshot, introducing mild look-ahead risk into the industry diffusion sub-indicator.
- **Execution Friction & Capacity:** A-share daily `±10% / ±20%` price limits can constrain T+1 exits during extreme microcap sell-offs; live institutional mandates should add hysteresis buffers (e.g., `0.55 / 0.45`) or continuous score weighting and execute microcap baskets via multi-day VWAP/TWAP to stay below the **22.0 bps** one-way microcap breakeven.
- **Not Investment Advice:** This repository is strictly for quantitative research and educational purposes. Historical backtest performance does not guarantee future results.
- **License:** Source code is released under the [MIT License](LICENSE).

---

## References

- Industrial Securities (Zheng, Z., Gong, M., & Luo, Y.). (2026). *How to Time China's Microcap Allocation Window? Historical Review, Return Decomposition, and Dual-Dimension Timing*.
- Amihud, Y. (2002). Illiquidity and stock returns: Cross-section and time-series effects. *Journal of Financial Markets*, 5(1), 31–56.
- Chan, K. C., & Chen, N.-F. (1991). Structural and return characteristics of small and large firms. *The Journal of Finance*, 46(4), 1467–1484.
- De Moor, L., & Sercu, P. (2013). The smallest firm effect: An international study. *Journal of International Money and Finance*, 32, 129–155.
- Merton, R. C. (1987). A simple model of capital market equilibrium with incomplete information. *The Journal of Finance*, 42(3), 483–510.
