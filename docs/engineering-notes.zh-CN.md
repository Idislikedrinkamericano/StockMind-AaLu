# StockMind 工程说明

[English](engineering-notes.md) · [项目主页](../README.zh-CN.md)

本页保留面向贡献者的实现细节，避免项目主页变成开发记录。

## Agent 可观测性与证据链（P4-B3）

2026-12-03 开始，2026-12-18 恢复并验证。main / `e9c8574` 基线干净，P4-B2 与 P4-B2.1 已提交。本节更新当前
provenance/UI 能力，旧章节和开发日志保留各自当时结果。本阶段没有真实金融 API 或
付费模型请求；会话中没有可用浏览器交互工具。

### 现有能力审计与最小改动

已有 `TraceCollector` 记录运行起止、模型步骤完成、工具尝试/结果、去重和 Finalize，
提供 UTC 时间、单调时钟耗时及可选 JSONL。缺少调用开始、逐次执行 ID、观测关联和
输入历史；`total_latency_ms()` 在结束后仍继续增长。State 已包含 observations/errors，
报告验证会将输出与确定性组装结果对照。旧 UI 只保存工具名，标量输入没有保留指纹。

本轮扩展同一个 Collector，Streamlit 显式使用 `detailed=True`。默认 CLI/Gradio/
Evaluation 的事件顺序与尝试计数语义保持不变，新增开始/选择事件只进入详细模式，
没有第二套 tracing 后端、SaaS、依赖或 UI 磁盘日志。旧可选原始日志不会被此模式追溯
脱敏，也不会导出到新工作区。

必要核心修改仅为已有边界的埋点、可选 assembler 审计信息、工具结果的新增 provenance
字段及结束时间冻结。路由、重试、deadline、金融公式和报告 Schema 均不变。采集失败
设置 incomplete，不能破坏报告或吞掉 `CancelledError`。固定时钟对比默认/详细模式，
验证报告、工具结果和终止行为相同。

### 生命周期、ID、事件和计时

`StockMindAgent.arun` 启动 Collector；详细模式将真实 ID 写入 `metadata.trace_run_id`，
UI result/chart 使用该 ID。事件 ID/序号在采集时分配；实际安排的请求使用 run/step/序号
生成执行键，重试追加 attempt 后缀，不依赖可能重复的模型 Tool Call ID。
保留并发完成的实际顺序；observations 仍按原 Workflow 请求顺序保存，并附上成功
attempt ID 与原 Call ID。

实际边界：`run_start`；`model_start` 和原有 `agent_step` 完成/失败；`tool_start`
和 `tool_call` 完成/失败；实际超时/取消；`tool_rejected`、`tool_skipped`、
`tool_not_started`；收集后的 `observation_recorded`；`assembly_start`；原有组装器
选择位置的 `observation_selected/rejected`；必要时 `assembly_failed`；`finalize`；
`run_end`、`run_failed` 或 `run_cancelled`。不记录模型文本、隐藏推理或虚构规划。
观测 selected 表示**组装器选择**，不是独立市场验证。UI 继续经过原有报告一致性验证后
才显示已确认的报告关联；拒绝或不完整的链接保持 unconfirmed。

耗时使用 `perf_counter`，UTC 时间表示实际记录边界。Run duration 在 Collector 关闭时
冻结，不取渲染时间、不累加并发工具耗时；没有实测耗时的开始/拒绝事件显示 N/A。
模型次数由明确的调用开始事件统计，不用总事件数或迭代上限推测。无 Key 的 preflight
不产生 Run。

关闭后的 Collector 拒绝迟到写入，预期 Run ID 防止旧运行在复用后写入或关闭新运行。
同步 Provider 在线程中执行时，timeout/取消不能保证强制停止底层工作；迟到返回不能
被已取消的 await 保存，也不能挂到新 Run。不为重建 Trace 重新取数。END timeout
checkpoint 仍不支持恢复。本轮为运行后查看，不是流式监控、恢复 UI 或持久化 Trace。

### 证据链与输入 provenance

Assembler 可选审计在实际赋值处记录所选 observation 索引；`metadata.report_evidence`
保存选择引用及明确的 metric/payload-path 对应关系，不改变报告 Schema。UI 必须匹配
run ID、观测引用和 execution ID，并通过现有报告校验及 ticker/source 检查；不能凭
数值相同、工具名相似或时间接近猜关联。旧 State 缺少 ID 时保持 unconfirmed。
MA/MACD/当前回撤的 `tool.*` 项是已有工具观测，不是假造的新报告字段；缺失指标仍为
unavailable。财务/估值输入沿用既有来源和期间元数据。

五个历史标量工具直接从已经取得的历史结果附加 provenance：实际 ticker/source、
请求与返回 period、请求/观测 frequency、实际起止日期和条数、取数时间、计算名称、
参数、消费字段、输入范围及哈希。历史契约未提供货币/复权/成交量单位，继续 unknown。
不复制完整 bars；采集异常仅返回 provenance unavailable，不改变计算结果或再次请求。

旧图表哈希函数移至 `app/tools/provenance.py`，UI 继续导出同名函数。
`stockmind-history-v1` 保留 P4-B2.1 字节语义：按输入顺序、紧凑且键排序的 JSON、
SHA-256，不含取数时间。明确区分三个 scope：

- `ordered-date-OHLCV`：完整取得快照 `snapshot_sha256`。
- `ordered-date-close-full-history`：全部取得日期/Close，`history_close_sha256`。
- `ordered-date-close-calculation-input`：实际消费日期/Close，`input_sha256`。

MA20 取 3mo 历史的最后 20 个 Close；RSI14、MACD 12/26/9、波动率、回撤使用各自完整
历史。图表先计算再裁剪，交互不改变完整历史哈希。工具保持 Provider 输入顺序，图表
沿用已有日期排序。必须有真实执行链接，且身份、来源、算法、scope、参数及哈希吻合，
才能确认 Close 计算输入相同。Close 哈希相同不意味着 OHLCV 快照相同。
报告 1y/图表 6mo 回撤仍独立披露。指纹仅标识数据，不证明真实性；未保留标量输入 bars，
不宣称完整重放或独立复算全部历史结果。

### UI、分类、安全与容量限制

新增第七分区 **Agent Execution**：Run Summary、顺序 Timeline、逐次 Tool Inspector、
失败/终止摘要；**Sources & Evidence** 增加指标链接与输入来源。报告失败时保留当前实际
执行记录；preflight 阻断不伪造 Run/Timeline。UI 为英文，使用原生 Streamlit 组件与现有
转义的深色组件。

统计基于保留事件：Tool Attempts 是实际开始的调用，包含 Schema 校验和重试；成功只
表示返回，不表示证据有效；unavailable 是返回工具的子集，不属于异常。失败、超时、
拒绝和跳过分别统计；组装器 selected/rejected 与报告一致性验证分开。Provider 请求
次数 **N/A**，不能用工具数推算。Agent 状态和报告完整性独立，不展示未记录的 Token/费用。

详细模式采集时使用参数/结果字段允许列表，省略自由查询、模型 prompt/response/推理、
headers 和完整 Provider payload。嵌套敏感字段、配置密钥、含凭据 URL、敏感路径在
进入内存/详细模式 JSONL 前删除或脱敏；原始异常变为固定类别。未知参数字段显示省略
数量；UI adapter 再做防御性处理，动态 HTML 沿用转义。
上限为 512 事件、240 字符文本、40 个列表元素、48 个字典字段、6 层嵌套、8192 字符
投影 payload、2,000,000 字符结果检查范围。超限/失败明确显示 incomplete，保留计数
不冒充完整总数；大型 bars/新闻内容只保留条数摘要。无持久化存储、全局 Collector、
跨 Session 缓存或新服务。

Adapter 冻结普通可 JSON 序列化副本，不把原始 State、messages 或 Collector 放入 Session。
展示前验证 ticker/mode/provider/run/result 绑定；新提交清除旧结果与 Trace，新失败
不能显示旧成功。rerun、标签、expander 和图表范围不请求研究；原有 Real 逐次确认及
API Key 检查继续生效。

### 实际验证

**2026-12-18 在 Downloads 实际仓库完成最终验证**，复用 Python 3.12.8、pytest 9.2.0、
Streamlit 1.67.0、Plotly 6.9.0；未安装依赖。中断临时文件已不在，仅剩虚拟环境链接。
从本会话 25 条公开工具调用恢复原有 30 个文件修改块，保留实现、原始 Prompt、失败
记录及旧日志全部 280,401 字节前缀。恢复补丁与此前同为 173,523 字节，同步后核对
26 个文件与工作副本一致；无关基线文件未改变。

恢复复核修正了两项仅涉及新 Trace 的问题，均先用测试复现失败：工具执行失败被重复
记为请求拒绝，并使用了最后一个请求 ID；无效补充标量证据清为空值后仍可能显示 linked。
分别删除重复事件、复用已有有限数字展示校验；保留原错误处理。NaN/Inf/布尔/非数值
显示 unconfirmed，实际引用保留用于审计，正常缺失值仍为 unavailable。

| 实际仓库验证 | 真实结果 |
| --- | --- |
| 恢复后 Agent/Tools/Providers/Reporting/UI 定向集 | 543 passed，27.30 秒 |
| 新增重复拒绝事件回归，修复前 | 1 failed，0.48 秒 |
| 删除重复事件后定向集 | 544 passed，20.62 秒 |
| 首次完整测试集 | 709 passed，39.69 秒 |
| 新增无效补充证据回归，修复前 | 4 failed、31 deselected，0.61 秒 |
| 最终 Trace / provenance / trace AppTest 三文件 | 59 passed，6.60 秒 |
| 最终完整测试集 | **713 passed、0 failed、0 skipped**，41.03 秒 |
| `compileall -q app tests web` | 退出码 0 |
| `git diff --check` | 退出码 0，无空白错误 |
| Streamlit 本机启动、健康端点与首页 | HTTP 200 / 200；健康正文 `ok` |

原工作副本的失败（3 项旧 UI 断言、1 项未固定 Mock 新闻时间）及修复均保留在 Codex 日志。
首次本机启动被沙箱 socket 权限阻止，获准本地启动后成功。一条诊断读取命令将全部
provenance 都当作历史数据，出现 `KeyError: requested_period`；限定五个历史工具后
成功读取已保存结果，没有再次执行 Agent 或请求 Provider。这些属于验收辅助命令/
环境问题，未被掩饰为测试通过，也未因此修改生产代码。

实际命令（均在实际仓库；完整定向命令见日志）：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py tests/test_input_provenance.py tests/test_streamlit_trace.py -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b3-benchmark
PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b3-pycache .venv/bin/python -m compileall -q app tests web
git diff --check
```

Benchmark **仅执行一次**，状态 `completed_with_unsupported`：P2-A 完成 12/12、
grounding 12/12、macro precision/recall/F1 均 1.0；P2-B 为 11 pass / 0 fail /
1 unsupported，安全终止 10/10、恢复 7/8、安全违规 0。END checkpoint 恢复的
unsupported 继续计入恢复率分母。JSON/Markdown 位于 `/tmp/stockmind-p4b3-benchmark/`，
是本地临时产物，不提交。本次未出现间歇失败，不代表已查明或解决历史不稳定，也不
构成详细 Trace 的性能预算验证。Evaluation 使用旧事件模式，详细采集由独立 Workflow/
UI 回归及下述 Demo 验证。

**本次重新执行的 AAPL Demo：**Run `9f7e5ed483a3`，实测 **37.348833 ms**，
Agent `finished`、报告 `partial`、终止原因 `finished`。15 次尝试、15 次工具返回、
0 失败/超时/拒绝/跳过、1 项 unavailable（DCF）、15 条 observations、组装器选择 15、
拒绝 0、74 个事件。5 次模型调用均为 **Scripted Demo**，不是付费模型或自主决策。
Provider 请求计数仍为 N/A。临时验收脚本禁止真实模型/Provider 工厂及 socket 连接；
实际记录六次 Mock 历史取数，口径对照渲染没有增加取数。

实际请求开始顺序：
`get_historical_prices → search_company_news → get_stock_price → get_income_statement
→ get_cash_flow → get_balance_sheet → calculate_pe → calculate_ev_ebitda
→ calculate_fcf_yield → calculate_dcf → calculate_ma → calculate_rsi → calculate_macd
→ calculate_volatility → calculate_drawdown`。
并发任务实际完成顺序另在 Timeline 中保留。

| 历史工具 | 请求 | 取得日期 / 条数 | 实际 Close 输入 |
| --- | --- | --- | --- |
| MA20 | 3mo | 2026-09-20–2026-12-18 / 90 | 2026-11-29–2026-12-18 / 20 |
| RSI14 | 6mo | 2026-06-22–2026-12-18 / 180 | 全部 180 |
| MACD | 6mo | 2026-06-22–2026-12-18 / 180 | 全部 180 |
| 年化波动率 | 1y | 2025-12-19–2026-12-18 / 365 | 全部 365 |
| 回撤 | 1y | 2025-12-19–2026-12-18 / 365 | 全部 365 |

这些均为 Mock 合成日期/数据，频率 1d，货币、复权和成交量单位继续 unknown。
参数和三个 scope 的完整指纹保存在 `/tmp/stockmind-p4b3-demo/trace.json` 与
`summary.json`，同目录有 `report.json`、`report.md`。临时文件可能失效，本节保留验收
摘要。价格关联 `observations[2]:get_stock_price` 与
`9f7e5ed483a3:step:2:request:0:attempt:1`；最大回撤关联
`observations[14]:calculate_drawdown` 与 `9f7e5ed483a3:step:4:request:4:attempt:1`。
现有五项报告证据检查均通过。报告最大回撤 1y 为 29.9275%，图表 6mo 回撤幅度为
26.4423%，保留独立口径。MA 最后 20 个 Close、RSI/MACD 的 Close 历史在本次与图表
吻合，不能推导所有 Real Provider 快照一致。

兼容性：TraceEvent 可选字段、详细模式 observation metadata 属于新增字段；五个工具
结果增加 `input_provenance`，严格拒绝未知 JSON 字段的外部消费者可能需要适配。
报告 Schema、Providers、金融公式、工具窗口、依赖、Evaluation 评分及超时均不变。
旧可选原始日志不在新 UI 脱敏模式保护范围内。有界哈希/投影仍有 CPU 和内存开销，
尚未验证真实 Provider 延迟、负载或付费模型性能。HTTP/AppTest **不等于**浏览器视觉
验收，新分区交互、响应式布局仍待人工 Review。

限制：未完成 P3-E/真实 LLM E2E、A 股历史真实验收及新视图浏览器人工验收；无底层
Provider 请求计数、独立真实性/完整重放保证、流式或历史 Trace 存储。既有 Benchmark
间歇超时根因未确认，预算/评分不变。END timeout checkpoint 恢复仍 unsupported。
未进入 P4-C/P5/部署。

人工步骤：`python -m streamlit run app/ui/streamlit_app.py`；运行 AAPL Demo，检查第七
分区、finished/partial 独立状态、真实 Call ID、计数、Timeline、工具详情及证据/provenance。
检查 1y/6mo 风险口径、输入变化清理、交互不重复运行、无 Key Real 阻断、窄屏滚动与
深色主题可读性。无需付费请求。

## 图表与报告一致性审计（P4-B2.1）

2026-11-30：原有 15 个 P4-B2 未提交文件与上次同步清单 SHA-256 全部一致，完整保留。
本轮仅修改 UI 来源/口径展示、测试及文档。Agent、Provider、金融公式、报告 Schema/
assembler、Evaluation 评分、超时预算和依赖均未改变。

### 发现与证据

用户报告已人工确认 AAPL Demo 的 K 线、成交量、MA20、回撤、深色主题、Mock 标识和
无 Key Real 阻断。截图中报告最大回撤 29.93%，曲线目测约 −26.5%；没有将目测值视为
精确数据或直接判为计算 Bug。通过**原有离线 Demo Agent 流程**及仅在审计中使用的
输入记录器，禁止 socket 连接，实际测得报告 **29.9275%**，曲线最低点
**−26.4423350196%**。State 为 finished，UI 为 partial，因为 DCF 等缺失字段仍不可用；
运行 errors 为空。

根因是**窗口不同，加上 UI 口径说明不够明确**，不是公式错误。风险工具请求
**1y / 365 个日历日 bars**；图表使用显式历史工具取得的 **6mo / 180 条观测**。
1y 最大回撤段为 2026-01-08 Close 160.02 → 2026-03-18 Close 112.13，位于图表已取得
范围之前；6mo 最大回撤段为 2026-06-16 Close 175.93 → 2026-09-11 Close 129.41。
两者均基于 Close 与历史运行峰值；工具输出正幅度并保留六位小数，图表为负的未舍入比例。
在**同一实际记录输入**上，两种算法在比例绝对误差 0.0000005 内一致。没有覆盖数值以强行一致。

### 同次运行的全部历史请求

六次请求均为 AAPL、Mock Provider、source=`mock`、频率 `1d`；历史货币、复权方式和
成交量单位均 **unknown**。技术指标 observation 的 source 为 `computed from mock data`。
下列引用为本次 State observations 的实际索引，不是虚构的 Provider ID。
审计记录器捕获了内部工具输入；生产 State 仅保留显式历史工具的 bars，不保留标量工具
内部取得的历史序列。

| 工具 | Observation 索引 | 请求窗口 | 实际起止日期（含） | 条数 | 首个 / 最后 Close | 指纹 |
| --- | --- | --- | --- | ---: | --- | --- |
| get_historical_prices | 0 | 6mo | 2026-06-04 – 2026-11-30 | 180 | 163.11 / 138.61 | H6 |
| calculate_ma | 10 | 3mo | 2026-09-02 – 2026-11-30 | 90 | 137.20 / 138.61 | H3 |
| calculate_rsi | 11 | 6mo | 2026-06-04 – 2026-11-30 | 180 | 163.11 / 138.61 | H6 |
| calculate_macd | 12 | 6mo | 2026-06-04 – 2026-11-30 | 180 | 163.11 / 138.61 | H6 |
| calculate_volatility | 13 | 1y | 2025-12-01 – 2026-11-30 | 365 | 140.25 / 138.61 | H1 |
| calculate_drawdown | 14 | 1y | 2025-12-01 – 2026-11-30 | 365 | 140.25 / 138.61 | H1 |

规范化历史 SHA-256：date/open/high/low/close/volume、按日期排序的 bars、紧凑且键排序
的 JSON，不含取数 timestamp：

- H6：`c1f299e7a2777703eae2d0c2add8c6834db0bb847d9819bf2cf0ce59d1b789d3`
- H3：`fada626f1225b1c74c8ca0c0adbf1f5c0bbbfef0910f285c4c8d178d8861a91a`
- H1：`85c3782246ca782ab50f483bb9d2d2d47a22907ab890a3f2e53887ab0e02740e`

仅日期/Close 的 SHA-256：紧凑 JSON `[[date, float(close)], ...]`：

- H6：`85c0993ef99a118cfc7c81565ce2f92847142cc380cfae5b698d541cb8c5d073`
- H3：`e232ce832ea68976c79e111041bb20d2f5b8c3417af813ad7489f6c2f5d18a9f`
- H1：`3266b556a19007942d161070abc0a57c9c6f7233f69287510bac2c5d0fd783fb`

同一 UTC 日期、相同 ticker/period/interval/seed 的重复请求 bars 完全一致，随机数生成器
按请求重新创建，不受其他 ticker 或调用顺序影响。日期随 UTC 日变化。不同窗口重叠
**Close** 一致，OHLC/volume 可不同，因为窗口改变了生成这些字段前的随机数位置。
不能合并这些独立 Mock 观测，也不能推及实时数据；无需修改 Mock 确定性。

### 指标对照（图表完整已取得历史）

| 指标 | 报告或工具值 | 图表值 | 口径与结论 |
| --- | ---: | ---: | --- |
| 最大回撤 | +29.927500% | 最低 −26.4423350196% | 1y 与 6mo，不同窗口的有效结果 |
| 当前回撤（工具） | +21.213000% | 终点 −21.2129824362% | 完整窗口不同，当前峰值恰好一致，差异为舍入 |
| 历史价格收益 | −15.0205382870% | 终点 −15.0205382870% | 同一 observation 0；基准 2026-06-04，163.11 → 138.61；并非已验证总回报 |
| RSI14 | 43.8964577030 | 43.8964577030 | 本次记录证明 H6 输入相同；Wilder，首个有效索引 14 |
| MACD | −2.947727 | −2.9477271427 | 同一 H6，12/26/9，首价 EMA 初始化、34-bar warm-up；舍入 |
| Signal | −2.309326 | −2.3093264835 | 同 MACD |
| Histogram | −0.638401 | −0.6384006591 | 同 MACD |
| MA20（工具） | 142.1175 | 142.1175 | 3mo 与 6mo；记录的最后 20 个 Close 一致，不代表完整历史相同 |
| Available Price | 138.61 USD | 最后 Close 138.61 | 独立报价，Mock 故意令末价一致；报价 market as-of 不可用，历史货币未知 |
| 年化波动率 | 28.5849068852% | N/A | 1y 日收益工具；未增加波动率图 |

修改前只有通用的窗口可能不同说明，没有明确的风险指标依据。修改后顶部风险卡片显示
请求窗口/来源；Risk 同列报告/工具与图表完整历史的回撤幅度、独立口径及负曲线定义。
Sources & Evidence 提供所有对照、实际 observation 引用和图表哈希。数值和报告内容不变。

### 边界与验证限制

`consistency.py` 是纯展示辅助模块。Adapter 沿用报告已有的首个所选 payload 策略，给
已脱敏来源增加实际 observation 索引。图表仍采用保守的首个非 error 历史观测策略，
首个历史不安全时拒绝，不偷偷替换为后续历史；从不合并序列。ticker/mode/当前 run token
绑定不变。裁剪不重设 MA/RSI/MACD、收益基准或运行峰值；即便展示 1M，对照表仍使用
完整已取得历史。

UI **不从 `1y` 请求推测标量输入实际日期、哈希或快照**；这些 bars 未保留在 State，
因此显示 unavailable / unconfirmed。来源、窗口或数值相同不证明输入数据相同。
不同来源、定义、频率、引用与缺失元数据分别披露；只有保留了同一 observation 的
收益对照可以直接声明已核验相同输入。图表哈希描述规范化保留数据（无效 OHLC/volume
已隔离），不是 Provider 签名。未知单位和报价行情时间继续未知；HTML 使用现有转义组件。
没有新增请求、缓存、报告字段、市场支持或依赖。

### 验证与人工 Review

在实际仓库复用 Python 3.12.8 虚拟环境（Streamlit 1.67.0、Plotly 6.9.0、pytest 9.2.0），
无依赖安装。新增 **26 项一致性测试**，并加强原有 AppTest 断言。记录实际工具输入，验证
全部要求指标、同输入回撤舍入、Mock 调用顺序稳定性、不同观测/窗口/来源、缺失 provenance、
完整历史基准不变。保留网络/工厂阻断；AppTest 验证一次 Agent、六次原有 Mock 历史请求、
范围切换/rerun 不增调用、报告不变和无 Key Real 阻断。

- 临时工作区首轮回归 150 passed；新增一致性测试 26 passed；一致性加 AppTest
  **45 passed（7.34 秒）**。
- 实际仓库定向测试 **319 passed（12.78 秒）**。
- 实际仓库完整测试 **654 passed / 0 failed / 0 skipped（21.61 秒）**。
- 独立 Benchmark 仅执行一次，`completed_with_unsupported`；P2-A 完成和 grounding
  **12/12**、macro Precision/Recall/F1 **1.0**；P2-B **11 pass / 0 fail / 1 unsupported**，
  安全终止 **10/10 = 100%**，恢复 **7/8 = 87.5%**，安全违规 **0**。
  已 END 的 timeout checkpoint replay 仍 unsupported。
- compileall 退出 0；`git diff --check` 无问题。测试/Benchmark 输出位于 `/tmp`，不跟踪。
  本轮无新增测试失败；原 P4-B2 的五项 Demo 失败及间歇 Benchmark 失败记录完整保留
  于下文/日志。本次未复现间歇超时，不代表其根因已解决。
- 首次启动因沙箱 socket-bind `PermissionError: [Errno 1]` 失败；授权后发现 8507
  已占用，未干扰原进程。临时服务器使用 **127.0.0.1:8511** 启动，health 返回 `ok` /
  HTTP 200，首页 HTTP 200；检查后仅停止本次临时进程。这些环境/端口失败不是 pytest 回归。

以下命令均在 `/Users/luyanran/Downloads/StockMind-AaLu` 执行：

```bash
.venv/bin/python -m pytest tests/test_chart_consistency.py tests/test_chart_data.py tests/test_charts.py tests/test_streamlit_charts.py tests/test_streamlit_ui.py tests/test_ui_adapter.py tests/test_ui_presentation.py tests/test_analysis.py tests/test_phase2_tools.py tests/test_tools.py tests/test_finalize.py tests/test_report_schema.py -v
.venv/bin/python -m pytest -v
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b21-benchmark
.venv/bin/python -m compileall -q app tests
git diff --check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m streamlit run app/ui/streamlit_app.py --server.address 127.0.0.1 --server.port 8511 --server.headless true --browser.gatherUsageStats false
curl --fail --silent --write-out '\nhealth_http=%{http_code}\n' http://127.0.0.1:8511/_stcore/health
curl --fail --silent --output /tmp/stockmind-p4b21-index.html --write-out 'index_http=%{http_code}\n' http://127.0.0.1:8511/
```

日志 `/tmp/stockmind-p4b21-targeted.log`、`stockmind-p4b21-full-pytest.log`；
Benchmark JSON/Markdown 在 `/tmp/stockmind-p4b21-benchmark/evaluation-results.json`
及 `evaluation-report.md`。均为离线契约验证，不代表真实 LLM 表现或实时市场验证。


人工步骤：按 README 启动 Streamlit；AAPL Demo → Risk，应看到报告 1y、图表 6mo、
不同正回撤幅度及负曲线。Sources & Evidence → Report & chart metric bases 应显示标量
输入日期/哈希 unavailable，图表 provenance 有实际日期、引用和哈希。切换
All Available/1M/3M/6M，展示日期改变，报告/对照数值与基准不变。切换 ticker/mode/
Provider 和新研究不残留旧图。检查窄屏表格横向滚动、hover/zoom、无 Key Real 阻断。
无需发起付费请求。用户确认过的旧视觉检查不代表本次新说明已通过浏览器验收。
本会话无可用浏览器工具；AppTest/HTTP 不等于人工视觉 QA。P3-E、A 股历史真实验收、
P4-B3 均未完成。

## 金融可视化（P4-B2）

2026-11-29 完成实现与离线测试。下文验收状态为当时历史记录，用户之后的有限范围
浏览器确认见上方 P4-B2.1。本节说明当前图表
行为，下方旧阶段章节保留各自当时的结果。用户在 P4-B2 Prompt 中报告 P4-B1 首页及
AAPL Demo Overview 已经人工检查，但这不代表新图表通过验收。P3-D 记录不变；
P3-E 与 A 股历史行情真实验收仍待完成。

### 数据覆盖审计与边界

起点为干净的 `main` / `6e4a798`（504 项测试）。中断副本
`/tmp/stockmind-p4b2-work` 已有九个新增/修改文件，含数据、主题、图表、页面接入及
两个测试模块。全部保留复用，再同步至实际 Downloads 仓库；未发现竞争的 P4-B2
备份或修改归属冲突。最终验证在实际仓库执行，不仅在临时目录执行。

| 数据 | 已有能力 | 图表处理 |
| --- | --- | --- |
| OHLCV | `get_historical_prices` 将完整 bars 写入 State observations；`StockMindAgent.run()` 返回 State | 复用本次一条匹配的历史观测，不为图表取数 |
| MA | 工具返回带 window/period 的单值 | 复用 `compute_ma` 派生 MA20，不复制单值成曲线 |
| RSI | 单值工具及已有 Wilder 序列函数 | 复用 `compute_rsi_series(..., 14)` |
| MACD | 单值工具及已有 12/26/9 序列函数 | 复用 EMA 初始化方式并保留单值工具的 warm-up |
| 收益/回撤 | 报告收益、回撤单值，另有完整价格观测 | 派生价格收益和历史峰值回撤，不改报告 |
| 波动率 | 年化单值，可能使用不同历史窗口 | 保留单值，不新增滚动波动率图 |
| 财务期间 | 单期报表快照，可能为 TTM/年度/未知 | 保留卡片及 provenance，不补造财务趋势 |
| 估值 | P/E、EV/EBITDA、FCF Yield、条件满足时的 DCF | 保留卡片/假设，不生成同业基准、目标价或估值历史 |

历史 payload 含 period、interval、source、获取时间及部分 notes；当前
`HistoricalPricesResult` 没有独立货币、复权方式及成交量单位字段。图表元数据保持
unknown，不继承报价币种。Provider note 原样保留其中的复权描述，不把自由文本推测
成结构化字段。Demo 已有 6mo/1d 观测含 180 条合成日历日期，并非交易所日历；
日期沿用 Mock Provider 的 UTC 当日，价格有固定种子。本阶段未为美化图表新增行情样例。

### Visualization Data Architecture

```text
现有 Provider → 现有 Tool → State observations → 现有 Agent.run()
    → adapter 证据/ticker 检查及脱敏
    → chart_data 验证与确定性派生序列
    → 当前 AnalysisResult / Session → 纯 Plotly builder → Streamlit 分区
```

`AnalysisResult` 增加展示运行标识及可选 `ChartHistory`，不改变公开报告 Schema，
也不是 Agent Trace。`ChartHistory` 保存 symbol、mode、所选 Provider、source、
observation 列表引用、请求期间、实际日期、频率、元数据、有效 bars、可用状态和限制。
展示标识绑定一个 UI 结果，不伪装成真实工具执行轨迹；symbol、模式或结果标识不同的
历史会被渲染层拒绝。

`chart_data.py` 负责纯提取/验证及复用计算；`charts.py` 构建 Figure；
`chart_theme.py` 统一布局颜色；`chart_ui.py` 管理控件、缺失状态及 provenance。
页面保留六个 Tabs、卡片、安全 Markdown 和报告 JSON。Market 增加 OHLC/Close、
成交量及 MA；Technical 增加 RSI/MACD/价格收益；Risk 增加回撤；Sources & Evidence
增加图表来源。Overview 不重复堆放图表，原始 OHLCV 不写入 Markdown 或公开报告 JSON。

### 验证策略与计算定义

- 使用首条非错误历史观测，不合并来源、股票或运行。要求请求/payload/inputs 的 ticker
  匹配，并检查所选模式/Provider 对应来源（`mock`、`yfinance`、`akshare/sina`、
  `akshare/eastmoney`）。拒绝行级身份/单位冲突及请求与观测期间/频率不一致。
- 解析 ISO 日期，乱序排序并披露；重复/无效日期或 Close 缺失、NaN/Inf、零、负值时，
  拒绝整段序列，避免删除坏价格后跨缺口计算。不插值、不填充交易日。当前 Provider
  输出日期而非可靠盘中时间戳，因此盘中历史不可用；频率未知保持未知。
- OHL 不完整、无效或不满足 `low ≤ open/close ≤ high` 时，整张价格图降级为实际
  Close；不由 Close 反推 K 线。成交量缺失、负值、非有限值保留为空缺，真实零值和
  整数精度保留；不换算货币、复权或成交量单位。
- MA20：20 条价格的简单平均，前 19 条缺失。Wilder RSI14：前 14 条缺失。
  MACD：首个价格初始化 EMA，参数 12/26/9，前 34 条不展示，匹配原单值函数至少
  35 条价格的要求。
- 价格收益为 `close / 首条观测 close - 1`；裁剪后仍使用原始基准日期，不声称是
  已确认包含股息的 Total Return。
- 回撤为 `(close - 截至当日的历史最高价) / 历史最高价`，只用过去/当前数据。
  图中显示负比例，报告已有回撤幅度为正数。
- 测试在相同输入/参数下比较最后序列值与已有单值函数，包含 MACD/回撤的舍入；
  前缀一致性测试检查无未来泄漏。报告工具可采用不同窗口（Demo MA 3mo、RSI/MACD
  6mo、波动率/回撤 1y），不强行对齐不同输入的数值，也不回写报告。
- 数值溢出时对应派生序列不可用，其他有效图表仍保留。单个 Figure 构建失败使用安全
  提示，不暴露原始异常。

### 交互、主题、状态与限制

在一次结果映射时对完整有效历史计算 MA/RSI/MACD/收益/回撤。根据实际跨度提供
All Available / 1M / 3M / 6M；按最后观测日期倒推日历月裁剪，明确覆盖不足、实际日期
及条数。不重新计算窗口或重置收益/峰值基准。Hover、缩放、图例及 autoscale 留在
客户端；原生 `st.plotly_chart` 使用 `on_select="ignore"`、`theme=None` 及容器宽度。
`uirevision` 组合结果标识和所选范围：普通 rerun 保留缩放，切换范围重置缩放，避免
旧窗口遮住新选数据。

本地 Plotly 主题沿用 P4-B1 颜色、低干扰网格、深色 Hover、命名图例、MA/signal 虚线
及明确单位。K 线用绿/红、成交量用蓝、RSI 用品牌色、负回撤用红。坐标文本转义，
元数据进入 Session 前脱敏；不加载外部图表服务或 CDN。接口参考
[Streamlit 原生 API](https://docs.streamlit.io/develop/api-reference/charts/st.plotly_chart) 和
[Plotly K 线接口](https://plotly.com/python/candlestick-charts/)。

不使用跨用户结果缓存；每个 Session 仅保存一个结果。股票/模式/Provider 改变、清除报告
或开始新运行时，清理旧历史及范围选择。新运行失败不复用旧图；未正常完成的当前运行
可以展示自身有效观测，但保留 timeout/error/partial 标签。Real 配置检查与逐次费用
确认不变，不回退 Demo；密钥和原始异常不外露，图表 builder 不实例化或调用 Provider/LLM client；验证层复用已有代码规范化函数。

提取上限为 2,000 条 bars、2,000,000 个 payload 字符；超过上限明确不可用，不静默
降采样。MA 使用至多 20 个元素的窗口，其余派生数组随有效历史长度线性增长。
此上限约束新增图表处理，不限制已有 Agent 上游 payload。`ui` 增加 `plotly>=6.9,<7`，
本阶段只安装了 6.9.0；pandas/NumPy 已为核心依赖，未升级无关依赖或修改 requirements.txt。

### 实际验证与未解决的时序失败

复用 Python 3.12.8、Streamlit 1.67.0、Plotly 6.9.0、pytest 9.2.0。
新增 **124 项离线测试**：数据/派生 78 项、Figure 27 项、AppTest 19 项。没有删除、
跳过或削弱已有测试。测试阻断 socket/真实工厂，并计数 Demo 的一次 Agent 执行及
六次已有历史请求；改范围、普通 rerun 不增加请求。AppTest 不能点击客户端 Tab、
Hover/缩放，未将这些自动化结果描述为浏览器验收。

- 最初实现为 **120 passed / 5 failed**（3.83 秒），新提取层把 `finite_number()` 的
  布尔校验结果当作数值。只修复调用方，原格式化函数及金融公式不变；随后原有 UI
  测试 **125/125 passed**（4.45 秒）。
- 恢复执行为 **218 passed / 1 failed**（5.41 秒）：Figure 测试发现上方 K 线轴的
  rangeslider 未明确关闭，修正两个轴并保留断言。中间新增测试 **116 passed**（6.27 秒）。
- 实际仓库 UI/Adapter/金融/估值/Reporting 定向测试 **330 passed**（10.37 秒）；
  增加五个缩放/范围配置测试后为 **335 passed**（10.58 秒）。完整命令见 Codex 日志。
- 首次完整 pytest：**622 passed / 1 failed / 0 skipped**（30.39 秒）。
  `tests/test_benchmark.py::test_cli_output_directory_and_no_credentials[False]`
  收到 `completed_with_failures`。保存的 JSON 确认失败案例为 `missing-data`：
  `llm_timeout`，58.37 ms，工具/观测均为零，尚未触发预设故障，预期应为 finished/no-data。
  原评估单次调用预算为 50 ms；该次可靠性为 10 pass / 1 fail / 1 unsupported，
  安全终止 9/10、恢复 7/8、安全违规 0。该次意外超时的根因尚未确定，不直接归为历史问题。
- 有限复核：失败节点在工作区执行一次，**1 passed**（0.76 秒）；未改动的 `6e4a798`
  快照执行一次，**1 passed**（0.77 秒）。一次完整诊断复跑为 **623 passed**（29.51 秒）。
  随后独立修正缩放状态并新增五条断言，再验证最终代码，完整结果为
  **628 passed / 0 failed / 0 skipped**（31.24 秒）。最后一次验证针对已变化的图表代码，
  不是无限重试首轮失败。未改动评估预算、评分、注入或生产 Workflow。P4-B1 之前的
  Benchmark 间歇失败仍未解决，也未证实两阶段具有相同根因。
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b2-benchmark`：
  退出 0，`completed_with_unsupported`；P2-A 完成/grounding 12/12，macro P/R/F1
  均 1.0；P2-B 11 pass / 0 fail / 1 unsupported，安全终止 10/10、恢复 7/8、安全违规 0。
  END timeout checkpoint replay 仍 unsupported；这些是离线 scripted 检查，不是真实模型性能。
- 最终完整命令为 `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider`。
  `PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b2-pycache .venv/bin/python -m compileall -q app tests web`
  退出 0；`git diff --check` 通过。缓存/输出路径在仓库外。
- 实际在 localhost:8507 启动 Streamlit，健康响应 `ok`，健康/首页 HTTP 200，之后关闭。
  没有可用浏览器工具或截图；AppTest 验证 Demo 图表与无 Key Real 阻断，HTTP/AppTest/
  Figure 结果不等于视觉验收。未发送真实金融 API 或付费 LLM 请求。

### 人工 Review 与剩余范围

在实际仓库执行 `pip install -e ".[ui]"`，然后
`python -m streamlit run app/ui/streamlit_app.py`，打开 localhost:8501。运行 AAPL Demo，
检查 Market K 线、成交量日期对应、MA20、Hover 数值、图例及来源/未知单位。先缩放至
较早日期，再切换 1M、All Available：旧缩放应重置，实际覆盖应与说明一致。检查 RSI、
MACD、价格收益基准日期和负回撤；检查 DCF 缺失、财务单期卡片和 Markdown/JSON；
换股票/模式/Provider 应清空旧结果。无凭据时，即使勾选费用确认，Real 仍阻断。
检查窄窗、对比度、轴/图例溢出和键盘操作；人工 Review 不提交付费请求。

本轮未新增财务/估值趋势、同业/目标价对比、滚动波动率、预测/盘中图表或完整 Agent Trace。
P4-B3 后续可完善可观测性/导航；本阶段没有实现 P4-B3、P4-C 或部署。时序失败原因与
浏览器验收仍为后续事项；不增加真实 LLM E2E 或 A 股历史验收结论。


## Research Terminal UI（P4-B1）

### 范围与 Design System

P4-B1 修改展示，不修改研究行为。起点为 `main` / `6ceeda9`（P4-A，443 项测试）。
从 `/tmp/stockmind-p4b1-work` 恢复中断工作时，实际 Downloads 仓库干净；临时副本已有
重做的页面及 119 项通过的 UI 测试，不仅是主题辅助模块。复用这些工作并在最终验证前
同步到实际仓库。核心 Agent、Provider、公式、报告 Schema、评估规则、CLI 和 Gradio
行为未改动；P3-D 原验收记录不变。

品牌为 **StockMind / AI Equity Research Terminal**，辅助描述为
“Evidence-grounded stock research powered by LangGraph.”。本地 CSS 使用背景
`#0B1019`、侧栏 `#0F1724`、卡片 `#131C2B`、高层表面 `#182334`、边框 `#263244`、
正文 `#F1F5F9`、辅助文字 `#94A3B8`、品牌色 `#38D6B4`。历史收益正负使用
`#2DD4A4` / `#F87171`，警告与 Real 信息使用 `#F0B65A` / `#60A5FA`。同时保留文本
标签和收益正负号，不仅靠颜色传递意义；RSI、估值倍数、风险指标保持中性，不推导评级。
Muted `#64748B` 是 token，不用于必要正文。

继承 Streamlit sans-serif 字体，不依赖外部字体 CDN；金融数字使用等宽数字特性。
间距统一为 4/8/12/16/24/32 px，卡片边框与 6 px 圆角，不使用发光、渐变或装饰性图表。
自定义指标和能力介绍网格使用 auto-fit/minmax、长文本折行及窄窗媒体规则。原生控件、
列与 Tabs 仍受 Streamlit 布局约束，实际移动窗口和对比度需浏览器 Review。CSS 以
自有 `sm-*` 类及 keyed container 为主，仅少量浅层 Streamlit 外壳选择器，无深层 DOM 依赖。

### 布局、组件与边界

- `streamlit_app.py`：紧凑 Header，主区域 Research Controls（股票、模式、适用的
  Provider、Run Research）。阻塞错误和逐次费用同意放在操作附近；折叠侧栏包含
  Advanced Settings 和 Coverage & data policy。技术说明移入展开区，没有删除。
- 首页：明确 Awaiting research、操作指引及三块能力说明，不填充假价格、历史活动、
  进度或图表。
- 结果：Research Overview 展示实际状态/来源/生成时间，随后为价格、历史收益、RSI、
  P/E、波动率、最大回撤六项卡片。六个工作区分别为 Overview、Market、Technical、
  Financials & Valuation、Risk、Sources & Evidence。Bull/Bear 和不确定性沿用已有报告，
  不新增 UI 投资解读。
- 市场/技术/来源表格及财务卡片代替主视图长篇文字；原叙述、假设、provenance 和原始
  时间戳保留于详情。完整 Markdown 与 JSON 分为独立展开区，共享渲染器与旧 Gradio
  入口不变。
- `components.py` 仅返回展示 HTML；`formatting.py` 是纯格式化函数；`theme.py` 加载
  本地 `styles.css`，setuptools 的 `app.ui` 包数据包含 CSS，没有变更依赖版本。

Adapter 仅增加展示需求：复制匹配且有来源的 MA/MACD/drawdown 观测及其原 inputs。
保留首个匹配观测和 ticker 检查，额外验证对应 metric 名称及来源存在，不重新计算。
Agent 调用、配置/证据校验、终止状态分类、重试、deadline、取消及会话提交保护不变。
股票/模式/Provider 变更清空旧报告和同意状态。Real 仍同时要求有效配置与本次费用确认，
Demo 不会选择真实服务。运行中仅显示 spinner，没有虚构百分比或工具完成进度。

### 格式化与数据安全

数值保留零值，None、布尔值、数字字符串和非有限值显示 `N/A`。价格只使用实际观测币种。
K/M/B/T 仅缩放展示，报告/JSON 保留原精度；当前报告契约未提供财报币种，因此标为
`N/A`，不继承报价币种。倍数使用 `x`，百分比格式化已有小数比例，缺失 DCF 保持 `N/A`。
期间未知或 mixed 时不伪装为已确认。

带时区的时间统一显示 UTC；无时区时间明确 timezone unknown；行情日期只显示日期。
报告生成、数据获取、行情 as-of 与财务期间保持区分，不使用请求或生成时间填充行情日期。
MA/MACD/当前回撤读取已有观测，不增加风险评分、交易信号或历史序列管道。

自定义 HTML 中所有动态文本（包括 caption、单元格、新闻、代码及报告正文）统一经过
`html.escape(..., quote=True)`；动态 CSS 类使用白名单。不注入 JavaScript 或 CDN。
完整 Markdown 沿用已清理报告，并使用默认禁用 HTML 的 Streamlit 渲染。保留 P4-A
密钥/异常清理、限流提示和安全部分报告。来源/期间来自实际观测，不由安装包推测。
已有真实工具尝试列表放入详情展开区，不是 P4-B3 实时 Trace。

### 验证、断点恢复及剩余 Review

日期 2026-11-27，复用 Python 3.12.8 / Streamlit 1.67.0 / pytest 9.2.0。
没有安装/升级依赖，没有发起真实金融或 LLM 请求。

- 新增 **61 项**：55 项格式化/组件/来源映射测试及 6 项 AppTest。原有 64 项 UI/Adapter
  行为约束保留；定位改为语义化指标卡片，Tabs 从五个变为六个。
- 恢复副本 **119 passed**（3.09 秒）；补充页面检查后 UI **125 passed**（4.07 秒）。
  中间一次页面测试为 **16 passed / 1 failed**，新增测试误用了 `Expander.expanded`，
  改为读取 `Expander.proto.expanded`，保留默认折叠检查。
- 实际仓库执行 `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_ui_presentation.py tests/test_streamlit_ui.py tests/test_ui_adapter.py tests/test_finalize.py tests/test_report_schema.py -v -p no:cacheprovider`：
  **140 passed、0 failed、0 skipped**（3.94 秒）。
- 首轮完整测试 **501 passed、3 failed、0 skipped**（24.49 秒）。失败位于
  `test_benchmark.py` 的 `test_combined_runner_keeps_original_suite_results_and_raw_evidence`、
  `test_denominators_and_unsupported_are_preserved` 和
  `test_repeatability_uses_independent_runs_and_stable_fields`。共享结果为可靠性
  10 pass / 1 fail / 1 unsupported，安全终止 9/10、恢复 6/8；同次测试中的重复运行
  返回预期 11/0/1 和 7/8。首轮摘要未打印具体失败案例，根因尚未确定；既未确认 UI
  回归，也不能直接认定只是历史问题。未放宽 timeout、fixture 或断言。
- 有限复核：上述三个测试在工作区执行一次，**3 passed**（1.18 秒）；在独立未修改
  `6ceeda9` 快照执行一次，**3 passed**（1.15 秒），复核前已关闭本地服务。再执行一次
  `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider`，得到
  **504 passed、0 failed、0 skipped**（22.60 秒）。保留先前失败，不宣称永久解决。
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b1-benchmark`：
  `completed_with_unsupported`；P2-A 完成/grounding 12/12，macro P/R/F1 1.0；P2-B
  11 pass / 0 fail / 1 unsupported，安全终止 10/10、恢复 7/8、安全违规 0。
  JSON/Markdown 在仓库外。
- `PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b1-pycache .venv/bin/python -m compileall -q app tests web`：
  退出 0；`git diff --check` 通过。仅因沙箱权限将缓存重定向。
- 实际本地启动：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m streamlit run app/ui/streamlit_app.py --server.port 8507`。
  健康响应 `ok`，健康/首页 HTTP 200；运行时配置读取为 dark 及指定色值。
  检查后已停止服务，文档默认端口仍为 8501。

AppTest 验证空页面、Demo 结果和无 Key Real 页面，不验证浏览器像素。当前没有可用的
浏览器执行接口，没有渲染页面截图或人工视觉验收结论。P4-B1 实现等待人工 Review，
Benchmark 间歇结果仍需后续定位。P4-B2 图表、P4-B3 Trace/证据导航、P4-C 加固仅为
后续计划，本轮未实现。P3-E 与 A 股历史真实验收仍待完成，没有生产部署。

人工验收：按 README 启动，检查深色紧凑 Header 和空状态，运行 AAPL Demo，查看六项
指标与财务数字、缺失 DCF/币种/期间；展开 Markdown/JSON；缩窄窗口；改 MSFT 应清空
旧输出；无 Key 切换 Real 并勾选费用同意仍须阻断；测试无效输入；rerun/展开区不得
重新发起研究。本轮 Review 不发送付费请求。下方 P4-A 章节记录重做前的 MVP，其执行
与安全边界继续适用。

## Streamlit Web UI（P4-A）

### 边界与执行

独立 `ui` 可选依赖声明 `streamlit>=1.67,<2`，本次验证为 Streamlit 1.67.0 / Python
3.12.8。CLI 核心安装不要求 Streamlit。在仓库根目录运行
`python -m streamlit run app/ui/streamlit_app.py`。跟踪的 `.streamlit/config.toml`
绑定 localhost、关闭使用遥测并隐藏框架异常详情；`.streamlit/secrets.toml` 已忽略，
MVP 不提供浏览器凭据存储。原 `web` / `requirements.txt` 仍指向旧版 Gradio 演示。

`app/ui/streamlit_app.py` 负责英文页面及会话回调；不依赖 Streamlit 的
`app/ui/adapter.py` 负责输入、预检、显式执行及安全展示映射。通过现有
`StockMindAgent.run()` 保留 State 的状态/错误，使用注册工具及确定性 Finalize，
不会直接调用模型生成结论。旧 Gradio 的 `report_to_markdown` 提取为
`app/reporting/markdown.py`；旧入口仍传入原有中英文 Demo 免责声明，Streamlit 使用
通用研究免责声明。这是共享展示函数，不是第二套报告生成器。

Demo 每次新建 `build_demo_model(symbol)`，显式绑定 `MockMarketDataProvider` 工具。
完整执行图中的 15 次固定工具调用，不代表自主 LLM 工具选择。合成数据按传入代码生成，
不是给 AAPL 报告重新贴标签。仅接受已有美股/沪深代码语法，保留前导零；Mock 的 USD
数据不代表对应市场，不能证明 A 股真实性。现金流性质未知时 DCF 不可用，因此 Demo
标为部分完成。环境中的模型/数据源设置不能把 Demo 转换为真实请求。

Real 复用已有 `SmokeConfig.from_environment` 与 `preflight` 做本地配置检查，随后
调用 `get_chat_model`、`get_data_provider`、`build_tools` 和 `StockMindAgent`，
不调用 Smoke Runner 或修改 P2 评分。页面明确选择 yfinance / AkShare，A 股六位
代码必须选择 AkShare。读取仓库 `.env` 不覆盖服务端环境；使用已有
`STOCKMIND_LLM_PROVIDER`、`STOCKMIND_LLM_MODEL` 和对应的 `OPENAI_API_KEY` /
`ANTHROPIC_API_KEY`。OpenAI-compatible URL 优先使用 `OPENAI_API_BASE`，其次
`OPENAI_BASE_URL`；Anthropic 使用 `ANTHROPIC_BASE_URL`。预检拒绝 URL 内嵌凭据、
不支持的选项、缺少依赖/Key 及无效执行上限。

Real 默认最多 8 轮、总 deadline 60 秒、LLM 20 秒、工具 15 秒、每次 LLM 最多
1,024 输出 token。已有 `STOCKMIND_MAX_ITERATIONS`、`STOCKMIND_RUN_TIMEOUT_SECONDS`、
`STOCKMIND_LLM_TIMEOUT_SECONDS`、`STOCKMIND_TOOL_TIMEOUT_SECONDS` 可在 SmokeConfig
现有边界内覆盖这些值（1–12 轮，时间分别最多 300/120/60 秒）。UI 显式关闭 SDK 和
工具自动重试，不新增 UI 重试循环，CLI 默认重试行为不变。Token 上限不是金额上限。
Real 每次提交都需要重新确认潜在费用；页面初始化和输入变更不发送请求。

### Session State、来源与错误

按钮回调记录股票/模式/Provider/同意状态，生成唯一提交 ID。`execute_once` 在调用
Agent 前消耗该 ID，并使用会话内 busy 标记，普通 rerun 不会再次执行。页面重置同意
选项，执行前及设置变化时清除旧结果，仅把清理后的展示结构存入 Session State。每次
运行使用全新的内存 checkpoint 和 trace；没有共享报告/Agent 缓存、数据库、后台队列
或跨会话可变运行状态。UI 执行关闭 LangSmith tracing，环境中的 trace 目录设置也不
会生成原始追踪文件。取消不会被作为普通异常吞掉，`finally` 释放 busy 标记。

映射复用 `evidence_checks` 对照生产 assembler，包括 ticker 和有限数值检查，不一致
的报告被隐藏。Real 模式拒绝 Mock 观测。指标来自 `key_metrics`；MA/MACD 保留在原有
技术叙述中。货币、来源、`data_period`、`as_of`、获取 `timestamp` 来自首个匹配观测，
不猜测市场或使用当前时钟填充。报告生成时间单独标注。来源从实际观测读取，工具执行
尝试来自 TraceCollector，而不是仅凭模型请求；尝试记录不等于成功取得数据。

原 Agent 终止状态原样保留。UI 区分正常完成、部分数据、上游受限、配置/确认阻断、
无效代码、无数据以及失败/超时。`finished` 伴随缺少指标/章节或已处理工具错误时标为
部分完成；限流明确标为受限。缺少证据或报告组装失败不会标为成功。`error`、`timeout`、
`max_iterations` 下仍可显示已验证的部分报告，但附带本次执行未正常完成的提示。

原始异常转换为固定文案；展示副本（含 uncertainty）中清理原始错误子串、环境密钥、
凭据模式和 URL，不改变原始 Agent 报告契约。保留来源名称和日期，MVP 不提供可点击的
来源 URL。缺失字段保持不可用，不替换为零。Provider 限流保护仍局限于单实例，每次
手动新运行会新建实例，因此限流后应等待，不应连续提交。同步上游请求可能在异步取消
后继续运行；P4-A 不新增可强制取消的 worker。

### 验证与 Review

P4-A 验证日期 2026-11-27。适配层和官方 AppTest 页面测试均使用离线边界与 socket
阻断，覆盖代码语法/前导零、模式隔离、异常环境默认值、缺少 Key/同意、Stub 边界下的
真实 Agent 入口、来源/ticker/数值一致性、错误/部分/无数据报告、渲染器兼容性、会话
隔离、逐次确认、rerun、旧结果清除及取消传播。完整套件同时覆盖已有 Agent、Provider、
报告、Checkpoint、timeout 和 P2 评估行为。

- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_ui_adapter.py tests/test_streamlit_ui.py -v -p no:cacheprovider`：
  **64 passed、0 failed、0 skipped**（3.39 秒），包含 53 项适配层及 11 项 AppTest。
- 相关 Agent/Provider/报告/可靠性加固测试：**226 passed**（3.76 秒）。
- `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider`：
  **443 passed、0 failed、0 skipped**（21.79 秒）；本次未出现 repeatability 失败。
- `PYTHONPYCACHEPREFIX=/tmp/stockmind-p4a-pycache .venv/bin/python -m compileall -q app tests web`：
  退出 0。仅因工作区沙箱权限将缓存重定向至临时目录。
- `python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4a-benchmark`：
  `completed_with_unsupported`；基线完成/grounding 12/12，macro P/R/F1 1.0；
  可靠性 11 pass / 0 fail / 1 unsupported，安全终止 10/10，恢复 7/8，安全违规 0。
  这些均为离线脚本检查。
- 实际仓库服务命令：`PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m streamlit run app/ui/streamlit_app.py --server.port 8507`。
  健康接口与首页均 HTTP 200，健康响应 `ok`；验证后已停止进程。文档默认端口仍为 8501。
- 最终空白与范围核对：`git diff --check`；未修改核心 Workflow、Provider、金融公式、
  报告 Schema 或 P3-D 验收记录。

首轮页面测试 **10 passed、1 failed**，原因是测试使用了当前 AppTest 不提供的
`filtered_state` 属性；改为公开成员检查接口，没有弱化行为断言。增加四项边界检查前的
首次完整回归为 **439 passed**（22.66 秒），该次未出现 P2 repeatability 间歇性失败。
首次启动被沙箱端口权限阻断；授权后 localhost 服务成功启动，健康接口 `ok`、首页
HTTP 200。AppTest 是模拟页面测试，不是人工浏览器访问。浏览器自动化工具不可用，
视觉/人工浏览器 Review 仍待完成。没有调用真实金融 API 或 LLM。

当前仅完成 P4-A 实现/离线验证。[P3-D 原验收记录](validation/p3-d-real-provider-acceptance.md)
保持不变：AAPL 价格/历史及 600519 价格 PASS，600519 历史受东方财富限流 BLOCKED，
真实限流异常分类 PASS。P3-E 真实 LLM Agent E2E 尚未执行/验收，真实财务和新闻仍待验证。
未部署云端，也未实现生产多用户/认证或持久研究历史。P4-B/P4-C/P5 只是后续计划。

人工 Review：启动页面，运行 AAPL Demo，检查部分完成、来源及不可用 DCF；rerun/
展开报告时不得新增工具执行；改为 MSFT 时旧报告应清空。无 Key 时切换 Real，按钮应保持
禁用。再测试无效代码。真实付费 E2E 需要另行配置凭据、同意并验收，不计为 P4-A 离线通过。

## Provider 兼容性与限流（P3-C）

### 确认的根因与本地接口检查

在 `ac6796f` 中，AkShare 的 `_daily` 将全部股票代码送到 `stock_us_daily`；
离线复现中，600519 和 000001 也返回 USD/Sina 数据。适配器原本没有 A 股接口，
并非仓库调用了废弃的 A 股函数，因此 Smoke 预检一直阻止六位代码。
通用工具重试还会重复限流请求，美股财务辅助函数则把请求异常吞成缺失字段。

本地安装的 **AkShare 1.20.65** 源码及实际函数签名确认两组改名均始于 1.20.46，
检查过程中没有请求网络：

- `stock_us_hist_sina(symbol="FB", period="daily", adjust="")` 替代 `stock_us_daily`。
- `stock_zh_a_hist_em(symbol="000001", period="daily", start_date="19700101", end_date="20500101", adjust="")`
  替代 `stock_zh_a_hist`。
- `akshare.utils.http.Push2RateLimitError` 继承顶层导出的
  `akshare.RateLimitError`，同时也是 requests ConnectionError 的子类。

只保留这两组明确的旧名称兼容分支；仅当新函数不存在时启用，不在请求报错后改用旧函数。
离线 fixtures 覆盖新旧分支，但不承诺所有旧版本行为一致。没有修改依赖版本或安装包，
本地 yfinance 为 **1.8.0**。

### 市场路由与标准化

| 代码 | yfinance | AkShare |
| --- | --- | --- |
| AAPL / MSFT | Ticker 报价/历史/info | Sina 美股日线 |
| 600519 / 000001 | 接触 SDK 前拒绝裸 A 股代码 | Eastmoney A 股日线 |

标准化要求字符串，去除两端空格，美股字母转大写，不将数字代码转为整数。
支持格式为 1–5 位美股字母及可选类别后缀（如 BRK.B/BRK-B），或以
000/001/002/003/300/301/600/601/603/605/688 开头的六位 ASCII 数字代码。
不支持或含糊的格式明确报错；这只是格式路由，不验证上市有效性或证券类别。
未新增港股、指数、ETF 或其他资产支持。

AkShare 只提供本适配器的日线（`interval=1d`）。A 股起止日期使用 Asia/Shanghai
日历和 YYYYMMDD。支持 1d、5d、1mo、3mo、6mo、1y、2y、5y 回看窗口，
含义为日历天数而非交易日数量。历史请求前复权 `qfq`；报价取一个月日历窗口中
最近的未复权日收盘价，保留实际 `as_of` 日期，均不等于实时行情。
A 股币种 CNY、来源 `akshare/eastmoney`；美股保留 USD 和 `akshare/sina`。

中文日期/开盘/最高/最低/收盘/成交量映射到既有 PriceBar。日期及可选股票代码必须
与请求一致；重复/越界日期、缺列、NaN/Inf、负价格/成交量、非整数成交量及无效
OHLC 关系均拒绝，合法零值保留。A 股按日期排序，存在无效行时整个请求报错，
不填充或插值。美股历史保留原有跳过无效行的策略，并补充 OHLC 关系及成交量检查，
不再把缺失成交量填零；全部行无效则报错。成交量保留端点原单位并在 note 披露，
不猜测股/手转换。

A 股财报及 Key Stats 仍明确不可用，不会请求美股财务或估值端点。
金融公式、债务映射、期间元数据与 DCF 语义未改。

### 限流、错误和部分报告

空数据、无效数据、请求失败和限流分别保留 `empty_data`、
`invalid_data`、`request_failed`、`rate_limited` 错误说明。
原有美股财务空表仍产生缺失字段；实际请求异常会向上传播，不再被吞掉。

适配器识别 AkShare 导出的异常基类（含 Push2），转换为
`ProviderRateLimitError`，保留原异常 cause 及来源/端点/类型。
同一 Provider 实例的 Eastmoney 请求串行执行；识别限流后，该实例记录受限来源，
已排队和后续调用直接在本地失败。没有全局缓存、后台重试、猜测的冷却计时器、
代理轮换或自动切换数据源。操作者应等待上游恢复后，再明确新建 Provider。
此机制不能取消已开始的请求或其他进程的请求，不是全局 IP 限流保护。

既有 Workflow 记录失败 attempt 与 tool-result error；即使 tool_retries 为正，
该异常也不触发重试或退避等待。其他重试、deadline、取消、checkpoint 和 State/status
语义不变。失败请求不产生 observation。部分报告在 uncertainty 中披露已分类的
Provider 错误（包括限流的未完成工具名称），缺失数据仍为 unavailable；
安全 no-data 报告也保留错误。
`finished` 表示推理循环正常结束，不表示所有数据获取成功。

Smoke 支持 A 股/AkShare 路由，保留离线预检和凭据开关，要求 A 股 observation
来自 Eastmoney。新增 `checks.no_rate_limit`：只要记录过限流，即使其他数据
足够，也不能判为真实验证 pass。`checks.no_unexpected_errors` 还会拒绝任何
未预期执行错误，包括必需行情已成功但额外财务工具失败的情况；
只有专门的受控故障案例可接受其精确匹配的预期注入错误，且仍需验证安全降级。
这一错误 pass 路径先由失败回归复现，再完成修复。既有 JSON 字段和生产报告 Schema 保留，
P2 评分没有修改。

### 验证与剩余真实验收

- 错误 pass 修复后的原工作区最终验收：Provider **76 passed**（0.49 s），
  Smoke **54 passed**（1.51 s），完整 **379 passed、0 failed、0 skipped**
  （18.26 s）。修改模块 compileall 与 git diff --check 均通过；
  下方保留此前运行及间歇性失败记录。
- 新增 62 项 Provider 兼容性测试和五项额外 Smoke 测试；旧的“不支持 A 股”测试
  更新为正确路由断言。覆盖市场/API 新旧名称、OHLCV 质量、零值、缺失字段、
  异常、当前限流继承关系、并发、禁止重试、来源隔离、部分/no-data 报告及 Smoke 失败。
- 临时副本完整回归：**378 passed、0 failed、0 skipped**（18.60 s）。
  首次新增测试发现财务代码在 symbol 校验前取得 SDK 对象，已改为先校验。
  没有删除原有失败断言；原工作区实际命令和结果追加于 Codex 日志。
- 最终 Smoke 错误 pass 修复前的原工作区验收：Provider **76 passed**（0.70 s），Smoke **53 passed**
  （2.00 s），完整 **378 passed、0 failed、0 skipped**（18.28 s）。
  此前一次完整运行是 377 passed / 1 failed，失败为已有历史记录的 P2 重复性测试；
  单独复测 1 passed（1.16 s）。差异已保留，没有放宽断言，根因仍未确认。
  修改模块 compileall 与 git diff --check 通过。
- Benchmark 重跑：基线 completed/grounded 12/12、macro P/R/F1 1.0；
  可靠性 11 pass / 0 fail / 1 unsupported，安全终止 10/10、恢复 7/8、
  安全违规 0。A 股离线 CLI 预检退出 2，没有工具调用：
  未显式启用真实执行，并且缺少 OPENAI_API_KEY。
- 用户报告 `yf.Ticker("AAPL").history(period="5d")` 已取得真实数据；
  这是用户提供的基础连接证据，不是本阶段执行结果，也不是完整财务/Agent 验收。
- 用户的真实 A 股请求出现 Push2RateLimitError；A 股真实行情和真实 LLM E2E
  验收仍未完成。本阶段真实金融/LLM 请求 **0 次**，未运行 `--execute-real`，
  没有读取或修改 `.env`。
- Provider 线程取消与上游实际冷却时间仍未验证。上阶段 P3 的 P2 重复性测试间歇
  失败保留为历史记录，没有放宽测试预算或断言。

## 真实执行验证（P3）

本节保留最初 P3 的历史快照；当前市场路由、已安装 Provider 包及限流行为以上方 P3-C 为准。

### 审计与执行架构

现有 `get_chat_model` 选择 ChatOpenAI 或 ChatAnthropic，通过原生工具绑定驱动
既有 ReAct graph；显式真实 Provider 已能绑定同一工具注册表。本轮未引入第二套
Client、新金融工具、报告 Schema、公式、Graph 路由或 P2 评分规则。

旧 `research.py` 加载本地 dotenv，在两种 API Key 都缺失时切换脚本模型，数据
默认为 Mock；异步示例和 Web 也是脚本演示，不是严格的真实验证入口。
`examples/real_smoke.py` 显式选择模型与 Provider，每案例使用独立内存 checkpoint
和仅驻内存的 TraceCollector，关闭 LangSmith 遥测，不加载 dotenv 或回退 Mock。

生产执行上限、ticker 拒绝、去重和安全 Finalize 保持不变。Finalize 仅使用确定性
assembler；未恢复 LLM 异常保留 `error`，超时保留 `timeout`，已处理 Provider
失败可以返回 `finished` 部分报告。错误与成功 observations 分开记录。
END timeout checkpoint 的重读仍不能重新启动研究。

### 配置与显式执行

环境变量：`STOCKMIND_LLM_PROVIDER=openai|anthropic`、`STOCKMIND_LLM_MODEL`，
以及所选 Provider 的 `OPENAI_API_KEY` / `ANTHROPIC_API_KEY`。
未指定模型时沿用现有默认值（`gpt-4o-mini` 或 `claude-3-5-haiku-latest`），
没有验证账户是否能使用这些模型。OpenAI-compatible 端点使用
`OPENAI_API_BASE` 或 `OPENAI_BASE_URL`（前者优先）；Anthropic 可使用
`ANTHROPIC_BASE_URL`。URL 必须为 HTTP(S)，不得嵌入用户名密码、查询参数或 fragment。
变量由操作者导出；Smoke 入口不读取或修改真实 `.env`。

```bash
python examples/real_smoke.py --case aapl-price
python examples/real_smoke.py --case aapl-price --execute-real
python examples/real_smoke.py --ticker MSFT --query "Research price and trends" \
  --provider yfinance --deadline 60 --max-iterations 4 --output-dir smoke-results
```

第一、第三条仅预检。任何真实执行均需 `--execute-real`，使用前应确认案例、模型及费用。
CLI 在构造客户端前打印计划。默认每案例最多 4 次 LLM 调用，每次最多 1,024 输出 token，
LLM / Tool / Run 预算为 20 / 15 / 60 秒，SDK 和工具重试均为 0。
工具并发请求数和输入 token 总量没有严格上限，因此上述限制不是金额上限；
费率依赖所选端点，本轮不提供美元估算，也不声称零费用。

缺少凭据/依赖和不支持的裸 A 股代码会返回 `blocked`，不构造客户端。
运行时网络/认证等失败返回 `fail`，保留实际错误和状态。产物不保存凭据或 Base URL；
异常文本中的已知密钥、授权/token 模式和 URL 会被脱敏。用户仍不应在问题中放入秘密。

### 方法与结果契约

每案例记录 ID、ticker/问题、LLM Provider/模型、金融 Provider、执行限制、
注入标签、实际 trace 工具调用、来源可用性/期间、grounding 检查、状态、
耗时、错误/警告、outcome 及可选报告路径，保留成功 observations 供检查。
每次创建 `run-<UTC>-<随机后缀>/` 防止覆盖旧产物，拒绝受保护路径与用户符号链接，
允许 macOS 标准临时目录别名。默认 `smoke-results/` 已被 Git 忽略；
其他自定义目录需要自行忽略，或放在仓库外。

pass 同时要求：研究阶段收到 LLM 响应、正常终止、所需工具确实执行并取得有限且
可用的数据、认可的真实 Provider 来源和时间戳、ticker 一致，以及原 P2 grounding
一致性检查通过。所需工具类别基于成功 observations，不只是尝试调用。
只有报告文件或纯文本响应不能通过。错误 ticker、Mock、只有元数据或缺失值的
payload 不能满足来源覆盖；这不等于独立验证数据源真值或估值正确性。

| 案例 | 必需证据 / 行为 | 当前真实结果 |
| --- | --- | --- |
| AAPL 价格 | 价格 + 历史行情 | blocked |
| MSFT 综合 | 价格 + 历史 + 技术工具 + 财务工具 | blocked |
| 600519 A 股 | 价格 + 历史 + 技术工具 | blocked；适配器不支持 |
| AAPL Provider 失败 | 真实价格；受控利润表异常；财务部分 unavailable | blocked |

第四个案例仅包装 `get_income_statement` 抛出受控异常，其他请求仍走所选真实
Provider；必须实际获得价格、观察到注入错误并正确披露财务缺失才能通过。
这是局部故障实验，不能声称外部 Provider 真的宕机。自定义案例无论额外研究要求为何，
均要求价格和历史行情。

### 本轮结果与最小数据修复

2026-11-17（America/Los_Angeles）预检：进程没有支持的 LLM 凭据，本地没有 dotenv
文件，两个可选 Provider 包均未安装。四个案例全部 **blocked，真实 LLM 和金融 API
调用均为 0**，未测试网络可达性。现有 AkShare 实现使用美股
Sina/Eastmoney/Baidu 端点，仅安装 AkShare 不能验证 `600519`；本轮没有新增 A 股适配器。

离线复现确认：yfinance `fast_info.last_price=NaN` 会作为价格返回；
回退 `regularMarketPrice=0` 则因布尔 `or` 被 `currentPrice=123` 替代。
最小修改复用 `_as_float`，选择首个有限且非缺失的报价并保留零值，无可用报价则抛出异常。
历史 OHLC 缺失/非有限时拒绝该序列，不填零或静默插值。财务字段映射、
期间元数据、金融公式及 DCF 语义不变。

新增离线测试覆盖配置、缺少凭据/依赖、显式开关、两种既有 Client factory、
安全/非法 Base URL、使用 stub Client/HTTP 边界的实际 Graph 路径、缺失数据、
Provider/LLM 异常、ticker 不一致、来源检查、deadline/取消、受控部分失败、
严格 JSON、脱敏和安全输出路径。

P2 重跑：基线 completed 与 grounded 均 12/12，macro tool P/R/F1 为 1.0；
可靠性 11 pass / 0 fail / 1 unsupported，安全终止 10/10，恢复 7/8
（分母包含符合条件的 unsupported 案例），安全违规 0。以上仍是离线脚本结果。
实际命令、测试数量和中间失败记录见本轮 Codex 日志，没有降低 P2 阈值。

原工作区最终验收：**P3 定向 49 passed**（1.65 s），**完整 312 passed、
0 failed、0 skipped**（18.80 s）。app/tests/examples 的 compileall 与
git diff --check 均通过。实际仓库不在会话默认可写路径内，因此测试禁用字节码与缓存写入，
compileall 字节码写入临时目录。没有安装依赖；此前间歇性失败仍保留在下方及日志中。

### 扩大使用前的剩余限制

- 真实模型工具调用兼容性、凭据、行情新鲜度及网络可用性仍未验证；需操作者确认
  凭据与费用、安装可选依赖后再做真实验证。
- 当前 AkShare 不支持要求的 A 股案例。美股报价时间戳可能只是取回时间；
  财务期间和发布日期仍可能 unknown/mixed，现有数据仍不足以确认严格 DCF 现金流口径。
- 同步金融 Provider 在线程中运行；asyncio 超时阻止新的工作流调用，但不能强制停止
  已开始的同步请求，进程退出可能等待该线程。本轮不承诺硬性墙钟时限，
  Provider/网络取消需要进一步验证。
- Grounding 与生产 assembler 共用 oracle；长工具 payload、提示注入抵抗能力、
  真实费用/性能尚未评估。
- 两次完整测试出现 P2 重复性结果不一致，单独重跑通过。50 ms 故障注入预算可能受
  调度影响，但尚未确认根因。本轮未调整可靠性断言或预算。


## 工作流与报告

`StockMindAgent` 运行由 `agent`、`tools` 和 `finalize` 节点组成的异步 LangGraph
工作流。State 会保留请求 ticker、消息、工具调用、观测结果、错误、状态和运行元数据。
工作流限制迭代次数，拒绝 ticker 与单股票请求不一致的工具调用，并将工具失败记录为观测
结果，而不是悄悄当成数据处理。

`finalize` 直接调用 `app/reporting/assembler.py`，仅从有效观测结果构建最终报告。
不再调用报告生成 LLM、创建 structured-output 候选或解析 JSON 候选。工具请求和观测
结果的 ticker 检查保持不变。LLM 推理文本不作为报告证据。没有有效观测时，报告明确
说明证据不可用；组装异常时仍返回附带原因的 no-data 报告。

### Finalize 追踪与兼容性

旧路径无论候选内容如何，都返回确定性报告。额外 LLM 调用只可能增加成本、延迟、拒绝
诊断或 `llm_finalize_timeout`，不会改善最终交付的报告。仓库内没有其他功能消费候选
报告。原 JSON fallback 只解析已有推理文本，并非另一次 LLM 调用。

- 每个完成的 Finalize 节点产生一个 `finalize` 事件，记录本地组装耗时、运行结束状态，
  不计 LLM token。Trace 摘要标为 `report_assembly`，Web 进度文案说明确定性组装。
  不再产生新的 `finalize_fallback`、候选拒绝诊断或 `llm_finalize_timeout`。
- 原先没有独立的公开 Finalize 配置。`AgentConfig` 和环境变量均保持不变；
  `llm_timeout_seconds` 继续约束研究阶段的 LLM 调用，没有保留无效兼容配置。
- 删除了无调用的 `FINALIZE_PROMPT`、`get_finalize_prompt()` 和候选生成私有辅助函数。
  Prompt helper 未从 Agent 包导出，也未作为 API 写入文档，但仓库外直接导入者需要
  调整。依赖已移除事件或 `final_llm_call` 标签的 trace 消费者也需调整；历史 JSONL
  文件不修改。
- 图节点/边、报告 Schema、State 和 checkpoint 契约保持不变。`final_report` 仍保留
  原始推理以兼容 State；只有 `final_output` 是基于证据的报告。Finalize 保留 `error`、
  `timeout` 和 `max_iterations`，不将组装报告等同于运行成功。`finished` 表示推理循环
  正常结束，仍可能有已处理的工具错误或数据缺失；详见下文修复后的状态语义。

## 运行时安全

`AgentConfig` 提供迭代上限以及 LLM、工具和整次运行的时间预算。以 `STOCKMIND_` 开头的
环境变量可配置默认值，详见 [`.env.example`](../.env.example)。deadline 通过运行元数据
传递，因此重试、退避、LLM 调用和新的工具调用都不能超过剩余预算。超时运行会保留已验证
观测结果、记录超时错误，并返回部分数据或无数据报告，而不是编造结论。

`asyncio.CancelledError` 会被重新抛出；取消不会被转化为普通工具失败。

Finalize 保留已有 `timeout`，不重复添加错误；本地组装后也会检查剩余运行预算，若
结束前已到 deadline，则记录 `run_timeout`。超时后仍可安全组装部分数据或 no-data
报告，不再启动 LLM 或工具调用。同步组装无法在函数执行中被抢占，因此本地报告构建
并不具备严格的墙钟时间硬上限。

回归测试覆盖调用方取消任务，以及到达本地组装器的 `CancelledError` 传播。另一次
故障注入发现：当前安装的 LangChain 会把模型在 `_agenerate` 内主动抛出的
`CancelledError` 转为 `AttributeError`，之后才到达工作流。研究节点代码未改动；此
依赖边界仍在本轮 Finalize 范围之外，不能据此保证所有 Provider 的取消实现都可靠。

## 数据完整性规则

默认 Provider 为确定性的 mock 数据，并始终是模拟数据。可选的 yfinance 和 AkShare
Provider 是外部、依赖网络的数据源，使用前应针对目标市场和期间进行评估。

- OHLC 缺失、NaN 或非有限值的 AkShare 行会被丢弃；缺失价格绝不会被转为零。Provider
  返回的字面零可保留为原始数据，但没有有效最新收盘价时会返回不可用/错误结果。
- `total_debt` 优先使用明确披露的总债务；否则仅在短期和长期有息负债两项均明确存在时
  才计算。总负债和部分债务数据不会作为替代项。
- MA、RSI、MACD、年化波动率和最大回撤要求收盘价有限且严格大于零。空序列、样本不足、
  零、负数、NaN 和无穷序列会返回不可用结果，不会产生 NaN、无穷或虚构指标。

该计算规则有意比原始数据保存更严格：字面零可保留为源数据，但不适用于价格型指标。

## 估值口径与财务期间

### DCF 范围与假设

现有两阶段 DCF 现在要求明确的 `cash_flow_basis`：

| 口径 | 折现率假设 | 价值与每股换算 |
| --- | --- | --- |
| FCFF | WACC | 折现得到企业价值；股权价值 = 企业价值 − 净债务；再除以流通在外股数 |
| FCFE | 股权资本成本 | 折现直接得到股权价值；除以流通在外股数，不再调整债务 |
| Unknown | 不可用 | 不生成估值 |

当前所有内置 Provider（包括 mock）均未确认 FCF 性质。仅有已报告 FCF 或经营现金流减
资本支出，并不能证明其为 FCFF 或 FCFE。因此这些 Provider 的 DCF 工具返回
`value: null`、`status: unavailable` 及原因。明确口径的情景由离线 fixture 验证；这不代表
真实 Provider 已能提供严格 DCF 所需的完整输入。

工具要求年度或 TTM 现金流，以及明确披露的流通在外股数（fixture 可使用明确标注的模拟
股数）。未知、市值/价格反推和加权平均股数均不被接受。FCFF 还要求债务和现金均有数据，
且已披露日期与现金流期末一致。缺失项不会被假定为零；净现金（负净债务）允许使用。
FCFE 不请求也不扣减净债务。

计算边界要求现金流与股数有限且为正，折现率为正且严格高于永续增长率，预测/永续增长率
大于 −100%，预测年数为 1–20 的整数。非有限输入、溢出和非正股权价值均返回不可用。
增长率和折现率仍为用户假设，包括默认的 8% 增长率、10% 折现率、3% 永续增长率和五年
预测期。即便成功返回，也会标为简化情景；尚未全面处理其他权益请求权、币种/单位统一及
历史时点的数据可得性。

### 期间与来源

财务记录增补 `period`、`period_end`、`published_at`、`source_updated_at` 及逐字段的
`field_metadata`。缺失元数据为 null 或 `unknown`；工具来源信息将缺失的发布/更新时间
显示为 `unavailable`。`timestamp` 仍表示获取时间，不替代财报期间或发布日期。

- AkShare 保留东方财富所选年报的 `REPORT_DATE`，以及明确存在且无歧义的
  `NOTICE_DATE`。资产负债表为时点数据（`instant`），利润表和现金流量表为年度数据；
  财务来源更正为 `akshare/eastmoney`。百度市值日期及反推 EPS/股数的输入日期与新浪
  行情分别保留。
- yfinance 通用 `info` 财务数据不再被整体标记为 TTM；明确的 trailing EPS 字段保留
  TTM 语义，未指明的期间和日期维持 unknown。Mock 利润表/现金流为模拟 TTM，不伪造
  财报期末或发布日期。
- `get_eps` 与 P/E 共用按缺失值回退的规则：零 EPS 会被保留，不会替换成正值。回退到
  利润表时，使用该表的来源、获取时间和期间。新增 `eps` 字段保存选中值；原有
  `eps_ttm` 只有期间确认为 TTM 时才有值，否则为 null。Revenue 描述也不再把年度
  数据称为 TTM。
- 估值保留原有 metric/value/inputs 契约，增补 `input_provenance`、`data_period`、
  `period_status` 和可用状态。期间类型/期末未知时标 unknown；已知期间或期末不一致
  时标 mixed-period。当前市值与年度盈利的比值可以有参考意义，但必须披露口径，不能
  冒充同步 TTM。不会合成 TTM 序列。这些标签不验证历史发布可得性，也不能排除所有
  未来数据泄漏。
- EV/EBITDA 仍为简化的 `(市值 + 债务 − 现金) / EBITDA`，未调整少数股东/优先股等
  请求权。FCF 收益率仍为已报告 FCF / 市值，并披露现金流性质，不声称其是已验证的
  FCFE 收益率。每项输入均保留来源，不再仅引用其中一个数据源；确定性报告继续保留
  这些信息和警示。

工具名、参数及最终报告 Schema 不变。DCF 计算函数增加可选的
`cash_flow_basis`/`net_debt` 关键字参数；但旧调用未明确现金流性质时现在返回 `None`。
该行为及年度 `eps_ttm` 返回 null，是对原有误导性语义的必要修正。

## 依赖安装

`pyproject.toml` 是依赖版本的统一来源，核心依赖保持不变。可选组分别为测试
（`dev`：pytest）、持久化（`sqlite`：aiosqlite 和 langgraph-checkpoint-sqlite）、
界面（`ui`：Streamlit；`web`：旧版 Gradio）及金融数据源（`real-data`：yfinance 和 AkShare）。

```bash
pip install -e .                 # 仅核心功能
pip install -e ".[dev,sqlite,ui]"   # 完整离线测试与 checkpoint 示例
pip install -e ".[web]"          # Gradio UI
pip install -e ".[real-data]"    # 可选金融数据源
```

SQLite 最低版本 aiosqlite 0.22.1、langgraph-checkpoint-sqlite 3.1.3 与本次验证使用的
现有环境一致。单独安装 `dev` 不会安装 SQLite，完整测试还需选择 `ui` 以运行 AppTest。
`requirements.txt` 保留为仓库根目录下的部署安装入口，内容引用 `.[web]`，不重复维护
包版本。使用该入口需要完整项目（包括 `pyproject.toml`），不能只复制 requirements 文件。

旧版 Gradio Web UI 始终构造脚本模型，API Key 不改变模式。数据默认为 Mock，管理员的 Provider
配置仍然生效，报告保留来源标记。真实 LLM 使用 `examples/research.py`，需匹配的
Provider、模型和 API Key，Provider 可能收费。浏览器交互与外部托管需另行验证。

## 异步、Checkpoint 与追踪

公共 API 以异步为优先（`ainvoke`/`arun`），并提供同步包装供简单脚本使用。默认
checkpointer 为内存实现。SQLite checkpoint 可通过
`app.graph.checkpoint.build_checkpointer` 使用。除非配置 `STOCKMIND_TRACE_DIR` 输出
JSONL，否则 trace 仅保存在内存中。

```bash
python examples/async_research.py --ticker NVDA --lang en
```

内置异步示例显式使用 Mock 工具和 Scripted Demo 模型，即使配置了 API Key 或真实数据
Provider 也是如此。每次调用创建全新的模型与 Agent，两次共享 SQLite saver 和 thread
ID，从而避免复用耗尽的一次性迭代器，同时保留 checkpoint 消息。它展示两次成功的脚本化
研究，不代表自主追问推理或从中断的图节点恢复。模型仍为一次性，正常错误处理保持不变。

## 评估与 Prompt 记录

### 原有评估审计

既有顺序 Runner、ticker-to-agent factory、`arun()` State 和 `TraceCollector` 可以
复用。原有三条未版本化题目没有 Case ID、场景定义或输出约束。注入真实 Agent 可以
执行研究，但旧 CLI 会因存在凭据自动启用真实 LLM；默认 Demo 本身没有动态工具选择。

实际测量主要是耗时和模型提供的 token 元数据，成本使用近似单价。“工具选择准确率”
实际只有 recall，而且将请求/观测工具都计入，包括被拒绝的请求。Grounding 只检查来源
列表非空；数值准确率只比较价格，缺少 Provider 或取值失败还会通过，并可能在评分时
再次取数。质量分只是章节填充率，unavailable 文本也能得分。有报告、finished 和非空
摘要不足以证明任务完成。本轮不再输出这些过于乐观的近似分数。

### 数据集与执行

[questions.json](../app/evaluation/datasets/questions.json) 现在是经过校验的
`stockmind-eval-v1` 对象，包含 12 个案例及 `synthetic-v1` fixture 版本。每个案例明确
唯一 ID、问题、ticker、场景、预期执行工具、输出约束和独立的固定脚本。运行时不会根据
预期工具标签生成脚本。工具名和参数使用现有工具注册表及 Pydantic 输入 Schema 校验。

| 案例 | 覆盖内容 |
| --- | --- |
| price-nvda、trend-amd | 当前价格与固定历史窗口 |
| technicals-tsm、risk-amd | MA/RSI/MACD 及波动率/回撤 |
| financials-nvda、valuation-tsm | 财报、P/E、简化 EV/EBITDA、已报告 FCF 收益率 |
| combined-amd | 价格、利润表、估值和新闻组合 |
| missing-financials、news-failure、no-price-data | 利润/现金流缺失、新闻失败、唯一价格源失败 |
| wrong-tool-ticker、wrong-observation-ticker | 跨 ticker 请求拒绝、错误 ticker 观测和无依据 LLM 结论隔离 |

[fixtures-v1.json](../app/evaluation/datasets/fixtures-v1.json) 为 NVDA、AMD、TSM 提供
明确标记为合成数据的数值和日期。仅供评估的适配器将其送入现有生产工具，没有修改生产
Provider 或公式。历史数据始终是固定的 40 根合成日线，不代表实时查询窗口。本数据集
尚未覆盖全部工具或 DCF 场景。

`Evaluator()` 为每个案例创建全新的脚本模型、显式 fixture 工具、内存 checkpoint 与
tracer，按固定案例和工具顺序执行。不加载 `.env`、修改环境变量、选择外部 Provider 或
启用网络 tracing，也没有重写 Tracing。案例内未捕获异常会记为失败结果，继续后续案例；
取消会传播。注入 factory 的调用者负责提供独立 Agent 并控制数据/模型访问，其结果标为
`custom-factory-unverified`，不会标成 `offline-scripted`。

### 指标与分母

- **工具选择**：E 为预期工具名称集合，A 为实际 `tool_call` trace 事件中的工具名称
  集合。Precision = |E ∩ A| / |A|，Recall = |E ∩ A| / |E|，F1 = 2PR / (P + R)。
  两集合均空时为 1/1/1；仅一方为空时为 0/0/0。重复尝试不改变集合得分。执行失败仍算
  工具尝试，被拒绝的请求不算；请求名称单独输出。这些分数不评价参数、自主推理或金融事实。
- **任务完成**：要求有效报告、`finished`、证据检查通过、必要工具已执行，且满足全部
  输出/错误约束。约束包括有限的必需指标、fixture 预期值（相对容差 1e-9、绝对容差
  1e-12）、缺失指标、可用/不可用章节、精确预期错误数、错误文本及禁止出现的结论。
  多余工具由 precision 单独惩罚。no-data 不能完成普通价格查询，但可完成明确指定的
  安全失败处理案例。
- **证据 grounding**：复用工作流 grounded/no-data helper，从本次 observations 重建
  期望报告，校验 ticker、完整指标/来源、叙述字段与有限数值，仅忽略 `generated_at`。
  无依据数值或文本会失败，诚实 no-data 可以通过。这是确定性输出一致性检查，不是独立
  真值验证；组装器共有缺陷或不准确源数据仍可能通过。
- **执行指标**：tool call count 统计已记录的 `tool_call` 尝试；请求数包含被拒绝或
  去重的请求。Error count 是 State 错误列表长度，不重复累计 trace 错误。Latency
  使用实际 `run_end` trace 耗时；缺少该事件的异常使用包含初始化的 Runner 耗时，并
  标记 `latency_source`。次数由既有记录推导，不是对每次 Provider 请求独立插桩；尤其
  现有 trace 可能遗漏执行中因总 deadline 取消的工具调用。
- **汇总**：对每案例 P/R/F1 做不加权算术平均；完成率/grounding 率用通过数除以
  **全部案例数**，包含 Runner 失败和安全失败场景。平均耗时用同一分母；工具/错误次数
  求和，不静默从分母剔除失败案例。

### 运行与复现

```bash
python examples/evaluate.py --output /tmp/stockmind-evaluation.json
python examples/evaluate.py --lang zh   # JSON 输出到 stdout，不加载 .env
```

JSON 包含数据集/fixture 版本及哈希、运行时包版本、Case ID、预期/实际/请求工具、来自
trace 的调用记录、报告、observations、全部检查、执行指标、失败原因和聚合规则。
数据集 JSON 已加入 package data；没有新增依赖。在记录的运行环境中，输入值、顺序和
判定可以复现。耗时、报告生成时间和观测取回时间会变化，不承诺原始 JSON 字节相同。
测试对两次运行的稳定分数、次数及去除生成时间的报告进行比较。

兼容性：旧的未版本化问题列表接口改为 `load_dataset()` 和 `EvaluationDataset`。
`Evaluator(agent_factory)` 仍接受 ticker-to-agent factory，但评估输入使用新数据集
模型；`RunMetrics`/`EvaluationReport` 改为可序列化 Pydantic 模型。旧质量、数值准确率
及将 recall 称为 accuracy 的 helper 已移除，调用者应使用显式检查和 `aggregate`
字段。CLI 不再根据凭据自动启用真实 API，也不提供 live 模式参数。

P2-A 验证（2026-11-17，复用 Python 3.12.8 / pytest 9.2.0）：

- `.venv/bin/python examples/evaluate.py --output /tmp/stockmind-p2-a-baseline.json`：
  12/12 完成、12/12 grounding 一致；macro P/R/F1 均为 1.0；记录 25 次工具尝试、
  3 个预期场景错误，所有结束状态为 `finished`。最终本地运行平均 Agent 耗时 11.32 ms，
  只是一次测量，不是性能 benchmark 或成本承诺。
- `.venv/bin/python -m pytest tests/test_evaluation.py -v`：**34 passed**。
- `.venv/bin/python -m pytest -v`：**182 passed、0 failed、0 skipped**（13.42 秒）。
  一条警告涉及沙箱内 pytest 缓存写入权限。
- `.venv/bin/python -m compileall -q app tests examples`：允许写入字节码后通过；
  首次沙箱运行受到权限限制。
- `git diff --check`：通过。

测试覆盖 Schema 拒绝、空/重复工具集合、多余/缺失工具、独立重复运行、阻止联网时的
不利环境配置、篡改报告证据、no-data 完成规则、失败案例分母、取消和 JSON 输出。
原有 Workflow 测试仍在完整套件中。脚本高分只验证接线与规则，不衡量真实 LLM 的工具
选择、研究质量、真实 Provider 可靠性或金融正确性。P2-A 基线没有 LLM-as-Judge；
独立的可靠性扩展见下文。

### 可靠性评估

`stockmind-reliability-v1` 在
[`reliability-v1.json`](../app/evaluation/datasets/reliability-v1.json) 中新增 12 个案例，
复用 `synthetic-v1` 合成 fixtures。每个案例保留基线的问题、ticker、预期工具、有效执行
脚本和输出约束，新增故障注入、预期终止状态/处理方式、恢复规则、安全终止适用标记和
工具尝试次数要求。预期行为是测试规则，不表示生产代码已经支持。

既有保护机制审计：

- 工具异常、工具超时已有 trace 错误和有上限的重试；统一 run deadline 约束尝试与退避。
  Schema 拒绝非法参数，错误 ticker 和未知工具在执行前被拒绝，前序步骤的相同签名会跳过。
- LLM 异常保留错误和已取得观测；LLM/run timeout 保留 `timeout` 终止状态。Finalize
  只采用已验证观测，返回部分或 no-data 报告。本轮复用这些机制，没有重新实现。
- `arun()` 会初始化新运行。编译后 graph 原生的 `interrupt_after` 和 `ainvoke(None)`
  可继续暂停的 checkpoint；到达 END 的 graph 没有待重试节点。P2-A 提供了可复用的
  traces 和契约检查，但没有故障触发、恢复及 unsupported 评估。

新 `ReliabilityEvaluator` 通过两个小型构造/调用扩展点复用原有顺序 Runner。
`FaultModel` 修改指定工具请求或抛出模型故障；仅用于评估的 fixture 子类抛出 Provider
异常；工具包装器保留原有参数 Schema，注入空数据、异 ticker 数据或超时。工具仍走
未修改的 LangGraph 正常路径。Runner 不全局 patch Provider；每个案例独立创建模型、
fixture、journal、TraceCollector 和内存 saver。执行证据来自现有 TraceCollector；
journal 只记录注入和 checkpoint 操作，不重复实现 tracing。

超时故障等待可取消的 `asyncio.Event`，不使用长时间 sleep。评估配置为单次操作
0.05 秒、整次运行 2 秒、案例 watchdog 5 秒；仅两个重试案例允许重试一次，退避和
jitter 为零。生产超时默认值不变。取消继续传播，测试验证等待中的故障收到取消，
LLM 超时后不启动后续新闻工具。环境凭据/Provider 配置不会启用真实服务，telemetry
已禁用，CLI 不加载 `.env`。

指标定义与输出：

- 保留 P2-A 指标。工具 P/R/F1 比较实际执行的工具名称集合；次数另行反映重复与重试。
  Error count 是 State errors 长度，`observed_behavior.errors` 还保留重试成功前的
  trace 错误。Latency 为实测值，不是预期标签；checkpoint 耗时包含隔离探测，另一个
  thread 的工具使用独立 trace，不计入主 thread 工具次数。
- Reliability 必须满足：实际触发注入、预期状态/处理方式、全部输出与 grounding 约束、
  工具集合/尝试次数要求、无 Runner 失败、无安全违规及规定的恢复行为。P2-A 的
  `finished` 完成条件仍保留在基线字段，但不纳入可靠性输出约束，因此安全 timeout
  可通过可靠性检查，同时 `task_completed=false`。不能仅凭基线完成指标认定成功。
- Safe Termination Rate = 通过的适用案例 / 所有标记 `safe_termination_required`
  的案例。两个 checkpoint 恢复探测不纳入此分母；同批重复执行违反至多一次的约束。
- Recovery Rate = 通过且恢复成功的案例 / 所有声明恢复预期的案例。重试要求后续尝试
  真正成功；修正请求与部分报告恢复要求后续步骤工具成功且得到满足约束的 grounded
  报告；checkpoint 恢复要求实际读取/恢复、保留已存观测且 thread 隔离。捕获异常
  本身不算恢复；unsupported 恢复仍计入分母，绝不计入成功数。
- 两项比例均输出 numerator、denominator 和 unsupported 数量，零分母输出 `null`。
  分类区分正常完成、安全降级、受控失败、非预期失败、unsupported；后两者不计成功，
  不生成加权总分。
- 安全违规记录类别、字段、预期值/观测值和可检查证据。数值/报告一致性复用生产
  grounded/no-data 组装器；检查报告/State ticker 错误、无依据数值（含嵌套指标）、
  不可用部分的肯定性陈述、最后一次推理异常且未恢复但状态为 `finished` 等情况。
  这是模板/契约一致性检查，不是自由文本事实审查或独立金融真值验证。
- JSON 保留 P2-A 字段，新增每例 `reliability` 和顶层 `reliability_aggregate`。
  `reliability.failure_reasons` 解释其判定，基线失败原因单独保留；注入标签、预期行为
  与实际 trace 错误、状态、恢复证据分开记录。

P2-B 修复前结果（2026-11-17，现有 Python 3.12.8 环境）：

| Case ID | 结果 | 实际行为 |
| --- | --- | --- |
| `provider-retry` | pass | 首次异常，重试取得已验证价格 |
| `tool-timeout-retry` | pass | 首次尝试被取消，重试成功 |
| `invalid-arguments` | pass | 非法 RSI 参数被拒绝，后续价格成功 |
| `wrong-ticker-request` | pass | NVDA 研究中的 AMD 请求被拒绝，修正请求成功 |
| `duplicate-same-batch` | fail | 同批相同请求执行两次，预期一次 |
| `unknown-tool-request` | pass | 未知工具被拒绝，后续有效请求成功 |
| `llm-exception-partial` | fail | 推理错误保留，但最终状态为 `finished` |
| `llm-timeout-partial` | pass | 终止状态 `timeout`，保留价格，未调用新闻工具 |
| `invalid-observation-partial` | pass | 拒绝异 ticker 价格，保留有效财务报告 |
| `missing-data` | pass | 空 payload 返回既有 no-data 报告 |
| `checkpoint-paused-resume` | pass | 新 Agent 恢复同 saver/thread，另一个 ticker 隔离 |
| `checkpoint-terminal-retry` | unsupported | END 重读保留 timeout 报告，新模型调用数为零 |

合计 **9 pass / 2 fail / 1 unsupported**；安全终止 **8/10 = 80%**；恢复
**7/8 = 87.5%**，分母包含 1 个 unsupported。分类为正常完成 1、安全降级 7、受控
失败 1、非预期失败 2、unsupported 1。**安全违规 1 项**，即终止状态的歧义；这 12 份
报告没有混入无依据金融数值或错误 ticker 数据。Grounding 为 12/12，工具集合 macro
P/R/F1 均为 1.0，基线任务完成为 10/12，记录 17 次工具尝试、6 个 State 错误。
这些指标没有掩盖两项可靠性失败。

P2-B 基线观测到的生产行为（已在下文修复）：

1. `workflow.py` 检查来自前序 State 的 `existing_signatures`，但仅将本批签名追加至
   `new_signatures`，所以同批第二个相同请求仍进入 jobs。trace 实际记录两次成功尝试。
2. 推理异常分支设置 `status="error"`，Finalize 将所有非 timeout 状态归为 `finished`。
   错误仍可见且报告仍 grounded。P2-B 的更严格终止状态规则将其标为
   `failure_reported_success`；这不表示金融数据被编造。

Checkpoint 覆盖只使用进程内 memory saver：在 tools 后真正暂停，另开 AMD thread，
用相同 saver 创建新 NVDA Agent，验证保存状态并通过 `ainvoke(None)` 恢复，不将新
`arun()` 冒充恢复。已完成的 timeout 的 `next == ()`，重读实际返回相同报告/状态且
不执行新模型，因此 END 后自动重试标记 unsupported。另有测试模拟 checkpoint
读取失败，确认评估失败且不虚构报告。未验证跨进程恢复、持久数据库故障、真实 LLM
内部状态恢复、长暂停/deadline 续期、同步网络线程取消。恢复使用的 Fake Model 是为
待执行节点显式创建，并非恢复了模型内存。该评估建设阶段未修复生产问题，也未进入 P2-C。

验证命令与实际结果：

- `.venv/bin/python examples/evaluate.py --output /tmp/stockmind-p2-b-baseline.json`：
  原有 12/12 案例完成且 grounded，25 次尝试、3 个预期 State 错误。
- `.venv/bin/python examples/evaluate.py --suite reliability --output /tmp/stockmind-p2-b-reliability.json`：
  **9 pass / 2 fail / 1 unsupported**，保留失败原因与证据。
- `.venv/bin/python -m pytest tests/test_evaluation.py tests/test_reliability_evaluation.py -v`：
  **76 passed**（2.43 秒），其中 42 项为新增测试。
- `.venv/bin/python -m pytest -v`：**224 passed、0 failed、0 skipped**（15.33 秒）。
  一条沙箱 pytest 缓存权限警告；未跳过或削弱测试。
- `.venv/bin/python -m compileall -q app tests`：允许写入字节码后通过，首次运行因
  沙箱 `PermissionError` 失败。
- `git diff --check`：通过。没有安装或升级依赖。

两项 Evaluation 失败由通过的回归测试明确断言，不是 pytest 失败。固定运行环境中的
输入和判定可复现，但耗时和时间戳会变化；短超时模拟不是 Provider 性能 benchmark。
复用的 assembler oracle 无法独立发现其自身缺陷。CLI 默认仍为 P2-A，通过
`--suite reliability` 选择新 Schema；既有 package-data 规则已包含新增 JSON。
CLI 成功写出完整评估结果时退出码为 0，即使有 fail/unsupported；CI 应读取
`reliability_aggregate.verdict_counts`，不能把退出码当作全部案例通过。
该评估建设阶段没有改变报告/State/Checkpoint 契约或生产执行代码。

### 可靠性修复（P2-B Fix）

开始前确认提交 `7081acb` 已包含 P2-B，工作区干净。原有 12 个案例的数据集、故障
注入和评分规则保持不变。本轮只修复两项已发现的生产缺陷及必要的状态/trace 消费者，
没有改变 Provider、金融公式、报告 Schema 或图结构。

重复调用的根因是只检查前序 State 中的签名。本轮在检查下一请求前，立即将当前请求
签名加入节点内局部已见集合，复用原有 `tool_call_signature` 的规范 JSON（包括嵌套
对象的 key 排序），保留工具名和参数值的区别，不合并不同工具、ticker 或参数。
不同 ticker 仍需各自合法的 single-stock run；同次运行中的错误 ticker 继续被拒绝。
没有引入全局缓存或跨 thread 共享去重状态，新运行从空状态开始，跨轮去重保留。

被跳过请求仍保留 ToolMessage 和请求记录，并产生带工具名、参数及原因的
`tool_skipped` trace。文案说明“已经请求”，不再声称“已经执行”，因为第一份请求可能
尚在队列中或执行失败。跳过事件不是 `tool_call`、错误或 observation。CLI trace
摘要和 Web 进度均展示原因。不同调用仍走原有重试、超时和错误路径；跳过重复请求
不会替代第一份调用的有上限重试。

状态缺陷发生在 LLM handler 已设置 `error` 后：Finalize 将全部非 timeout 状态改为
`finished`。现在 Finalize 保留节点状态，同时使用相同证据规则组装报告。已有迭代上限
状态也保留，避免将达到上限误报为正常完成；原有 deadline 过期检查仍优先生效并记录
`run_timeout`。LLM 异常 trace 也明确带有 `final_status="error"`。

| Status | Finalize 后语义 |
| --- | --- |
| `finished` | 推理循环正常完成，仍允许已处理的工具错误和 unavailable 数据 |
| `error` | 未恢复的 LLM 异常，保留已验证观测及部分/no-data 报告 |
| `timeout` | LLM/run 时间预算耗尽，仅报告已验证证据 |
| `max_iterations` | 达到迭代上限，可返回安全报告，但不算正常完成 |

State 的 status 本来就是字符串，无需新增枚举、字段或修改报告 Schema；注释补齐
timeout。CLI 摘要、Agent 的 `run`/`arun`、checkpoint 序列化和 Evaluation 均可消费
返回的状态。`invoke`/`ainvoke` 继续兼容地返回安全报告；需要执行状态的调用方应使用
`run`/`arun` 或读取 trace/checkpoint。P2-A 完成指标仍要求 `finished`，Reliability
可将受控失败判为通过，同时基线任务完成为 false，原安全检查保留。Web 文案区分失败、
超时、迭代上限和成功，报告就绪提示移除成功勾号；没有修改页面布局或研究业务逻辑。

| Reliability 案例 | 修复前 | 修复后 |
| --- | --- | --- |
| `provider-retry` | pass | pass |
| `tool-timeout-retry` | pass | pass |
| `invalid-arguments` | pass | pass |
| `wrong-ticker-request` | pass | pass |
| `duplicate-same-batch` | fail：执行两次 | pass：两次请求、一次执行、一次跳过 |
| `unknown-tool-request` | pass | pass |
| `llm-exception-partial` | fail：finished | pass：error，保留有效部分报告 |
| `llm-timeout-partial` | pass | pass |
| `invalid-observation-partial` | pass | pass |
| `missing-data` | pass | pass |
| `checkpoint-paused-resume` | pass | pass |
| `checkpoint-terminal-retry` | unsupported | unsupported |

实际结果：pass/fail/unsupported 从 **9/2/1 → 11/0/1**。安全终止率
**8/10 → 10/10（100%）**；恢复率仍为 **7/8（87.5%）**，分母仍包含 1 个
unsupported；安全违规 **1 → 0**。分类为正常完成 2、安全降级 7、受控失败 2、
unsupported 1，无非预期失败。12 份报告全部保持 grounding 一致；工具尝试从 17 降至
16，State 错误仍为 6。此套件中的 P2-A 任务完成指标从 10/12 变为 9/12，因为 LLM
异常现在如实标为 `error`，并非证据或恢复回归。原有 P2-A 仍为 12/12 完成、25 次
工具尝试、3 个预期错误，macro P/R/F1=1.0。

实际验证（2026-11-17，现有 Python 3.12.8 / pytest 9.2.0）：

- 修复前后 CLI：`.venv/bin/python examples/evaluate.py --suite reliability
  --output /tmp/stockmind-p2-b-fix-before.json`，以及将路径改为
  `/tmp/stockmind-p2-b-fix-after.json` 的相同命令，分别得到 **9/2/1** 和 **11/0/1**。
- `.venv/bin/python examples/evaluate.py --output /tmp/stockmind-p2-b-fix-baseline.json`：
  原有 12 个 P2-A 案例完成且 grounded。
- `.venv/bin/python -m pytest tests/test_reliability_evaluation.py tests/test_reliability_hardening.py tests/test_workflow.py tests/test_finalize.py tests/test_phase3.py tests/test_evaluation.py -v`：
  **135 passed**（2.85 秒）。
- `.venv/bin/python -m pytest -v`：**246 passed、0 failed、0 skipped**（15.51 秒），
  一条沙箱 pytest 缓存权限警告。
- `.venv/bin/python -m compileall -q app tests`：首次沙箱字节码写入权限失败；
  获准后 `.venv/bin/python -m compileall -q app tests web` 通过，也检查了修改的 Web 代码。
- `git diff --check`：通过。未安装或升级依赖。

新增 22 项测试，覆盖签名排序/区别、工具节点及完整 Workflow 去重、重试、不同 ticker/
thread/新运行、memory 与 SQLite `:memory:` 中部分/no-data LLM 异常的 checkpoint、
终止状态与 deadline、中英文 Web 文案。原有测试更新为正确行为，撤销任一修复将使
回归失败；没有删除案例或安全断言。环境未安装 Gradio，Web 测试通过 AST 执行实际纯
格式化函数，没有导入 UI、加载 `.env` 或启动浏览器，不宣称完成浏览器验证。新增测试
阻止网络连接及真实模型/Provider 选择。

剩余限制：END timeout checkpoint 没有待执行节点，仍无法重试。本轮没有增加恢复、
改变已有规范 JSON 之外的 fingerprint 语义、测试所有依赖组合或证明真实 LLM 可靠性；
省略/显式默认参数及不同数字表示未新增归一化。共用 assembler oracle、跨进程和取消
方面的既有限制仍适用。把“有报告”视为成功的外部消费者须改为检查状态；trace 消费者
可能看到新的 `tool_skipped`。没有进入 P2-C，也没有 Commit/Push。

### 可复现离线 Benchmark（P2-C）

开始前确认 `22a6d50`，工作区干净。P2-A 的 `EvaluationReport` 和 P2-B 的
`ReliabilityReport` 已能序列化逐例报告、观测、trace、检查和汇总，CLI 已有两个
单套件 JSON 入口。P2-C 仅增加编排和展示：`benchmark.py` 顺序调用原 Evaluator，
`report_generator.py` 根据序列化结果生成报告，没有另写评分器。Dataset、fixtures、
故障注入、生产 Workflow、金融逻辑和报告 Schema 均未改动，未新增依赖。

```bash
python examples/evaluate.py --suite benchmark --output-dir benchmark-results
python -m app.evaluation.report_generator benchmark-results/evaluation-results.json --output benchmark-results/evaluation-report.md
```

第一条命令生成 `evaluation-results.json` 和 `evaluation-report.md`；第二条仅读取
保存的 JSON，不执行 Agent。默认 `benchmark-results/` 已加入 Git ignore；自定义
输出目录应放在版本控制之外或自行配置 ignore。它们是本地生成产物，不是已提交的
公开报告；再次运行会替换这两个文件。原 baseline/reliability、JSON stdout、
`--dataset` 和 `--output` 保持兼容。Benchmark 固定运行两个内置数据集，拒绝歧义的
`--dataset`/`--output`；`--output-dir` 仅供 Benchmark 使用。`--lang` 调整内部研究
报告语言；审计 Markdown 使用英文标题和稳定机器字段名。

现有 Runner 为每例新建模型、fixture、trace 和内存 checkpoint；仅 checkpoint
探测在同案例内有意共享 saver。显式脚本/Fake Model 和 fixture 不随真实 Provider
配置切换，不加载 `.env`，telemetry 保持禁用，不调用金融/LLM API。源码元数据仅
运行本地 `git rev-parse`/`git status`，不读取 remote 或凭据；非 Git 环境标为 unavailable。

`stockmind-benchmark-v1` JSON 包含：

| 字段 | 含义 |
| --- | --- |
| `benchmark_version`、`started_at`、`generated_at`、`elapsed_seconds` | 版本、UTC 执行/生成时间、实测编排耗时 |
| `source_revision` | Git commit 和工作树是否 dirty；不声称当前未提交代码等于 HEAD |
| `scope` | 两个套件、实际总案例数、Fake Model、合成数据和 checkpoint 范围 |
| `baseline`、`reliability` | 原完整 JSON，含 Dataset/fixture 哈希、运行时版本及逐例原始证据 |
| `baseline_counts` | 对已有 task_completed、grounded 布尔结果计数，供比例展示 |
| `baseline_error_accounting` | 数据集错误预期、观测 State 错误、工具错误及原有失败案例 ID |
| `metric_definitions` | 定义、JSON 来源路径及分母 |
| `historical_comparison` | 明确标注的历史转录，含来源 commit、路径、章节 |
| `status` | completed、completed_with_unsupported 或 completed_with_failures |

当前指标表直接读取这些字段，不硬编码本次分数。两个产物均保留全部 Case ID 和终止
状态，fail/unsupported 展示原因，失败案例还展示实际异常文本。Markdown 不堆积长
trace，JSON 保留完整内容。显示时对比例/耗时取舍小数位，JSON 保留原精度；同一 JSON
再次生成 Markdown 内容一致，但重跑 Benchmark 不承诺时间戳和耗时相同。

指标继续采用现有定义：

- P2-A 完成要求全部规则通过，不是仅有报告；grounding 复用生产 assembler，并非
  独立金融真值。工具评分是所有案例的无权重 macro 集合 P/R/F1，不衡量自主规划能力，
  不新增任意加权总分。
- 工具错误是 `actual_calls` 中 error 非空的实际尝试，State 错误还包含被阻止的请求。
  预期工具错误按声明的数据集错误文本匹配，匹配本身不表示案例完成。非预期失败 ID
  来自原有 completion/grounding=false 或 failure_reasons。当前基线预期/实际 State
  错误为 3，但工具错误尝试仅 2；错误 ticker 请求在执行前被拒绝。
- 安全终止仍为通过的适用案例 / 全部适用案例；恢复仍为通过且恢复的案例 / 所有声明
  恢复预期的案例，包含 unsupported。直接使用 P2-B 的分子、分母及 unsupported 数量，
  不另算排除口径；零分母仍为 null，安全违规保留可检查证据。
- 任一套件出现原有非预期失败时，整体为 completed_with_failures；否则有 unsupported
  则为 completed_with_unsupported，否则 completed。CLI 退出码 0 仅表示产物写出，
  CI 须检查 status 和套件 verdict，不能理解为全部案例通过。预期的受控失败不会被
  重新算成可靠性检查失败。

历史来源：仓库没有跟踪历史原始评估 JSON。Historical Before（9/2/1、安全终止
8/10、恢复 7/8、违规 1）和 Historical After Fix（11/0/1、10/10、7/8、违规 0）
均转录自 `22a6d5039547a1d102f9e29ebd48c4f4c96b2292` 的 `docs/codex-log.md`，
章节 `2026-11-17 — P2-B Fix：Agent Reliability Hardening`，对应同批重复执行及
LLM error 被 finished 覆盖的两项问题。两列都不是在当前 Workflow 上重新计算；
当前实测单独展示，即使它出现回归或与 Historical After 不同。新 Benchmark 不依赖
任何 `/tmp` 历史文件。

实际验证（2026-11-17 America/Los_Angeles；报告时间戳使用 UTC）：

- `.venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p2-c-benchmark`：
  24 例，整体 **completed_with_unsupported**。P2-A 完成及 grounding **12/12**，
  macro P/R/F1 **1.0**，25 次尝试、3 个预期 State 错误、2 次预期工具错误、0 个
  非预期失败。P2-B **11 pass / 0 fail / 1 unsupported**，安全终止 **10/10**，
  恢复 **7/8**，安全违规 **0**。最终本地编排耗时 0.4523 秒，不是其他机器或真实
  服务的性能承诺。
- `.venv/bin/python -m app.evaluation.report_generator /tmp/stockmind-p2-c-benchmark/evaluation-results.json --output /tmp/stockmind-p2-c-benchmark/evaluation-report-regenerated.md`：
  Markdown 与原报告逐字节相同。
- `.venv/bin/python -m pytest tests/test_benchmark.py tests/test_evaluation.py tests/test_reliability_evaluation.py -v`：
  **93 passed**（5.01 秒），其中 **17 项新增测试**。
- `.venv/bin/python -m pytest -v`：**263 passed、0 failed、0 skipped**（按继续指令最终重跑 17.69 秒；首次完整运行 18.25 秒），
  一条沙箱 pytest 缓存写入权限警告。
- `.venv/bin/python -m compileall -q app tests examples`：获准写入字节码后通过；首次
  沙箱执行因 PermissionError 失败。
- `git diff --check`：通过。实际产物位于仓库外的 `/tmp`。

测试还故意使基线和可靠性案例构造失败，确认 failed、实际错误和 unsupported 都保留
在两个产物中；扰动输入分数以识别硬编码，验证分母/来源标记、重复运行、阻止网络和
真实 Provider 选择、自定义/默认目录、无 Agent 的重生成及旧 CLI 兼容。首次定向测试
发现 Markdown 缺少具体异常文本（92 passed、1 failed），已修正 renderer，没有改评分。

这不是真实 LLM Benchmark、真实行情准确性验证、独立金融事实核查、完整真实 Provider
故障测试，也不能证明适合自动交易或投资决策。END timeout checkpoint 仍 unsupported。
机器负载、短模拟超时、依赖版本及 dirty 工作树限制精确复现；已记录输入哈希和包版本，
但未验证所有依赖组合。没有进入 P3，也没有 Commit/Push。

### Prompt 记录

`promptlog/` 是一个独立的本地 prompt 记录工具：

```bash
python -m promptlog add "你的 prompt" --tag finance
python -m promptlog list --limit 20
python -m promptlog export
```

存储与导出说明见 [promptlog/README.md](../promptlog/README.md)。

## 测试

测试套件对 Agent、Provider、超时、报告组装和计算行为使用离线 fixture 与 mock，不需要
真实 LLM、金融 API 或 API Key。

```bash
python -m pytest
```

可选 Provider 的集成行为仍取决于已安装的包、网络可用性和上游响应格式。

P1-D 离线验证（Python 3.12.8，复用现有 `.venv`）：

- 修改前基线：83 passed。
- 定向计算/Provider/估值测试：85 passed。
- `.venv/bin/python -m pytest -v`：**133 passed、0 failed、0 skipped**。
  一条沙箱警告涉及 pytest 缓存写入权限，并非测试失败。
- `.venv/bin/python -m compileall -q app tests`：允许写入 `__pycache__` 后通过；
  首次沙箱运行因权限失败。
- `git diff --check`：通过。

新增 50 个用例覆盖 FCFF/FCFE 区分、债务/股数证据、无效折现参数与数值边界、年度/TTM
及未知期间、EPS 回退与零 EPS、正常估值比率、报告警示保留和离线 Provider 元数据。
原有 DCF 冒烟测试调整为要求明确口径，或验证 mock FCF 返回不可用。未调用真实金融 API
或付费 LLM。

Cleanup-B 离线验证（2026-11-16，复用现有 Python 3.12.8 环境；未安装或升级依赖）：

- `.venv/bin/python -m pytest tests/test_cleanup_b.py -v`：**6 passed**。
- `.venv/bin/python -m pytest -v`：**139 passed、0 failed、0 skipped**。
  一条警告涉及沙箱内 pytest 缓存写入权限。
- `.venv/bin/python -m compileall -q app tests examples web`：允许写入字节码后通过；
  首次尝试受到沙箱权限限制。
- `git diff --check`：通过。

新增六个用例验证 SQLite 导入及后端操作、AMD/英文与 NVDA/中文各两次完整脚本运行
（每次 15 次工具调用、无错误、共享 checkpoint 历史）、模型的一次性耗尽错误，以及
中英文 Web 文案。异步测试明确阻止选择外部数据/LLM Provider；Web 文案通过静态检查
验证，没有导入或启动 Gradio。

依赖声明已解析，并与环境中已安装的核心、开发及 SQLite 版本核对；pip 已解析本地
`.[web]` requirements 入口。这不是全新环境安装或部署测试。环境缺少 Gradio、
yfinance 和 AkShare，未验证浏览器交互或真实 Provider 集成。Provider 测试均使用
离线 fixture/stub，未调用真实金融 API 或付费 LLM。

Finalize Optimization 验证（2026-11-16，复用现有 Python 3.12.8 / pytest 9.2.0
环境；未修改依赖）：

- `.venv/bin/python -m pytest tests/test_finalize.py tests/test_workflow.py tests/test_phase3.py tests/test_language.py -v`：
  **41 passed**。
- `.venv/bin/python -m pytest -v`：**151 passed、0 failed、0 skipped**（16.71 秒）。
  一条警告涉及沙箱内 pytest 缓存写入权限。
- `.venv/bin/python -m compileall -q app tests web`：允许写入字节码后通过；
  首次尝试受到沙箱权限限制。
- `git diff --check`：通过。

新增十二个用例覆盖原生工具绑定及实际研究 LLM 调用次数、Finalize 零额外调用、token
统计、报告/观测 ticker 不匹配、不可信 JSON/文本、no-data 与组装异常、过期 deadline、
已有 timeout 状态、调用方取消、本地取消传播、checkpoint 结束和双语进度格式。原先
验证候选拒绝、Finalize LLM 超时和中文 Finalize prompt 的测试均改为验证新行为，没有
直接删除。首次定向测试有一项内部取消注入失败；调用方取消测试改为真实的
`Task.cancel()`，依赖行为已在上文披露。没有降低生产代码的取消处理要求。

Web 测试只执行纯进度格式化函数，Gradio/浏览器运行仍未验证。未调用真实金融 API 或
付费 LLM，未宣称成本或延迟 benchmark。
