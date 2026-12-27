# 数据目录与字段说明

[English Version](data_schema.md) · [返回中文首页](../README.zh-CN.md)

出于第三方行情授权与仓库体积限制，原始日频数据（约 `828 MB`，共 60 个 Parquet 文件、`43,095,965` 行）**未随本仓库分发**。如需在本地完整重跑 `python -m microcap run`，请按以下目录结构与字段规范在项目根目录准备 `data/` 文件夹。

---

## 1. 目录结构

```text
data/
├── price/
│   └── price_2009.parquet ... price_2026.parquet
├── fundamentals/
│   └── fundamentals_2009.parquet ... fundamentals_2026.parquet
├── active_flow/
│   └── active_flow_2009.parquet ... active_flow_2026.parquet
├── index/
│   ├── 8841431.WI.parquet          # 万得微盘股日频等权全收益指数
│   ├── H00300.CSI.parquet          # 沪深 300 全收益指数
│   ├── 000300.SH_members.parquet   # 沪深 300 逐日成分表
│   ├── 000300.SH_changes.parquet   # 沪深 300 成分调入调出明细
│   └── AU9999.SGE.parquet          # 上金所 Au99.99 黄金日收盘价
└── adj_factor/
    └── adj_factor.parquet          # 后复权因子表
```

- **时间跨度：** `2009-01-05` 至 `2026-04-30`（共 `4,207` 个交易日）。2014 年之前的历史数据用于 5 年滚动分位数预热以及自 `2010-01-04` 起的微盘指数重建。
- **股票范围：** 沪深 A 股全市场，股票代码 `code` 为字符串并保留前导零，后缀分别为 `.XSHG`（上交所）与 `.XSHE`（深交所）；指数与黄金沿用 Wind 代码。
- **关联主键：** 日频个股表统一按 `["date", "code"]` 关联，其中 `date` 为 Parquet `date32` 类型。

---

## 2. 分表字段规范

### `price/price_YYYY.parquet`（`13,923,325` 行）
个股不复权日频量价行情（参考来源：新浪财经）。

| 字段 | 类型 | 单位 / 说明 |
|---|---|---|
| `date` | `date32` | 交易日期 |
| `code` | `string` | 股票代码（如 `000001.XSHE`、`600519.XSHG`） |
| `open`, `high`, `low`, `close` | `float64` | 不复权开高低收价格（元） |
| `volume` | `float64` | 成交量（股） |
| `amount` | `float64` | 成交额（元） |

### `fundamentals/fundamentals_YYYY.parquet`（`13,923,325` 行）
基本面、总市值与股票状态（参考来源：新浪财经 + Wind 申万一级行业）。

| 字段 | 类型 | 说明 |
|---|---|---|
| `date` | `date32` | 交易日期 |
| `code` | `string` | 股票代码 |
| `name` | `string` | 股票简称 |
| `industry` | `string` | 申万一级行业（参考实现为按股票固定快照回填） |
| `total_market_cap` | `float64` | 总市值（元） |
| `total_shares` | `float64` | 总股本（股） |
| `is_st` | `bool` | 是否 ST 股票 |
| `is_limit_up` | `bool` | 是否涨停（用于判定新股是否已开板） |
| `listing_date` | `date32` | 上市日期 |
| `delisting_date` | `date32` | 退市日期（在市股票为空） |

### `active_flow/active_flow_YYYY.parquet`（`13,907,022` 行）
个股主动买卖成交额（参考来源：恒生聚源）。

| 字段 | 类型 | 单位 / 说明 |
|---|---|---|
| `date`, `code` | `date32`, `string` | 关联主键 |
| `active_buy`, `active_sell` | `float32` | 全档主动买入额、主动卖出额（**单位：千元**；代码内乘 `1,000` 换算为元后再与 `amount` 相除） |
| `*_big`, `*_xl`, `*_small` | `float32` | 可选大中小单分档字段（核心策略仅使用全档字段） |

### `adj_factor/adj_factor.parquet`（`66,168` 行）
后复权因子事件表（参考来源：QDC）。

| 字段 | 类型 | 说明 |
|---|---|---|
| `code` | `string` | 股票代码 |
| `date` | `date32` | 因子生效日（每只股票保留 `1900-01-01` 初始记录） |
| `hfq_factor` | `float64` | 后复权因子；按不晚于行情日的最近生效记录匹配，后复权价 = `close * hfq_factor` |

### `index/*.parquet`
三张日频资产序列交易日完全一致，共 `4,207` 天（`2009-01-05` 至 `2026-04-30`，参考来源：Wind）。

| 文件 | 行数 | 核心字段 | 说明 |
|---|---:|---|---|
| `8841431.WI.parquet` | `4,207` | `date`, `code`, `close` | 万得微盘股指数（2021-03-08 正式发布，更早为历史回溯） |
| `H00300.CSI.parquet` | `4,207` | `date`, `code`, `close` | 沪深 300 全收益指数 |
| `000300.SH_members.parquet` | `1,262,094` | `date`, `code` | 沪深 300 逐日成分表 |
| `000300.SH_changes.parquet` | `1,410` | `date`, `code`, `action`, `name`, `announce_date` | 仅 `audit` 核验使用 |
| `AU9999.SGE.parquet` | `4,207` | `date`, `code`, `close` | 上金所 Au99.99 日收盘价（人民币元/克） |

---

## 3. 可选 MySQL 核验配置

核心回测（`python -m microcap run`）直接扫描本地 Parquet，**不依赖 MySQL**。若您同时维护了本地 MySQL 镜像并需运行 `python -m microcap audit`，请复制 `config/mysql.example.json` 为 `config/mysql.local.json`（已被 `.gitignore` 忽略）并填写本地数据库连接参数。
