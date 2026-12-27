#!/usr/bin/env python3
"""Generate publication-grade charts from backtest output files.

Usage:
    python scripts/generate_charts.py --run-dir path/to/outputs/run-... --out-dir assets/charts
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd


PALETTE = {
    "navy": "#0F2942",
    "blue": "#2563EB",
    "teal": "#0D9488",
    "gold": "#D97706",
    "coral": "#DC2626",
    "slate": "#64748B",
    "light_slate": "#94A3B8",
    "bg": "#FFFFFF",
    "grid": "#E2E8F0",
    "shade": "#FEF2F2",
}


def setup_style() -> None:
    plt.rcParams.update({
        "figure.facecolor": PALETTE["bg"],
        "axes.facecolor": PALETTE["bg"],
        "axes.edgecolor": "#CBD5E1",
        "axes.linewidth": 0.8,
        "axes.grid": True,
        "grid.color": PALETTE["grid"],
        "grid.linewidth": 0.6,
        "grid.linestyle": "--",
        "grid.alpha": 0.8,
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "DejaVu Sans"],
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 10.5,
        "xtick.labelsize": 9.5,
        "ytick.labelsize": 9.5,
        "legend.fontsize": 9.2,
        "legend.frameon": True,
        "legend.facecolor": "#FFFFFF",
        "legend.edgecolor": "#E2E8F0",
        "legend.framealpha": 0.94,
    })


def calc_cagr(nav: np.ndarray, dates: pd.Series) -> float:
    years = (dates.iloc[-1] - dates.iloc[0]).days / 365.25
    return float(nav[-1] ** (1.0 / years) - 1.0)


def calc_drawdown(nav: pd.Series) -> pd.Series:
    return nav / nav.cummax() - 1.0


def chart_equity_curves(daily: pd.DataFrame, gold_daily: pd.DataFrame, out_dir: Path) -> None:
    g40 = gold_daily[np.isclose(gold_daily["gold_weight"], 0.4)].sort_values("date").reset_index(drop=True)
    dates = pd.to_datetime(daily["date"])

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(11.5, 7.6), sharex=True, gridspec_kw={"height_ratios": [2.2, 1.05], "hspace": 0.12}
    )

    series_spec = [
        ("Combined Rotation (42.5% CAGR · 79.0×)", daily["combined_nav"], PALETTE["blue"], 2.3, "-"),
        ("Pure Wind Microcap (36.9% CAGR · 47.9×)", daily["micro_nav"], PALETTE["coral"], 1.5, "-"),
        ("60% Rotation + 40% Gold (31.0% CAGR · 27.8×)", g40["strategy_nav"], PALETTE["gold"], 2.0, "-"),
        ("50/50 Daily Benchmark (22.8% CAGR · 12.5×)", daily["benchmark_nav"], PALETTE["navy"], 1.6, "--"),
        ("CSI 300 Total Return (8.5% CAGR · 2.7×)", daily["csi_nav"], PALETTE["slate"], 1.3, ":"),
    ]

    stress_windows = [
        ("2015-06-12", "2015-09-15", "2015\nDeleveraging", 1.15),
        ("2018-01-26", "2018-12-28", "2018\nBear Market", 108.0),
        ("2024-01-02", "2024-02-08", "2024 Quant/DMA\nCrash", 108.0),
    ]
    for start_s, end_s, label, ypos in stress_windows:
        s_dt, e_dt = pd.Timestamp(start_s), pd.Timestamp(end_s)
        ax1.axvspan(s_dt, e_dt, color="#FEE2E2", alpha=0.55, zorder=0)
        ax2.axvspan(s_dt, e_dt, color="#FEE2E2", alpha=0.55, zorder=0)
        mid = s_dt + (e_dt - s_dt) / 2
        va = "bottom" if ypos < 10 else "top"
        ax1.text(mid, ypos, label, ha="center", va=va, fontsize=8, color="#991B1B", fontweight="bold")

    for label, nav, color, lw, ls in series_spec:
        ax1.plot(dates, nav, label=label, color=color, linewidth=lw, linestyle=ls, zorder=3)

    ax1.set_yscale("log")
    ax1.set_ylim(0.75, 130)
    ax1.yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"{x:g}×"))
    ax1.set_ylabel("Cumulative Wealth (Log Scale, Base = 1×)")
    ax1.set_title(
        "China A-Share Microcap Dual-Dimension Style Rotation: Cumulative Wealth & Drawdowns (2013–2026)",
        pad=12,
        color=PALETTE["navy"],
    )
    ax1.legend(loc="upper left", ncol=1)

    dd_spec = [
        ("Combined Rotation (MDD −32.3%)", calc_drawdown(daily["combined_nav"]), PALETTE["blue"], 1.8, "-"),
        ("60% Rotation + 40% Gold (MDD −21.5%)", calc_drawdown(g40["strategy_nav"]), PALETTE["gold"], 1.8, "-"),
        ("Pure Wind Microcap (MDD −48.2%)", calc_drawdown(daily["micro_nav"]), PALETTE["coral"], 1.2, "-"),
        ("50/50 Benchmark (MDD −41.0%)", calc_drawdown(daily["benchmark_nav"]), PALETTE["navy"], 1.2, "--"),
    ]
    for label, dd, color, lw, ls in dd_spec:
        ax2.plot(dates, dd * 100.0, label=label, color=color, linewidth=lw, linestyle=ls, zorder=3)

    ax2.fill_between(dates, calc_drawdown(daily["micro_nav"]) * 100.0, 0, color=PALETTE["coral"], alpha=0.08)
    ax2.fill_between(dates, calc_drawdown(daily["combined_nav"]) * 100.0, 0, color=PALETTE["blue"], alpha=0.12)
    ax2.set_ylim(-54, 2)
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax2.set_ylabel("Drawdown (%)")
    ax2.xaxis.set_major_locator(mdates.YearLocator(1))
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax2.legend(loc="lower left", ncol=2, fontsize=8.4)

    fig.text(
        0.01,
        0.01,
        "Sample: Dec 31, 2013 - Apr 30, 2026 (2,997 trading days). Causal T -> T+1 -> T+2 execution; 10 bps one-way fee (20 bps/switch).",
        fontsize=8.2,
        color=PALETTE["slate"],
    )
    fig.subplots_adjust(left=0.075, right=0.975, top=0.93, bottom=0.085)
    fig.savefig(out_dir / "01_equity_curves.png", dpi=220)
    plt.close(fig)


def chart_annual_returns(annual: pd.DataFrame, out_dir: Path) -> None:
    df = annual[annual["year"] >= 2014].copy().reset_index(drop=True)
    years = [str(int(y)) if int(y) < 2026 else "2026\nYTD" for y in df["year"]]
    x = np.arange(len(years))
    width = 0.27

    fig, ax = plt.subplots(figsize=(12.2, 5.6))

    b1 = ax.bar(x - width, df["combined"] * 100, width, label="Combined Rotation", color=PALETTE["blue"], zorder=3)
    b2 = ax.bar(x, df["micro"] * 100, width, label="Pure Wind Microcap", color=PALETTE["coral"], alpha=0.82, zorder=3)
    b3 = ax.bar(x + width, df["benchmark"] * 100, width, label="50/50 Daily Benchmark", color=PALETTE["slate"], alpha=0.85, zorder=3)

    ax.axhline(0, color="#334155", linewidth=0.9, zorder=4)

    for bar, val in zip(b1, df["combined"] * 100):
        va = "bottom" if val >= 0 else "top"
        offset = 3.5 if val >= 0 else -4.0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            val + offset,
            f"{val:+.0f}%",
            ha="center",
            va=va,
            fontsize=7.8,
            fontweight="bold",
            color=PALETTE["navy"],
        )

    ax.set_xticks(x)
    ax.set_xticklabels(years)
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.set_ylim(-40, 330)
    ax.set_ylabel("Calendar-Year Net Return (%)")
    ax.set_title(
        "Calendar-Year Performance: Combined Rotation Outperformed 50/50 Benchmark in All 13 Years (2014–2026 YTD)",
        pad=12,
        color=PALETTE["navy"],
    )
    ax.legend(loc="upper right", ncol=3)

    ax.text(
        0.52,
        0.84,
        "13 / 13 Winning Years vs. 50/50 Benchmark\n"
        "• 2017: +15.2% vs. −21.3% Microcap (rotated to CSI 300)\n"
        "• 2018: −6.8% vs. −18.3% 50/50 (bear-market defense)\n"
        "• 2024: +34.1% vs. +10.0% Microcap (sidestepped DMA crash)\n"
        "• Ex-2015 (2016–Apr 2026): 11.13× vs. 3.92× for 50/50",
        transform=ax.transAxes,
        fontsize=8.6,
        va="top",
        bbox=dict(boxstyle="round,pad=0.55", facecolor="#F8FAFC", edgecolor="#CBD5E1"),
        color=PALETTE["navy"],
    )

    fig.subplots_adjust(left=0.07, right=0.98, top=0.90, bottom=0.11)
    fig.savefig(out_dir / "02_annual_returns.png", dpi=220)
    plt.close(fig)


def chart_gold_frontier(metrics: pd.DataFrame, gold_metrics: pd.DataFrame, out_dir: Path) -> None:
    rf = 0.02
    comb = metrics[metrics["portfolio"] == "combined"].iloc[0]
    bench = metrics[metrics["portfolio"] == "benchmark"].iloc[0]

    strat_rows = [{"gold_weight": 0.0, "cagr": comb["annual_return"], "vol": comb["annual_volatility"], "mdd": comb["max_drawdown"]}]
    bench_rows = [{"gold_weight": 0.0, "cagr": bench["annual_return"], "vol": bench["annual_volatility"], "mdd": bench["max_drawdown"]}]

    for _, row in gold_metrics[gold_metrics["portfolio"] == "strategy"].sort_values("gold_weight").iterrows():
        strat_rows.append({"gold_weight": row["gold_weight"], "cagr": row["annual_return"], "vol": row["annual_volatility"], "mdd": row["max_drawdown"]})
    for _, row in gold_metrics[gold_metrics["portfolio"] == "benchmark"].sort_values("gold_weight").iterrows():
        bench_rows.append({"gold_weight": row["gold_weight"], "cagr": row["annual_return"], "vol": row["annual_volatility"], "mdd": row["max_drawdown"]})

    sdf = pd.DataFrame(strat_rows)
    bdf = pd.DataFrame(bench_rows)
    sdf["sharpe"] = (sdf["cagr"] - rf) / sdf["vol"]
    bdf["sharpe"] = (bdf["cagr"] - rf) / bdf["vol"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.2), gridspec_kw={"wspace": 0.25})

    # Left: Risk-Return Frontier
    ax1.plot(sdf["vol"] * 100, sdf["cagr"] * 100, "-o", color=PALETTE["blue"], linewidth=2.2, markersize=6.5, label="Rotation + Gold Overlay")
    ax1.plot(bdf["vol"] * 100, bdf["cagr"] * 100, "--s", color=PALETTE["slate"], linewidth=1.7, markersize=5.5, label="50/50 Bench + Gold")

    for _, r in sdf.iterrows():
        w = int(round(r["gold_weight"] * 100))
        is_40 = w == 40
        dx, dy = (-0.55, 1.15) if w in (0, 10, 20) else (0.35, -1.65)
        if is_40:
            ax1.scatter([r["vol"] * 100], [r["cagr"] * 100], s=130, color=PALETTE["gold"], edgecolor=PALETTE["navy"], linewidth=1.4, zorder=5)
            ax1.annotate(
                "40% Gold (Illustrative)\n31.0% CAGR · 16.2% Vol\nSharpe 1.79 · MDD −21.5%",
                xy=(r["vol"] * 100, r["cagr"] * 100),
                xytext=(r["vol"] * 100 + 1.5, r["cagr"] * 100 - 4.8),
                fontsize=8.3,
                fontweight="bold",
                color=PALETTE["navy"],
                bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFFBEB", edgecolor=PALETTE["gold"]),
                arrowprops=dict(arrowstyle="->", color=PALETTE["gold"], lw=1.3),
            )
        else:
            ax1.text(r["vol"] * 100 + dx, r["cagr"] * 100 + dy, f"{w}%", fontsize=8.2, color=PALETTE["navy"])

    ax1.set_xlabel("Annualized Volatility (%)")
    ax1.set_ylabel("Annualized Return — CAGR (%)")
    ax1.set_title("Risk–Return Frontier Across Gold Weights (0%–50%)", color=PALETTE["navy"])
    ax1.xaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax1.set_xlim(13, 27)
    ax1.set_ylim(16, 46)
    ax1.legend(loc="lower right")

    # Right: MDD Compression & Sharpe Ratio
    x = np.arange(len(sdf))
    labels = [f"{int(round(w * 100))}%" for w in sdf["gold_weight"]]
    bars = ax2.bar(x, sdf["mdd"].abs() * 100, width=0.52, color="#BFDBFE", edgecolor=PALETTE["blue"], linewidth=1.0, label="Max Drawdown Magnitude (%)")
    bars[5].set_facecolor("#FDE68A")
    bars[5].set_edgecolor(PALETTE["gold"])

    for bar, val in zip(bars, sdf["mdd"].abs() * 100):
        ax2.text(bar.get_x() + bar.get_width() / 2, val - 2.4, f"−{val:.1f}%", ha="center", va="top", fontsize=8.0, fontweight="bold", color=PALETTE["navy"])

    ax2.set_xticks(x)
    ax2.set_xticklabels(labels)
    ax2.set_xlabel("Fixed Domestic Gold Allocation (AU9999.SGE)")
    ax2.set_ylabel("Max Drawdown Magnitude (%)", color=PALETTE["blue"])
    ax2.set_ylim(0, 44)
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))

    ax2_r = ax2.twinx()
    ax2_r.grid(False)
    ax2_r.plot(x, sdf["sharpe"], "-o", color=PALETTE["gold"], linewidth=2.3, markersize=6.5, label="Sharpe Ratio (Rf=2%)")
    ax2_r.plot(x, bdf["sharpe"], "--s", color=PALETTE["slate"], linewidth=1.4, markersize=4.8, label="Matched Bench Sharpe")
    for xi, sh in zip(x, sdf["sharpe"]):
        ax2_r.text(xi, sh + 0.045, f"{sh:.2f}", ha="center", va="bottom", fontsize=8.3, fontweight="bold", color="#B45309")
    ax2_r.set_ylabel("Sharpe Ratio (Rf = 2%)", color="#B45309")
    ax2_r.set_ylim(0.45, 2.02)

    ax2.set_title("Drawdown Compression & Sharpe Peak (Corr = 0.013)", color=PALETTE["navy"])
    lines1, labels1 = ax2.get_legend_handles_labels()
    lines2, labels2 = ax2_r.get_legend_handles_labels()
    ax2.legend(lines1 + lines2, labels1 + labels2, loc="lower left", fontsize=8.0)

    fig.subplots_adjust(left=0.065, right=0.935, top=0.89, bottom=0.13)
    fig.savefig(out_dir / "03_gold_frontier.png", dpi=220)
    plt.close(fig)


def chart_fee_sensitivity(daily: pd.DataFrame, metrics: pd.DataFrame, out_dir: Path) -> None:
    dates = pd.to_datetime(daily["date"])
    w = daily["combined_return_weight"].to_numpy(dtype=float)
    to = daily["combined_turnover"].to_numpy(dtype=float)
    r_m = daily["micro_return"].to_numpy(dtype=float)
    r_c = daily["csi_return"].to_numpy(dtype=float)

    micro_cagr = float(metrics[metrics["portfolio"] == "micro"]["annual_return"].iloc[0]) * 100
    bench_cagr = float(metrics[metrics["portfolio"] == "benchmark"]["annual_return"].iloc[0]) * 100

    fees_bps = np.linspace(0, 75, 151)
    cagrs = []
    mdds = []
    for bps in fees_bps:
        fee = bps / 10000.0
        gross = 1.0 + w * r_m + (1.0 - w) * r_c
        ret = gross * (1.0 - fee * to) - 1.0
        ret[0] = 0.0
        nav = np.cumprod(1.0 + ret)
        cagrs.append(calc_cagr(nav, dates) * 100)
        peak = np.maximum.accumulate(nav)
        mdds.append(float(np.min(nav / peak - 1.0)) * 100)

    cagrs = np.array(cagrs)
    be_micro = float(np.interp(-micro_cagr, -cagrs, fees_bps))
    be_bench = float(np.interp(-bench_cagr, -cagrs, fees_bps))

    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    ax.axvspan(0, be_micro, color="#ECFDF5", alpha=0.75, zorder=0, label=f"Beats Pure Microcap (< {be_micro:.1f} bps one-way)")
    ax.axvspan(be_micro, be_bench, color="#EFF6FF", alpha=0.75, zorder=0, label=f"Beats 50/50 Bench ({be_micro:.1f}–{be_bench:.1f} bps)")

    ax.plot(fees_bps, cagrs, color=PALETTE["blue"], linewidth=2.6, label="Combined Rotation Net CAGR", zorder=4)
    ax.axhline(micro_cagr, color=PALETTE["coral"], linestyle="--", linewidth=1.6, label=f"Pure Wind Microcap ({micro_cagr:.2f}%)")
    ax.axhline(bench_cagr, color=PALETTE["navy"], linestyle=":", linewidth=1.6, label=f"50/50 Daily Benchmark ({bench_cagr:.2f}%)")

    key_bps = [0, 10, 20, 30, 50, 75]
    for kb in key_bps:
        val = float(np.interp(kb, fees_bps, cagrs))
        color = PALETTE["gold"] if kb == 10 else PALETTE["blue"]
        size = 85 if kb == 10 else 42
        ax.scatter([kb], [val], color=color, edgecolor=PALETTE["navy"], s=size, zorder=5)
        if kb == 10:
            continue
        elif kb == 20:
            ax.text(kb - 4.2, val - 2.3, f"{val:.1f}%", fontsize=8.4, color=PALETTE["navy"])
        elif kb == 75:
            ax.text(kb - 4.6, val + 1.4, f"{val:.1f}%", fontsize=8.4, color=PALETTE["navy"])
        else:
            ax.text(kb + 1.0, val + 1.2, f"{val:.1f}%", fontsize=8.4, color=PALETTE["navy"])

    ax.axvline(be_micro, color=PALETTE["coral"], linestyle="-.", linewidth=1.2, alpha=0.8)
    ax.axvline(be_bench, color=PALETTE["navy"], linestyle="-.", linewidth=1.2, alpha=0.8)

    ax.annotate(
        f"Breakeven vs. Microcap:\n{be_micro:.1f} bps one-way\n({be_micro*2:.1f} bps/switch)",
        xy=(be_micro, micro_cagr),
        xytext=(be_micro + 4.5, micro_cagr + 5.0),
        fontsize=8.4,
        fontweight="bold",
        color="#991B1B",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFFFF", edgecolor=PALETTE["coral"]),
        arrowprops=dict(arrowstyle="->", color=PALETTE["coral"], lw=1.2),
    )
    ax.annotate(
        f"Breakeven vs. 50/50:\n{be_bench:.1f} bps one-way\n({be_bench*2:.1f} bps/switch)",
        xy=(be_bench, bench_cagr),
        xytext=(be_bench - 18.0, bench_cagr - 8.5),
        fontsize=8.4,
        fontweight="bold",
        color=PALETTE["navy"],
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFFFF", edgecolor=PALETTE["navy"]),
        arrowprops=dict(arrowstyle="->", color=PALETTE["navy"], lw=1.2),
    )
    ax.annotate(
        "Base Case: 10 bps\n(42.54% Net CAGR)",
        xy=(10, float(np.interp(10, fees_bps, cagrs))),
        xytext=(13, 46.5),
        fontsize=8.5,
        fontweight="bold",
        color="#B45309",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#FFFBEB", edgecolor=PALETTE["gold"]),
        arrowprops=dict(arrowstyle="->", color=PALETTE["gold"], lw=1.2),
    )

    ax.set_xlim(0, 78)
    ax.set_ylim(10, 52)
    ax.set_xlabel("One-Way Transaction Cost per Leg (bps) — Full Switch = 2× One-Way")
    ax.set_ylabel("Net Annualized Return — CAGR (%)")
    ax.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax.set_title(
        "Execution Cost Stress Test: Combined Rotation (207 Switches · 16.79× One-Way Annual Turnover)",
        pad=12,
        color=PALETTE["navy"],
    )
    ax.legend(loc="lower left", fontsize=8.4)
    fig.subplots_adjust(left=0.075, right=0.975, top=0.90, bottom=0.13)
    fig.savefig(out_dir / "04_fee_sensitivity.png", dpi=220)
    plt.close(fig)


def chart_regime_and_attribution(phase_risk: pd.DataFrame, rebal: pd.DataFrame, out_dir: Path) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 4.9), gridspec_kw={"wspace": 0.28})

    # Left: Regime Shift
    phases = phase_risk["phase"].tolist()
    x = np.arange(len(phases))
    w = 0.26
    rel_mdd = phase_risk["relative_drawdown"].abs() * 100
    down_vol = phase_risk["down_day_volatility"] * 100
    worst1 = phase_risk["worst_one_percent"].abs() * 100

    b1 = ax1.bar(x - w, rel_mdd, w, label="Relative Max DD (mag.)", color=PALETTE["coral"], zorder=3)
    b2 = ax1.bar(x, down_vol, w, label="Down-Day Relative Vol", color=PALETTE["navy"], zorder=3)
    b3 = ax1.bar(x + w, worst1, w, label="Worst 1% Daily Rel. Loss", color=PALETTE["gold"], zorder=3)

    for bars in (b1, b2, b3):
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.55, f"{h:.1f}%", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=PALETTE["navy"])

    ax1.set_xticks(x)
    ax1.set_xticklabels(["2013–2016\n(Shell Value Era)", "2017–2023\n(IPO Reform)", "2024–Apr 2026\n(Quant Crowding)"])
    ax1.set_ylabel("Magnitude (%)")
    ax1.set_ylim(0, 32)
    ax1.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax1.set_title("Why Rotate? Microcap Tail Risk Deepened Across Regimes", color=PALETTE["navy"])
    ax1.legend(loc="upper left", fontsize=8.4)

    # Right: Rebalancing Attribution
    step_labels = ["Quarterly to\nMonthly", "Monthly to\nWeekly", "Weekly to\nDaily"]
    xr = np.arange(len(rebal))
    sel = rebal["selection"] * 100
    eqw = rebal["equal_weight"] * 100
    tot = rebal["total"] * 100

    ax2.bar(xr - 0.17, sel, 0.30, label="Constituent Replacement", color=PALETTE["teal"], zorder=3)
    ax2.bar(xr + 0.17, eqw, 0.30, label="Equal-Weight Reset", color=PALETTE["coral"], alpha=0.85, zorder=3)
    ax2.plot(xr, tot, "o-", color=PALETTE["navy"], linewidth=2.0, markersize=7, label="Net Total Contribution", zorder=5)
    ax2.axhline(0, color="#334155", linewidth=0.9, zorder=4)

    for i, (s, e, t) in enumerate(zip(sel, eqw, tot)):
        ax2.text(i - 0.17, s + 0.45, f"{s:+.2f}%", ha="center", va="bottom", fontsize=8.0, color="#0F766E", fontweight="bold")
        ax2.text(i + 0.17, e - 0.45, f"{e:+.2f}%", ha="center", va="top", fontsize=8.0, color="#B91C1C", fontweight="bold")
        dx = 0.24 if i < 2 else -0.22
        dy = -0.25 if i < 2 else -1.55
        ax2.text(
            i + dx,
            t + dy,
            f"Net {t:+.2f}%",
            ha="center",
            va="center",
            fontsize=8.0,
            fontweight="bold",
            color=PALETTE["navy"],
            bbox=dict(boxstyle="round,pad=0.2", facecolor="#FFFFFF", edgecolor="#CBD5E1", alpha=0.92),
            zorder=6,
        )

    ax2.set_xticks(xr)
    ax2.set_xticklabels(step_labels)
    ax2.set_ylabel("Annualized Log-Return Contribution (%)")
    ax2.set_ylim(-6.5, 14.5)
    ax2.yaxis.set_major_formatter(mtick.PercentFormatter(decimals=0))
    ax2.set_title("Rebalancing Frequency Return Attribution", color=PALETTE["navy"])
    ax2.legend(loc="upper right", fontsize=8.3)

    fig.subplots_adjust(left=0.065, right=0.98, top=0.88, bottom=0.15)
    fig.savefig(out_dir / "05_regime_and_attribution.png", dpi=220)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate charts from backtest outputs.")
    parser.add_argument("--run-dir", type=Path, required=True, help="Directory containing daily_backtest.csv, gold_daily.csv, etc.")
    parser.add_argument("--out-dir", type=Path, default=Path("assets/charts"), help="Output directory for PNG charts.")
    args = parser.parse_args()

    setup_style()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    daily = pd.read_csv(args.run_dir / "daily_backtest.csv")
    annual = pd.read_csv(args.run_dir / "annual_returns.csv")
    metrics = pd.read_csv(args.run_dir / "metrics.csv")
    gold_daily = pd.read_csv(args.run_dir / "gold_daily.csv")
    gold_metrics = pd.read_csv(args.run_dir / "gold_metrics.csv")
    phase_risk = pd.read_csv(args.run_dir / "phase_risk.csv")
    rebal = pd.read_csv(args.run_dir / "rebalance_attribution.csv")

    chart_equity_curves(daily, gold_daily, args.out_dir)
    chart_annual_returns(annual, args.out_dir)
    chart_gold_frontier(metrics, gold_metrics, args.out_dir)
    chart_fee_sensitivity(daily, metrics, args.out_dir)
    chart_regime_and_attribution(phase_risk, rebal, args.out_dir)
    print(f"Generated 5 charts in {args.out_dir}")


if __name__ == "__main__":
    main()
