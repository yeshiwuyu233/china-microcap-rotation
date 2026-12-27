# Data Schema & Preparation Guide

[中文版本](data_schema.zh-CN.md) · [Back to README](../README.md)

Raw market data files (`~828 MB`, 60 Parquet files, `43,095,965` rows) are **not redistributed** in this repository due to third-party data licensing and repository size limits. To re-run the full pipeline locally via `python -m microcap run`, prepare a `data/` directory at the repository root matching the exact layout and column schema below.

---

## 1. Directory Layout

```text
data/
├── price/
│   └── price_2009.parquet ... price_2026.parquet
├── fundamentals/
│   └── fundamentals_2009.parquet ... fundamentals_2026.parquet
├── active_flow/
│   └── active_flow_2009.parquet ... active_flow_2026.parquet
├── index/
│   ├── 8841431.WI.parquet          # Wind Microcap Index (daily equal-weight TR)
│   ├── H00300.CSI.parquet          # CSI 300 Total Return Index
│   ├── 000300.SH_members.parquet   # Exact daily CSI 300 constituents
│   ├── 000300.SH_changes.parquet   # CSI 300 constituent change log
│   └── AU9999.SGE.parquet          # Shanghai Gold Exchange Au99.99 spot close
└── adj_factor/
    └── adj_factor.parquet          # Backward adjustment factors
```

- **Sample Span:** `2009-01-05` to `2026-04-30` (`4,207` trading days). Pre-2014 history is required for 5-year causal percentile warm-up and microcap basket reconstruction from `2010-01-04`.
- **Universe:** All Shanghai (`*.XSHG`) and Shenzhen (`*.XSHE`) A-share stocks, retaining leading zeros in `code` as `String`.
- **Join Keys:** Daily stock tables join on `["date", "code"]` where `date` is Parquet `date32`.

---

## 2. Table Schemas

### `price/price_YYYY.parquet` (`13,923,325` rows)
Unadjusted daily OHLCV market data (reference source: Sina Finance).

| Column | Type | Unit / Notes |
|---|---|---|
| `date` | `date32` | Trading date |
| `code` | `string` | e.g. `000001.XSHE`, `600519.XSHG` |
| `open`, `high`, `low`, `close` | `float64` | Unadjusted price in RMB |
| `volume` | `float64` | Shares traded |
| `amount` | `float64` | Turnover in RMB |

### `fundamentals/fundamentals_YYYY.parquet` (`13,923,325` rows)
Daily capitalization, status flags, and industry snapshot (reference source: Sina Finance + Wind Shenwan L1).

| Column | Type | Notes |
|---|---|---|
| `date` | `date32` | Trading date |
| `code` | `string` | Stock identifier |
| `name` | `string` | Stock name |
| `industry` | `string` | Shenwan Level-1 industry (fixed snapshot backfill in reference build) |
| `total_market_cap` | `float64` | Total market cap in RMB |
| `total_shares` | `float64` | Total shares outstanding |
| `is_st` | `bool` | Special Treatment status flag |
| `is_limit_up` | `bool` | Hit daily upper price limit (used to identify opened post-IPO stocks) |
| `listing_date` | `date32` | Listing date |
| `delisting_date` | `date32` | Delisting date (nullable for active stocks) |

### `active_flow/active_flow_YYYY.parquet` (`13,907,022` rows)
Stock-level buyer- vs. seller-initiated turnover (reference source: Juyuan / Gildata).

| Column | Type | Unit / Notes |
|---|---|---|
| `date`, `code` | `date32`, `string` | Join keys |
| `active_buy`, `active_sell` | `float32` | All-tier active buy / sell turnover (**thousand RMB**; code multiplies by `1,000` to match `amount` in RMB) |
| `*_big`, `*_xl`, `*_small` | `float32` | Optional order-size breakdown tiers (not required by core strategy) |

### `adj_factor/adj_factor.parquet` (`66,168` rows)
Backward adjustment factor event table (reference source: QDC).

| Column | Type | Notes |
|---|---|---|
| `code` | `string` | Stock identifier |
| `date` | `date32` | Factor effective date (includes initial `1900-01-01` row per stock) |
| `hfq_factor` | `float64` | Backward factor; `adjusted_close = close * hfq_factor` via causal `join_asof` |

### `index/*.parquet`
All three daily market series share the exact same `4,207` trading dates (`2009-01-05` to `2026-04-30`, reference source: Wind).

| File | Rows | Required Columns | Notes |
|---|---:|---|---|
| `8841431.WI.parquet` | `4,207` | `date`, `code`, `close` | Wind Microcap Index (launched live `2021-03-08`; pre-2021 backfilled) |
| `H00300.CSI.parquet` | `4,207` | `date`, `code`, `close` | CSI 300 Total Return Index |
| `000300.SH_members.parquet` | `1,262,094` | `date`, `code` | Daily CSI 300 constituent list |
| `000300.SH_changes.parquet` | `1,410` | `date`, `code`, `action`, `name`, `announce_date` | Used by `audit` command only |
| `AU9999.SGE.parquet` | `4,207` | `date`, `code`, `close` | Shanghai Gold Exchange Au99.99 spot close (RMB/gram) |

---

## 3. Optional MySQL Audit Configuration

The core backtest (`python -m microcap run`) reads Parquet directly and **does not require MySQL**. If you maintain a synchronized MySQL mirror and wish to run `python -m microcap audit`, copy `config/mysql.example.json` to `config/mysql.local.json` (git-ignored) and supply your local database credentials.
