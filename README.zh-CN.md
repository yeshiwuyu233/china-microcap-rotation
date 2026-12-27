<div align="center">

# 中国 A 股微盘股双维度择时轮动与黄金配置研究

**基于市场宽度、边际主动资金流与黄金分散化的量化研究与回测框架（2013–2026）**

[English](README.md) · **简体中文**

[![Sample](https://img.shields.io/badge/回测区间-2013--2026-1B365D?style=flat-square)](results/monthly/metrics.csv)
[![Engine](https://img.shields.io/badge/引擎-Polars-2A7B88?style=flat-square)](requirements.txt)
[![Deliverables](https://img.shields.io/badge/成果-中英研报_%2B_PPT-C8962E?style=flat-square)](reports)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-64748B?style=flat-square)](LICENSE)

[项目简介](#项目简介) · [实证表现](#核心实证表现2013-12-31-至-2026-04-30) · [结果可视化](#核心结果可视化) · [策略框架](#策略框架总览) · [快速开始](#快速开始)

[研究报告 (中文 PDF)](reports/China_Microcap_Rotation_Report_ZH.pdf) · [Research Report (EN PDF)](reports/China_Microcap_Rotation_Report_EN.pdf) · [演示文稿 (PDF)](reports/China_Microcap_Rotation_Deck.pdf) · [实现口径](docs/methodology.zh-CN.md)

</div>

---

**作者：** 奚晨皓（NYU Stern 量化金融理学硕士在读）  
**回测区间：** `2013-12-31` 至 `2026-04-30`（`2,997` 个交易日 · 严格 `T → T+1 → T+2` 因果执行 · 单边 `10 bps` 交易费用）

## 项目简介

中国 A 股微盘股（剔除 ST 后总市值最小的 400 只股票）长期展现出极为显著的规模溢价：2013 年 12 月末至 2026 年 4 月末，万得微盘股指数（`8841431.WI`）实现 **36.87% 年化收益**（累计净值 **47.9 倍**）。然而，随着注册制改革推进、退市新规落地以及高杠杆量化/DMA 资金拥挤度上升，微盘股的左尾崩盘风险显著加剧——2024 年初量化流动性冲击中，万得微盘股单次最大回撤即达 **−46.73%**，长期静态满仓微盘已越来越难以满足风险约束型组合的要求。

本仓库构建、实证复现并压力测试了一套严格因果（**T → T+1 → T+2**）的三支柱量化配置框架——**捕捉（Capture）、轮动（Rotate）、分散（Diversify）**：

1. **捕捉（Capture）：** 基于 2009–2026 年 4,300 万+ 条日频 A 股数据独立重建最小 400 只微盘组合，从市值断层、右尾“彩票效应”偏度及调仓频率收益分解三个角度剖析微盘溢价来源。
2. **轮动（Rotate）：** 综合**市场宽度（50%）**与**边际主动资金流（50%）**两大独立维度，采用严格无前视偏差的滚动 5 年历史分位数合成信号，在**万得微盘股指数（`8841431.WI`）**与**沪深 300 全收益指数（`H00300.CSI`）**之间动态切换。
3. **分散（Diversify）：** 叠加境内现货黄金（**`AU9999.SGE`**，与权益轮动日收益相关性仅 **0.0126**），有效对冲跨市场系统性去杠杆冲击，大幅压缩波动率与最大回撤。

---

## 核心实证表现（2013-12-31 至 2026-04-30）

*样本覆盖 2,997 个交易日，严格遵循 T → T+1 → T+2 执行滞后与单边 10 bps 交易成本（单次完整切换 20 bps）。夏普与索提诺比率采用无风险利率 Rf = 2.0%。*

| 组合 / 策略 | 年化收益（CAGR） | 年化波动率 | 最大回撤 | Calmar | 夏普比率（Rf=2%） | 索提诺比率（Rf=2%） | 累计净值倍数 |
|---|---:|---:|---:|---:|---:|---:|---:|
| **双维度综合轮动（主策略）** | **42.54%** | **25.01%** | **−32.27%** | **1.32** | **1.62** | **2.30** | **79.0×** |
| **60% 综合轮动 + 40% 黄金（示例配置）** | **30.96%** | **16.21%** | **−21.49%** | **1.44** | **1.79** | **2.59** | **27.8×** |
| 边际资金流单维度 | 34.95% | 26.07% | −48.17% | 0.73 | 1.26 | 1.77 | 40.2× |
| 市场宽度单维度 | 30.40% | 24.21% | −34.79% | 0.87 | 1.17 | 1.64 | 26.4× |
| 50/50 每日再平衡基准 | 22.75% | 23.65% | −41.04% | 0.55 | 0.88 | 1.20 | 12.5× |
| 纯万得微盘股（`8841431.WI`） | 36.87% | 31.06% | −48.17% | 0.77 | 1.12 | 1.51 | 47.9× |
| 沪深 300 全收益（`H00300.CSI`） | 8.47% | 21.35% | −46.06% | 0.18 | 0.30 | 0.42 | 2.7× |

- **严格帕累托协同效应：** 单纯市场宽度可有效压低回撤（−34.79%）但收益温和（30.40%）；单纯边际资金流上行弹性更强（34.95%）但未能躲过 −48.17% 的深跌。双维度合成后收益跃升至 **42.54%**、最大回撤同步压缩至 **−32.27%**，且仅在 **52.30%** 的交易日持有微盘股。
- **连续 13 个日历年全部跑赢基准：** 2014 至 2026 年 4 月的 **13/13** 个日历年中，双维度综合轮动每年均跑赢 50/50 基准（信息比率 **1.31**）；即便完全剔除 2015 年牛熊行情，2016 年 1 月至 2026 年 4 月累计收益仍达 **11.13 倍**（50/50 基准仅 **3.92 倍**）。
- **2024 年初量化/DMA 流动性危机防御：** 策略提前切换至防守风格，将 2024 年 1–2 月最大回撤控制在 **−9.93%**（同期微盘指数 −46.73%、50/50 基准 −26.96%），2024 全年录得 **+34.06%** 回报。
- **周度篮子敏感性稳健：** 将资金流微盘成分由月度刷新改为周度刷新（`--flow-frequency weekly`），切换次数反由 `207` 次降至 `193` 次，年化收益升至 **43.74%**，最大回撤进一步降至 **−30.18%**。

---

## 核心结果可视化

### 1. 累计净值曲线与动态回撤（2013–2026）

![累计净值与回撤](assets/charts/01_equity_curves.png)

### 2. 分年度收益对比（13/13 个日历年跑赢 50/50 基准）

![年度收益对比](assets/charts/02_annual_returns.png)

### 3. 多资产黄金配置：风险收益前沿与夏普峰值

上金所现货黄金（`AU9999.SGE`）与双维度综合轮动的日收益相关性低至 **0.0126**。在示例性的 **40% 黄金权重** 下，组合年化波动率下降 35%（`25.01% → 16.21%`），最大回撤收窄三分之一（`−32.27% → −21.49%`），夏普比率达到样本峰值 **1.79**（索提诺比率 **2.59**）。

![黄金配置前沿](assets/charts/03_gold_frontier.png)

### 4. 交易费用压力测试与盈亏平衡点

全样本共发生 **207 次** 完整风格切换（年化单边换手率 `16.79×`）。策略相对 50/50 基准的单边盈亏平衡费率为 **54.2 bps**（单次切换 108.4 bps），相对静态持有微盘股的单边盈亏平衡费率为 **22.0 bps**（单次切换 44.1 bps）。

![费率敏感性压力测试](assets/charts/04_fee_sensitivity.png)

### 5. 微盘尾部风险演变与调仓频率收益归因

为何必须择时而非永久满仓？相对全 A 等权代理的微盘相对最大回撤已从 **−8.90%**（2013–2016）加深至 **−26.45%**（2024–2026）。同时，自下而上的调仓频率归因表明：季度→月度（**+8.84%/年**）与月度→周度（**+7.76%/年**）的增量收益主要来自**成分替换**，而周度→日度则因频繁等权再平衡拖累转为 **−0.54%/年**。

![尾部风险与收益归因](assets/charts/05_regime_and_attribution.png)

---

## 策略框架总览

```text
日频 A 股全市场面板（2009–2026）
 ├── 维度一：市场宽度（50%）
 │    ├── MA20 趋势宽度      （非 ST 且上市 >180 天个股中高于 20 日均线占比）
 │    ├── 权重扩散           （全 A 等权 20 日复合收益 − 沪深 300 全收益 20 日收益）
 │    └── 行业扩散           （申万一级行业 20 日等权收益为正的行业占比）
 │
 └── 维度二：边际主动资金流（50%）
      ├── 微盘净买入总量强度 （近 5 日主动净买入额 / 近 5 日成交额，EMA10 平滑）
      └── 相对主动强度变化   （(微盘−沪深300强度差) 相对前 20 日均值偏离，EMA10 平滑）
             │
             ▼  严格因果滚动 5 年历史分位数（[t-5Y, t)，至少 252 个历史观测）
      综合得分 S_t = 0.50 × 市场宽度得分 + 0.50 × 资金流得分
             │
             ├── S_t > 0.50  ──► 目标 100% 万得微盘股指数（8841431.WI）
             └── S_t < 0.50  ──► 目标 100% 沪深 300 全收益指数（H00300.CSI）
             │
             ▼  严格因果时序：T 日收盘信号 -> T+1 收盘换仓扣费（单边 10 bps）-> T+2 计收益
      可选多资产黄金分散层（10%–50% AU9999.SGE，每日再平衡）
```

---

## 仓库目录结构

```text
china-microcap-rotation/
├── README.md                              # 英文首页
├── README.zh-CN.md                        # 中文首页（本文件）
├── LICENSE                                # MIT 开源协议
├── config/
│   ├── research.json                      # 回测区间、滚动窗口、费率与黄金权重配置
│   └── mysql.example.json                 # MySQL 模板配置（仅 audit 模式可选）
├── microcap/                              # 基于 Polars 的量化研究与回测引擎
│   ├── __main__.py                        # CLI 入口（audit / baseline / run）
│   ├── data.py                            # Parquet 读取、日历对齐与可选库表校验
│   ├── signals.py                         # 个股面板、市场宽度、资金流与因果分位数
│   ├── backtest.py                        # 严格 T->T+1->T+2 轮动回测与费用核算
│   ├── gold.py                            # AU9999.SGE 多资产黄金配置模块
│   └── attribution.py                     # 微盘重建、跟踪误差、阶段风险与归因分解
├── tests/                                 # 执行时序、扣费、跨假期顺延与黄金单元测试
├── scripts/
│   └── generate_charts.py                 # 从回测结果 CSV 一键重绘全套高清图表
├── results/
│   ├── monthly/                           # 可审计汇总 CSV（月度基准）
│   └── weekly/                            # 可审计汇总 CSV（周度敏感性对照）
├── assets/charts/                         # 嵌入 README 与研究报告的高清 PNG 图表
├── docs/
│   ├── report.zh-CN.md / report.md        # 中英双语完整研究报告（Markdown）
│   ├── methodology.zh-CN.md / methodology.md  # 公式与实现口径
│   ├── validation.zh-CN.md / validation.md    # 验收与敏感性记录
│   └── data_schema.zh-CN.md / data_schema.md  # 数据目录与字段规范
└── reports/
    ├── China_Microcap_Rotation_Report_ZH.pdf  # 排版精美的中文研究报告 PDF
    ├── China_Microcap_Rotation_Report_EN.pdf  # 排版精美的英文研究报告 PDF
    ├── China_Microcap_Rotation_Deck.pdf       # 21 页核心演示文稿（PDF）
    └── China_Microcap_Rotation_Deck.pptx      # 21 页可编辑演示文稿（PPTX）
```

---

## 快速开始

### 1. 环境安装与单元测试（无需原始行情数据即可运行）

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .\.venv\Scripts\activate
pip install -r requirements.txt

# 运行单元测试（验证因果执行滞后、扣费、分位数排名、跨假期顺延及黄金配置）
python -m unittest discover -s tests -v
```

### 2. 完整回测复现

出于第三方行情授权与仓库体积限制（60 个 Parquet 约 828 MB），本仓库不包含原始行情文件。请参照 [`docs/data_schema.zh-CN.md`](docs/data_schema.zh-CN.md) 在根目录准备 `data/` 文件夹，随后执行：

```bash
# 生成指数及 50/50 基准净值
python -m microcap baseline

# 运行完整双维度轮动、黄金配置、微盘重建与收益归因（月度基准）
python -m microcap run

# 运行资金流周度篮子敏感性实验
python -m microcap run --flow-frequency weekly

# 可选：核验本地 Parquet 与 MySQL 镜像一致性（需配置 config/mysql.local.json）
python -m microcap audit

# 基于任意运行输出目录重新生成全套高清图表
python scripts/generate_charts.py --run-dir outputs/run-<timestamp> --out-dir assets/charts
```

---

## 局限性、免责声明与开源协议

- **指数历史回溯区间：** 万得微盘股指数（`8841431.WI`）于 2021 年 3 月正式发布，此前为历史回溯数据（但 2021 年后的实盘样本中，策略依然每年跑赢 50/50 基准）。
- **模拟组合跟踪误差：** 本地重建最小 400 只模拟组合与万得指数日收益相关性为 **99.49%**，年化跟踪误差 **3.48%**（最大单日偏差出现在 `2015-07-10`），主因是缺少独立的历史停复牌与退市风险警示数据表。
- **行业固定快照回填：** 申万一级行业采用按股票固定快照回填，可能为行业扩散子指标引入轻微前视风险。
- **涨跌停与实盘容量约束：** A 股 `±10% / ±20%` 涨跌停板制度在极端流动性踩踏期间可能限制 T+1 日完全退出。实盘落地建议引入阈值缓冲带（如 `0.55 / 0.45`）或连续权重映射，并通过多日 VWAP/TWAP 拆单将微盘单边冲击成本控制在 **22.0 bps** 盈亏平衡线以内。
- **研究免责声明：** 本项目仅供量化策略研究与学术交流，不构成任何投资建议；历史回测业绩不代表未来表现。
- **开源协议：** 源代码遵循 [MIT License](LICENSE)。

---

## 参考文献

- 兴业证券（郑兆磊、宫民、罗雨）(2026). 《如何把握微盘的配置窗口？——历史复盘、收益分解与双维度择时》.
- Amihud, Y. (2002). Illiquidity and stock returns: Cross-section and time-series effects. *Journal of Financial Markets*, 5(1), 31–56.
- Chan, K. C., & Chen, N.-F. (1991). Structural and return characteristics of small and large firms. *The Journal of Finance*, 46(4), 1467–1484.
- De Moor, L., & Sercu, P. (2013). The smallest firm effect: An international study. *Journal of International Money and Finance*, 32, 129–155.
- Merton, R. C. (1987). A simple model of capital market equilibrium with incomplete information. *The Journal of Finance*, 42(3), 483–510.
