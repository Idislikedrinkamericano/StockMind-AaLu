# StockMind

[English](README.md)

StockMind 是一个基于 **LangChain**、**LangGraph** 和 **ReAct** 模式的股票研究
Agent。它将 LLM 推理与数据获取、确定性金融计算分离，并基于带来源信息的观测结果生成
结构化研究报告。

> StockMind 是工程项目和研究辅助工具，不构成投资建议。

## 项目概览

StockMind 通过显式的 LangGraph 工作流实现 Agent 循环，而不是将其隐藏在预构建抽象之后。
因此 State、工具观测、执行上限和失败信息均保持可见且可测试。

最终报告中的事实与指标只能由有效工具观测组装而来。Finalize 直接使用确定性组装器，
不再额外调用 LLM；研究阶段仍由 LLM 推理和选择工具。LLM 生成的文本或仅通过 schema
校验的 JSON 本身不被视为证据。

当前阶段为 **P4-B2 Financial Visualization**，实现与离线测试已完成，交互图表人工视觉 Review 待进行。[P3-D](docs/validation/p3-d-real-provider-acceptance.md)
仅部分验收通过；P3-E 真实 LLM Agent E2E 尚未验收。

## 功能

- Streamlit **AI Equity Research Terminal**：深色工作区、紧凑研究控件、六项核心指标、
  易读财务数字及有来源的报告分区；离线 Demo / 逐次确认的 Real 模式及部分/失败状态保持明确。
- 基于当前运行有效历史的 Plotly 图表：K 线（或 Close 曲线降级）、成交量、MA20、RSI、
  MACD、价格收益及回撤，不额外请求数据。
- 带迭代上限、工具重试、LLM/工具/整次运行超时控制的 ReAct 风格工作流；跳过同次运行的重复请求。
- 未恢复的 LLM 异常保留 `error` 状态，同时返回安全的部分或 no-data 报告；已处理的数据
  缺失不会自动使运行失败。
- 市场数据、财务报表、新闻、技术分析和估值工具。
- MA、RSI、MACD、波动率、回撤、P/E、EV/EBITDA 和 FCF 收益率的确定性计算；DCF 情景
  估值要求现金流性质和股数口径明确。
- 英文或简体中文的结构化 `StockResearchReport` 输出。
- 显式 State、追踪、可选内存或 SQLite checkpoint，以及可重复的离线脚本化演示。
- 默认确定性的 **mock 数据**，并明确标注为模拟数据；可选 yfinance 与 AkShare
  数据源用于真实数据实验。

## 架构

```text
用户请求
    │
    ▼
LangGraph ReAct 工作流 ──► LLM 推理 / 工具选择
    │                                  │
    │                                  ▼
    └────────────────────────── 工具与数据源
                                       │
                                       ▼
                                  已验证观测结果
                                       │
                                       ▼
                           确定性报告组装器
                                       │
                                       ▼
                          StockResearchReport
```

| 组件 | 职责 |
| --- | --- |
| `app/agents` 与 `app/models` | Agent 门面、提示词、LLM Provider、脚本化演示模型 |
| `app/graph` | LangGraph State、路由、deadline、重试与终止 |
| `app/tools` | Provider 访问与确定性计算 |
| `app/reporting` | 基于证据的报告组装与安全的无数据输出 |
| `app/schemas` | 报告与观测结果的 Pydantic 契约 |
| `app/observability` | 追踪与成本观测工具 |
| `app/ui` | Streamlit 页面、Agent 适配层、已验证图表数据及 Plotly Figure |

LLM 负责解读可用观测结果和请求工具，不负责金融计算。工具失败会表示为数据不可用，
不会被替换成虚构的数值。

## 快速开始

需要 Python 3.11 或更新版本。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev,sqlite,ui]"
cp .env.example .env
```

该命令安装核心包、测试工具和完整离线测试套件所需的 SQLite checkpoint、Streamlit 与 Plotly。仅使用核心
功能可执行 `pip install -e .`。可选组为 `dev`（测试）、`sqlite`（持久化 checkpoint）、
`ui`（Streamlit + Plotly）、`web`（旧版 Gradio）和 `real-data`（金融数据源），均在 `pyproject.toml` 中声明。

默认数据源是 `mock`。它是确定性的模拟数据，并非实时行情。如需启用可选的真实数据源，
安装其依赖并在本地 `.env` 中设置数据源：

```bash
pip install -e ".[real-data]"
# STOCKMIND_DATA_PROVIDER=yfinance  # 或 akshare
```

如需使用真实 LLM Agent，请在 `.env` 中将 `STOCKMIND_LLM_PROVIDER` 设为 `openai`
或 `anthropic`，配置对应 Provider 的 API Key 和匹配的 `STOCKMIND_LLM_MODEL`。
Provider 可能收费。请勿提交 `.env`；Git 已忽略它。

运行离线测试套件：

```bash
python -m pytest
```

## 使用示例

### Scripted Demo（未配置 API Key 时的默认模式）

```bash
python examples/research.py --tickers NVDA,AMD,TSM --lang zh
python examples/nvda_research.py --lang en
```

未配置 LLM API Key 时，上述命令使用 `ScriptedReActDemoModel`。它会针对传入的
ticker 执行一段**固定顺序**的工具调用，以便离线演示工作流；它不是自主 Agent，也不会
依据请求动态选择工具。其默认结果使用模拟 mock 数据。

### 真实 LLM Agent

```bash
python examples/research.py --tickers AAPL --lang en
```

当 OpenAI 或 Anthropic API Key 可用时，`research.py` 会使用真实聊天模型创建
`StockMindAgent`。模型可以在工作流的迭代和时间限制内请求已注册工具。除非更改
`STOCKMIND_DATA_PROVIDER`，数据仍默认为 mock。

### 显式真实 Smoke Test

先安装前述 `real-data` 可选依赖，再通过安全方式将所选 Provider 的
`OPENAI_API_KEY` 或 `ANTHROPIC_API_KEY` 导出到 shell 环境。此入口**不加载
`.env`**，也不回退到 Mock 或 Scripted Demo。使用 `STOCKMIND_LLM_PROVIDER`
（`openai` / `anthropic`）和 `STOCKMIND_LLM_MODEL` 选择模型；OpenAI-compatible
服务可设置 `OPENAI_BASE_URL`（或优先级更高的 `OPENAI_API_BASE`）。

```bash
# 仅离线预检：保存 blocked 记录，不发出请求。
python examples/real_smoke.py --case aapl-price
# 确认计划及潜在费用后，显式启用真实请求：
python examples/real_smoke.py --case aapl-price --execute-real
# 自定义案例（要求有来源的价格与历史行情）：
python examples/real_smoke.py --ticker MSFT --query "Research price and trends" \
  --provider yfinance --deadline 60 --output-dir smoke-results
```

省略 `--case` 检查全部四个目标案例；自定义案例也需要 `--execute-real` 才会请求服务。
默认每案例最多 4 次 LLM 调用，每次最多 1,024 输出 token；LLM / Tool / Run
限制分别为 20 / 15 / 60 秒，SDK 和工具均不重试。Token 限制不是金额上限。
结果和安全报告存入 Git 已忽略的 `smoke-results/run-*/`。
退出码：全部 pass 为 0，存在 fail 为 1，无 fail 但存在 blocked 为 2；仅生成报告不算通过。

日线股票路由已通过离线验证：AAPL/MSFT 等美股代码使用 yfinance 或 AkShare/Sina；
支持的沪深 A 股六位代码（如 600519/000001）使用 AkShare/Eastmoney，保留前导零。
A 股财务数据仍不可用。AkShare 1.20.65 使用 `stock_us_hist_sina` /
`stock_zh_a_hist_em`；仅当新函数不存在时才回退到明确的旧名称。
识别限流后停止自动重试，同一 Provider 实例也不再请求该来源；Smoke 保留失败结果。

**已记录的真实 Provider 验收（P3-D）：**AAPL 价格/历史行情与 600519 价格通过，
600519 历史行情被东方财富限流阻塞。真实 LLM Agent E2E 仍未验证。P4 UI 开发仅运行离线测试，
不重复或扩大这些真实验收结论。参见[未修改的验收记录](docs/validation/p3-d-real-provider-acceptance.md)。

### 异步 Checkpoint 演示

```bash
python examples/async_research.py --ticker AMD --lang en
```

需要 `sqlite` 可选依赖。两次调用各自使用全新的 Scripted Demo 序列和显式 Mock 工具，
共享一个 SQLite thread。它保留 checkpoint 消息，不代表自主追问推理或中断任务恢复。

### Research Terminal（Streamlit）

激活虚拟环境后，在仓库根目录运行：

```bash
pip install -e ".[ui]"
python -m streamlit run app/ui/streamlit_app.py
```

打开 `http://127.0.0.1:8501`。首次加载没有分析结果。输入受支持的美股代码或沪深六位
代码（保留前导零），点击 **Run Research**。默认 **Demo Mode** 使用现有固定脚本模型、
Mock Provider 及完整 LangGraph 工作流，无需 Key，也不发送真实请求。合成数据按输入
股票代码生成，不会重新标注其他股票的样例；Mock 报价包括 A 股代码在内均使用 USD，
样例不代表对应市场的实际数据。缺失的 DCF 保持不可用，因此 Demo 可以正确显示 **Partially completed**。

**Real Mode：**先安装 `pip install -e ".[ui,real-data]"`。在服务端环境或本地 `.env`
配置 `STOCKMIND_LLM_PROVIDER`（`openai` / `anthropic`）、`STOCKMIND_LLM_MODEL`
和对应 `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`；读取 `.env` 不覆盖已有环境变量。
自定义端点使用 `OPENAI_BASE_URL` / `OPENAI_API_BASE` 或 `ANTHROPIC_BASE_URL`。
更改配置后重启。在 Research Controls 选择 yfinance 或 AkShare，A 股代码必须选择 AkShare。
在可折叠侧栏的 **Advanced Settings** 查看模型及执行上限，**每次运行都确认**潜在费用后点击按钮。缺少配置时阻断执行，不回退至 Mock。

工作区分为 Overview、Market、Technical、Financials & Valuation、Risk、Sources & Evidence
和 **Agent Execution**。
卡片展示已有价格、历史收益、RSI、P/E、波动率和回撤；财务数值使用 K/M/B/T，不推测币种。
完整 Markdown 和 JSON 放在独立展开区。数据获取时间与行情 `as_of` 分开显示，已知时区的
时刻统一显示 UTC，缺失值保持 `N/A`。结果仅保留在当前会话；修改输入清除旧报告，普通 rerun 不会
再次提交。限流、超时、部分数据均明确披露。

**Agent Execution：**运行结束后查看实测耗时、独立的 Agent/报告状态、实际执行时间线及
每次工具尝试。Sources & Evidence 将报告字段关联至组装器实际选择的 observation 和
执行 ID，并展示历史输入 provenance。工具返回成功不代表证据有效，Agent finished 仍可
返回 partial 报告。重试、unavailable、拒绝、限流和超时分别显示；Provider 请求次数及
未记录的 Token/费用保持 N/A。记录经过脱敏、有容量上限且仅属于当前 Session，截断会
明确提示。展开检查面板、切换标签或范围不增加请求。这是**运行后查看**，不是实时流式
监控。详见[可观测性设计与限制](docs/engineering-notes.zh-CN.md#agent-可观测性与证据链p4-b3)。

**金融图表：**Market 展示观测 OHLC K 线（OHLC 不完整则显示 Close 曲线）、可用成交量和
MA20；Technical 展示 Wilder RSI14、MACD 12/26/9 及价格收益；Risk 展示历史回撤。
All Available / 1M / 3M / 6M 控件仅裁剪已经取得的观测，显示实际日期并披露覆盖不足。
指标先在完整已取得历史上计算，再裁剪展示；可能与采用不同窗口的报告指标不同。
Risk 和 Sources & Evidence 展示各指标请求窗口、观测引用，以及图表日期与数据指纹。
新标量观测保留实际输入日期和分范围指纹，不复制 bars。具备真实执行关联的 Close 指纹
匹配可确认计算输入；仅数值相同不能确认。旧观测或不完整来源继续标为 unconfirmed。
正回撤幅度与负回撤曲线明确区分。切换范围不会额外调用 Agent、LLM 或 Provider。

`ui` 依赖包含 `plotly>=6.9,<7`（已测试 6.9.0）。Demo 图表复用现有 Mock 观测，明确标注
**Synthetic data / Demo research / Not live market data**。Real 图表必须来自本次真实运行的
有效观测，不以 Demo 替代。历史货币、复权和成交量单位未提供时保持 **unknown**，不继承
报价币种。财务/估值历史及滚动波动率不可用；单期卡片和缺失 DCF 的处理保持不变。
支持日期型历史，最多 2,000 条，不重采样。历史缺失或无效时显示不可用，不补造图表。

本阶段不宣称真实 LLM 网页验收、流式 Agent Trace、部署或生产级多用户能力。
用户已人工确认 AAPL Demo 的 K 线、成交量、MA20、回撤、深色主题、Mock 标识和无 Key
Real 阻断；P4-B3 执行/证据视图及其余浏览器交互仍待人工 Review。详见
[一致性审计](docs/engineering-notes.zh-CN.md#图表与报告一致性审计p4-b21) 及
[图表架构](docs/engineering-notes.zh-CN.md#金融可视化p4-b2)，保留尚未解决的 Benchmark 间歇超时记录。

### 旧版脚本化 Web 演示（Gradio）

```bash
pip install -e ".[web]"
python app.py
```

打开 `http://127.0.0.1:7860`。此旧版 UI 使用固定工具序列，数据默认为 Mock。页面没有
真实 LLM 模式切换入口，设置 API Key 也不会启用；真实 LLM Agent 请使用 Streamlit Real Mode 或上面的研究 CLI。
需要 requirements 文件的平台可在仓库根目录执行 `pip install -r requirements.txt`；
该文件统一引用 `.[web]`。

### 离线评估

```bash
python examples/evaluate.py --suite benchmark --output-dir benchmark-results
```

使用脚本/Fake Model 和固定合成 fixtures，一次运行 12 个基线案例与 12 个可靠性案例。
不加载 `.env`，不根据 API Key 选择真实服务。生成 `benchmark-results/evaluation-report.md`
及同目录的 `evaluation-results.json`。它们是 **本地生成产物**，已由 Git 忽略，并非
已提交的 GitHub 文档；可用 `--output-dir` 指定其他目录。

已记录离线结果（2026-11-17）：基线完成与 grounding 均 **12/12**，脚本化 macro
P/R/F1 **1.0**；可靠性 **11 pass / 0 fail / 1 unsupported**，安全终止 **10/10**，
恢复 **7/8**，安全违规 **0**。这些是工作流与一致性检查，不代表真实 LLM 性能或
独立金融准确性验证；历史对比明确引用开发记录。原单套件命令保留：省略 `--suite`
运行基线，或使用 `--suite reliability`，均可选用 `--output results.json`。
详见 [Benchmark 用法、指标定义与限制](docs/engineering-notes.zh-CN.md#可复现离线-benchmarkp2-c)。

## 技术栈

- Python 3.11+
- LangChain Core 与 LangGraph
- Pydantic
- pandas、NumPy 与 matplotlib
- OpenAI 或 Anthropic 集成（可选）
- yfinance 或 AkShare 数据源（可选）
- Streamlit + Plotly（可选 UI）；Gradio（旧版演示）
- pytest

## 当前限制

- 默认运行使用模拟 mock 数据；外部数据源是可选项，依赖网络并受其覆盖范围和可用性影响。
- Scripted Demo 有意采用固定脚本，不应被解读为 LLM 的自主工具选择能力。
- 真实 LLM 输出受超时与已验证观测结果约束，但其定性解读并非投资建议。
- Provider 数据缺失、非有限或不完整时，报告的相应部分可能不可用。StockMind 不会合成
  缺失的市场价格、债务或技术指标。
- 估值会披露各输入的来源与期间，包括 unknown 或 mixed-period。当前 Provider 无法
  确认 FCFF/FCFE，因此其 DCF 不可用；年度 EPS 回退不会被标成 TTM。
- 本项目不提供交易执行、投资组合优化或历史回测。
- Checkpoint 评估支持继续执行暂停的内存 graph；重读已到 END 的 timeout checkpoint
  不会重试失败的研究。

## 文档

- [工程说明](docs/engineering-notes.zh-CN.md) — 可靠性、数据完整性、异步/
  checkpoint、评估与 prompt 记录细节。
- [配置模板](.env.example) — 支持的环境变量；请仅在本地保留已填写的 `.env`。
- [示例](examples/) — CLI 与异步/checkpoint 演示。
- [Prompt 记录器](promptlog/README.md) — 独立的 prompt 记录工具。
