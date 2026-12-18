# Codex 开发对话日志

本日志从 Cleanup-A 开始，按时间顺序追加 StockMind 开发任务记录。它独立于 README 和 `promptlog/`，不补造此前的完整对话历史。

## 维护约定

- 每次开发任务完成后，在文件末尾追加日期、阶段、用户原始 Prompt、Codex 处理摘要、实际文件变更、验证结果、未解决问题及实际 Commit 信息。
- 原始 Prompt 尽量完整保留；如含密钥或个人敏感信息，先脱敏并注明。不得记录真实 `.env` 内容、凭据或敏感终端输出。
- Codex 内容可以使用明确标注的摘要；仅记录已执行的操作与可确认的结果。
- 功能、配置或用户可见行为变化时同步更新中英文 README；纯代码清理不写入 README。
- 不覆盖已有条目，不将未执行的测试记为通过。

## 2026-11-16 — Cleanup-A：低风险代码整理与开发日志

日期时区：America/Los_Angeles（PST）。

### 用户原始 Prompt

以下为本次任务原文，保留其 Markdown 格式；未包含真实凭据。

````markdown
# StockMind — Cleanup-A：低风险代码整理与 Codex 开发日志

## 一、项目背景

StockMind Phase 2.5 的 P1-D 已完成。

当前完整测试基线：133 passed。

代码库只读审计已经完成。本轮只执行低风险代码清理，不增加新功能，不进行架构重构。

另外，从本阶段开始，项目需要维护一份独立的 Codex 开发对话日志。

## 二、Cleanup-A 任务

1. 删除 `app/graph/workflow.py` 中确认无调用的 `_fallback_report()`，保留实际使用的 grounded/no-data 报告路径。
2. 清理 `app/observability/tracing.py`、`tests/test_analysis.py`、`web/app.py` 中确认无用的 import 和局部变量。
3. 清理 `examples/async_research.py` 中未使用的 `follow_up` 赋值，但必须保留 `await agent.ainvoke(...)` 的实际执行。
4. 再次检查 `DataPoint` 和 `to_json()` 是否存在导出、动态引用或公开兼容性风险；只有确认安全后才删除，否则保留并说明。
5. 修正明显过时或错误的注释，不改变实际运行逻辑。

## 三、新增 Codex 开发日志

创建文件：

`docs/codex-log.md`

该文件专门记录用户与 Codex 在 StockMind 项目中的开发交流。

### 记录要求

从本次 Cleanup-A 开始，每次 Codex 执行开发任务，都需要追加一条记录，包含：

1. 日期与开发阶段。
2. 用户提交的原始 Prompt。
3. Codex 对任务的理解及关键技术决策。
4. 实际修改或新增的文件。
5. 重要实现内容。
6. 实际执行的测试命令与结果。
7. 未解决的问题及后续建议。
8. Git Commit 信息（如果本次确实进行了 Commit）。

### 日志规则

- 使用 Markdown 格式。
- 按时间顺序追加，不覆盖历史记录。
- 尽量保留用户原始 Prompt，不擅自改写其含义。
- Codex 的回复可以保留完整文本；如过长，可以提供准确摘要，并明确标注为摘要。
- 不得编造历史对话、执行结果或测试数据。
- 不得把 `.env`、API Key、Token、密码、个人敏感信息写入日志。
- 不需要补造此前 P0–P1-D 的完整聊天历史；仅记录当前可确认的信息。
- 不记录无意义的终端噪声或重复输出。
- 该日志属于开发过程文档，不是 README 的一部分。

### 后续持续维护

从现在开始，每次收到新的 StockMind 开发任务，都需要：

- 执行当前任务。
- 更新 `docs/codex-log.md`。
- 如功能、配置或用户可见行为发生变化，同步更新 `README.md` 和 `README.zh-CN.md`。
- 保证文档与实际实现、测试结果一致。
- 不夸大尚未实现或验证的功能。

## 四、严格限制

- 不修改 ReAct / LangGraph 执行逻辑。
- 不修改金融计算公式。
- 不删除完整业务模块。
- 不修改 State / Checkpoint 契约。
- 不删除 Finalize 的 LLM 路径。
- 不修改依赖配置。
- 不进入 P2 Evaluation。
- 不调用外部 API 或付费 LLM。
- 不修改真实 `.env`。
- 不 Commit / Push。

## 五、文档要求

本轮必须创建并更新 `docs/codex-log.md`。

README 保持简洁。只有用户可见功能、使用方式或限制发生变化时，才更新：

- `README.md`
- `README.zh-CN.md`

不要将纯代码清理过程写入 README。

## 六、验证

运行：
```bash
.venv/bin/python -m pytest -v
.venv/bin/python -m compileall -q app tests
git diff --check
```

报告真实执行结果，不得将未执行的测试描述为通过。

## 七、最终汇报

使用中文说明：

1. 删除了哪些代码。
2. 保留了哪些可能涉及兼容性的接口。
3. 修改了哪些文件。
4. 是否成功创建 `docs/codex-log.md`。
5. 日志是否记录了本次原始 Prompt 和实际执行结果。
6. 完整测试结果。
7. 是否存在剩余风险。

完成 Cleanup-A 后停止，等待下一步指令。
````

### Codex 处理摘要（非逐字回复）

任务理解：在现有 P1-D 工作树上进行低风险清理，保留执行逻辑、金融计算、State/Checkpoint 契约和 Finalize LLM 路径，并建立独立开发日志。开始时工作树已有 P1-D 修改和未跟踪的估值测试；这些既有变更不归入本次清理。

关键决策：

- `_fallback_report()` 只有定义，没有调用或节点注册；删除它，保留实际使用的 grounded/no-data 路径。
- 只删除无读取的导入、局部变量及返回值绑定；第二次 `await agent.ainvoke(...)` 仍实际执行。
- 再次检查 `DataPoint`、`to_json()` 的调用、包导出、Schema/Tool 注册和动态引用，未发现仓库内消费者。但它们可以通过 `app.tools.base` 直接导入，仓库没有将其声明为私有接口或提供弃用约定，无法排除仓库外调用。因此本轮保留这两个接口，不以“仓库内无引用”作为公开兼容性安全证明。
- 保留 `build_nvda_demo_model()`、同步 `get_state()`、包级延迟导出以及 Finalize structured-output/JSON 路径。
- 修正源码注释和模块说明，不改变 UI 文案或运行逻辑。用户可见能力、配置和用法没有变化，因此本轮没有修改两个 README。

### 实际修改或新增的文件

| 文件 | 本次修改 |
| --- | --- |
| [app/graph/workflow.py](../app/graph/workflow.py) | 删除无调用的 `_fallback_report()`；更正 structured-output 候选和 JSON/脚本标记相关注释 |
| [app/observability/tracing.py](../app/observability/tracing.py) | 删除未使用的 `json` 导入与五处 `detail = ""` 赋值 |
| [tests/test_analysis.py](../tests/test_analysis.py) | 仅删除未使用的 `math` 导入，保留所有既有测试断言 |
| [web/app.py](../web/app.py) | 删除未使用的 `empty` 局部变量；将历史交付说明改为当前脚本模型/可配置 Provider 的说明 |
| [examples/async_research.py](../examples/async_research.py) | 去掉 `follow_up` 返回值绑定，保留 await 调用；说明始终使用一次性脚本及第二次调用的限制 |
| [app/models/demo.py](../app/models/demo.py) | 更正脚本标记和最终报告生成关系的模块说明，明确 mock 观测仍是模拟数据 |
| [app/reporting/assembler.py](../app/reporting/assembler.py) | 将“仅作为 LLM 失败兜底”的旧说明更正为实际的确定性最终报告职责 |
| [docs/codex-log.md](codex-log.md) | 创建本日志并记录本次原始 Prompt、决策和真实验证结果 |

### 重要实现与范围确认

没有增加测试或功能，没有改动金融公式、图状态、checkpoint、依赖配置或真实环境配置。没有删除完整模块。移除的私有兜底函数可由 Git 历史恢复。

通过内存中的语法/AST 检查确认：`examples/async_research.py` 仍包含两次 `await agent.ainvoke(...)`，仅移除了 `follow_up` 名称绑定。源码改动没有把调用一起删除。

### 实际验证命令与结果

环境：复用现有 `.venv`，Python 3.12.8、pytest 9.2.0；本轮未安装或升级依赖。

| 命令/检查 | 实际结果 |
| --- | --- |
| `.venv/bin/python -m pytest -v` | 退出码 0；133 passed、0 failed、0 skipped，耗时 12.97 秒；1 条 pytest 缓存写入权限警告 |
| `.venv/bin/python -m compileall -q app tests`（首次沙箱执行） | 退出码 1；沙箱阻止写入部分 `__pycache__` 文件，属于环境权限问题 |
| `.venv/bin/python -m compileall -q app tests`（使用已批准权限重试） | 退出码 0，无错误输出，编译检查通过 |
| `.venv/bin/python -B -`（内存语法/AST 检查） | `web/app.py` 和 `examples/async_research.py` 语法通过；确认两次 await 调用保留且无 `follow_up` 绑定 |
| `git diff --check` | 退出码 0，无空白错误 |

以上测试通过数来自本轮实际运行，不是复述 133 项基线，也没有把编译成功等同于测试成功。未调用真实金融 API 或付费 LLM。

### 未解决的问题与后续建议

- `DataPoint` 和 `to_json()` 的仓库外兼容性未知；如后续要删除，应先明确公共 API 范围或弃用约定。
- 异步示例第二次调用复用耗尽的脚本模型；本轮只纠正说明和无用赋值，未改变其行为。
- Web 运行交互未验证；现有环境缺少 Gradio。本轮对 Web 仅做内存语法检查，未启动服务。
- Finalize 的额外 LLM 路径、预留 State 字段、依赖配置重复/SQLite 声明缺口等既有审计项，均未在本轮修改。
- 既有 P1-D 工作树变更保留；后续验收时应区分它们与本次低风险清理。

### Git Commit 信息

本次未执行 Commit 或 Push，没有新增 Commit ID。

## 2026-11-16 — Cleanup-B：依赖管理、示例修复与 Web 文案整理

日期时区：America/Los_Angeles（PST）。

### 用户原始 Prompt

以下为本次任务完整原文，保留其 Markdown 格式；未包含真实凭据。

````markdown
# StockMind — Cleanup-B：依赖管理、示例修复与 Web 文案整理

## 一、项目背景

StockMind 已完成：

- Phase 2.5 P0–P1-D
- Cleanup-A
- 133 个自动化测试通过
- 已建立 `docs/codex-log.md`

现在进行 Cleanup-B。本轮只解决现有项目的工程维护和使用体验问题，不增加新功能。

请先检查实际代码与 Git 状态，再进行最小必要修改。

## 二、任务一：统一依赖管理

检查：

- `pyproject.toml`
- `requirements.txt`
- SQLite Checkpoint 相关代码
- Web UI 安装依赖

要求：

1. 尽量以 `pyproject.toml` 作为依赖声明的唯一来源。
2. 避免在多个文件中重复维护相同依赖版本。
3. 明确区分核心依赖、开发依赖、Web 依赖和可选金融数据 Provider。
4. 补齐 SQLite Checkpoint 实际需要的依赖。
5. 保证 README 中的安装命令与实际配置一致。
6. 如果部署平台仍需要 `requirements.txt`，保留兼容入口，不要直接删除。
7. 不进行无关依赖升级。

## 三、任务二：修复异步研究示例

检查 `examples/async_research.py` 和 Scripted Demo Model。

此前审计发现：

- 示例注释与实际模式不一致。
- 第二次 `ainvoke()` 可能复用已经耗尽的脚本模型。
- 现有测试不能证明第二次研究真正成功。

要求：

1. 确认问题是否存在。
2. 采用最小修改修复示例。
3. 明确区分 Scripted Demo 和真实 LLM 模式。
4. 不修改 LangGraph 核心执行逻辑。
5. 不为了让示例通过而绕过正常错误处理。
6. 增加离线回归测试，验证两次调用确实正常完成。

## 四、任务三：Web UI 文案准确性

检查 `web/app.py`。

要求：

1. 不得将 Scripted Demo 描述为自主选择工具的 Agent。
2. 明确说明默认使用 Mock 数据。
3. 说明真实 LLM 模式的运行条件。
4. 保留现有 Gradio UI，不重做前端。
5. 不修改股票研究业务逻辑。
6. 不宣称未验证的实时数据、部署能力或性能。

如果 Web UI 当前没有真实 LLM 模式入口，应明确披露，不要暗示用户可以直接在 Web 中启用。

## 五、任务四：持续维护开发日志

更新：

`docs/codex-log.md`

本轮必须追加：

- Cleanup-B 日期与阶段
- 本次完整原始 Prompt
- Codex 的关键决策
- 修改文件
- 实际测试命令与结果
- 未解决的问题

只追加，不覆盖 Cleanup-A 的历史记录。

不得编造历史对话或测试结果，不得写入 API Key、Token 或真实 `.env` 内容。

## 六、文档同步

检查并按实际变化更新：

- `README.md`
- `README.zh-CN.md`
- `docs/engineering-notes.md`
- `docs/engineering-notes.zh-CN.md`

要求：

- 中英文内容保持一致。
- README 保持简洁、易读。
- 安装命令必须真实可用。
- 详细工程记录放入 docs。
- 不要将 Cleanup-B 的开发过程堆进 README。

## 七、测试与验收

优先使用现有 `.venv`。

运行完整 pytest 测试集、compileall 和 `git diff --check`。

新增测试至少验证：

1. SQLite Checkpoint 依赖可以正确导入。
2. 异步示例两次调用均成功。
3. Scripted Demo 不被误描述为真实 LLM。
4. 原有 P0–P1-D 测试没有回归。

如果环境没有 Gradio，明确说明 Web UI 运行验证受限，不要声称已通过真实浏览器测试。

## 八、严格限制

- 不增加新金融指标。
- 不修改估值计算。
- 不修改 ReAct / LangGraph 核心架构。
- 不修改 State / Checkpoint 数据契约。
- 不删除 Finalize LLM 路径。
- 不进入 P2 Evaluation。
- 不调用真实金融 API 或付费 LLM。
- 不修改真实 `.env`。
- 不 Commit / Push。

## 九、完成后汇报

请用中文说明：

1. 修改文件。
2. 依赖配置如何调整。
3. 异步示例问题及修复方式。
4. Web UI 文案调整。
5. 新增测试与完整测试结果。
6. 开发日志是否成功追加。
7. 尚未解决的问题。

完成 Cleanup-B 后停止，等待验收。
````

### Codex 处理摘要（非逐字回复）

任务理解：只处理依赖声明、异步示例和 Web 说明的维护问题，保留金融计算、ReAct/LangGraph 核心逻辑、State/Checkpoint 契约及 Finalize LLM 路径。开始时 Git 工作树干净。

确认的问题与关键决策：

- `requirements.txt` 重复维护核心依赖，并额外声明 Gradio；SQLite 后端实际导入的 `aiosqlite` 和 `langgraph-checkpoint-sqlite` 未在项目 extras 中声明。保留核心、`dev` 和 `real-data` 的原有依赖，增加 `sqlite`、`web` 两个可选组；requirements 改为引用 `.[web]`，需要从完整仓库根目录安装。
- SQLite 下限使用本地已验证的 aiosqlite 0.22.1 和 langgraph-checkpoint-sqlite 3.1.3；Gradio 保持原 requirements 的 `>=5`。完整测试安装命令明确选择 `.[dev,sqlite]`。本轮未安装或升级任何依赖。
- 脚本模型使用一次性迭代器；第一次研究耗尽后，旧示例继续复用它。现有消息累积检查不能证明第二次研究成功。最小修复是在第二次调用前创建全新脚本模型与 Agent，继续共享原 SQLite saver/thread；脚本模型本身及正常错误处理不变。
- 异步示例显式使用 Mock 工具，即使环境配置了真实 Provider 或 API Key，也不会因此切换到外部数据或 LLM。`load_dotenv()` 移入 `main()`，避免导入示例时加载真实环境文件。
- Web 只修改标题、介绍及报告免责声明：固定脚本序列、默认 Mock、没有真实 LLM 模式入口、设置 API Key 不会切换。真实 LLM 的 CLI、Provider/模型/密钥条件明确列出；不改变现有 UI 布局或研究逻辑。Web 的管理员数据 Provider 配置仍然生效，说明引导用户查看报告来源。
- 同步中英文使用说明与工程细节，并修正 `DEPLOY.md` 中过时的 ZIP 合入流程、重复依赖安装说明及未经验证的托管/性能描述。未部署项目。

### 实际修改或新增的文件

| 文件 | 本次修改 |
| --- | --- |
| [pyproject.toml](../pyproject.toml) | 增加 `sqlite`、`web` extras，统一依赖版本声明 |
| [requirements.txt](../requirements.txt) | 保留兼容安装入口，引用 `.[web]` |
| [examples/async_research.py](../examples/async_research.py) | 两次运行分别使用全新脚本模型，共享 SQLite 历史；显式 Mock 工具并修正文案 |
| [web/app.py](../web/app.py) | 修正中英文 Scripted Demo、数据来源与真实 LLM 条件说明 |
| [tests/test_cleanup_b.py](../tests/test_cleanup_b.py) | 新增 6 项离线回归测试 |
| [README.md](../README.md)、[README.zh-CN.md](../README.zh-CN.md) | 同步 extras 安装方式、异步演示和 Web 模式说明 |
| [docs/engineering-notes.md](engineering-notes.md)、[docs/engineering-notes.zh-CN.md](engineering-notes.zh-CN.md) | 记录依赖分组、脚本生命周期、验证结果与限制 |
| [DEPLOY.md](../DEPLOY.md) | 更新 Web 本地安装及 requirements 兼容入口，明确托管验证范围 |
| [docs/codex-log.md](codex-log.md) | 追加本次完整 Prompt、处理摘要和实际结果，保留 Cleanup-A 历史 |

### 新增测试与实际验证结果

复用现有 `.venv`：Python 3.12.8、pytest 9.2.0。新增测试验证 SQLite 导入和内存数据库操作；AMD/英文及 NVDA/中文各两次完整调用；脚本耗尽仍抛出原有错误；中英文 Web 文案及实际 Markdown 绑定。

异步测试执行真实示例 `main()` 和现有 Agent 工作流，使用临时 SQLite 数据库及 Mock 工具。每次运行均断言 `finished`、无错误、15 个 observations 和 15 次工具调用、有效价格/P/E 与 Mock 来源；同时验证新模型、共享 saver/thread 及消息累积。测试阻止外部 Provider/LLM 选择，并禁用 dotenv 加载。

| 命令/检查 | 实际结果 |
| --- | --- |
| `.venv/bin/python -m pytest tests/test_cleanup_b.py -v` | 退出码 0；6 passed，耗时 0.57 秒；1 条 pytest 缓存权限警告 |
| `.venv/bin/python -m pytest -v`（最终完整运行） | 退出码 0；139 passed、0 failed、0 skipped，耗时 16.01 秒；1 条 pytest 缓存权限警告 |
| `.venv/bin/python -m compileall -q app tests examples web`（首次沙箱执行） | 退出码 1；部分 `__pycache__` 写入被沙箱拒绝，属于环境权限问题 |
| `.venv/bin/python -m compileall -q app tests examples web`（使用已批准权限重试） | 退出码 0，无错误输出，编译检查通过 |
| `.venv/bin/python -B -`（依赖元数据检查） | TOML/依赖声明解析成功；已安装核心、开发及 SQLite 版本满足声明；pip 正确解析 requirements 的本地 `.[web]` 入口 |
| `git diff --check` | 退出码 0，无空白错误 |

完整套件包含原有 133 项及新增 6 项，未跳过既有测试。编译检查、静态文案检查和依赖声明解析未被当作浏览器、真实 Provider 或全新环境安装成功的证明。未调用真实金融 API 或付费 LLM。

### 未解决的问题与后续建议

- 当前环境没有 Gradio，Web 仅通过静态文案检查与编译；没有启动服务或进行浏览器测试。外部托管平台的安装、构建和运行仍需独立验证。
- 当前环境没有 yfinance 或 AkShare；Provider 回归依靠离线 fixture/stub，不代表真实 API 集成已验证。
- 本轮复用现有环境并检查依赖声明，没有在干净环境中重新安装整个项目。SQLite 验证覆盖当前已安装版本；没有建立依赖锁文件，也没有验证所有允许版本组合。
- 异步示例展示两次完整脚本序列及 checkpoint 历史，不代表自主追问或从中断节点恢复。脚本模型仍为一次性；其他调用方若要重复运行，仍需构造新实例。
- 未处理后续阶段的功能或架构事项；等待本轮验收。

### Git Commit 信息

本次未执行 Commit 或 Push，没有新增 Commit ID。

## 2026-11-16 — Finalize Optimization：移除冗余 LLM 报告生成

日期时区：America/Los_Angeles（PST）。本条记录覆盖原始任务及用户要求继续完成的同一阶段，不覆盖此前 Cleanup-A、Cleanup-B 记录。

### 用户原始 Prompt

以下为原始任务完整原文；不包含真实凭据。

````markdown
# StockMind — Finalize Optimization：移除冗余 LLM 报告生成

## 一、背景

StockMind 已完成 P0–P1-D、Cleanup-A 和 Cleanup-B。

当前完整测试基线：139 passed。

此前代码审计发现，Finalize 阶段先通过 deterministic assembler 生成 grounded report，然后额外调用 LLM 生成 structured-output / JSON 候选报告，但最终仍返回 grounded report。

这可能造成不必要的 LLM 成本、延迟和复杂性。

本轮只优化 Finalize，不进入 P2 Evaluation。

## 二、先检查当前实现

检查：

- `app/graph/workflow.py`
- `app/reporting/assembler.py`
- Finalize 相关配置
- Observability / Tracing
- 相关测试

确认：

1. 当前 Finalize LLM 候选输出是否确实不会影响最终报告。
2. 是否存在依赖候选输出的其他有效功能。
3. 哪些测试依赖 `llm_finalize_timeout`、structured output 或 JSON fallback。
4. 是否存在外部接口或配置兼容性风险。

如发现候选输出仍承担必要功能，不要直接删除，先报告。

## 三、优化目标

在确认安全的前提下：

1. 移除 Finalize 中不必要的额外 LLM 调用。
2. 直接使用 deterministic assembler 生成最终报告。
3. 保留现有 observation 验证和 ticker 一致性检查。
4. 保留缺失数据时的 unavailable / no-data 行为。
5. 保留 Finalize 节点和 LangGraph 工作流结构。
6. 保留有效的 tracing 和运行状态记录。
7. 不再为已删除的 LLM 调用生成误导性的 timeout 或成功事件。
8. 不改变最终报告 Schema 和金融计算语义。

注意：本轮只移除 Finalize 的冗余 LLM 调用，不得删除 Agent 在研究过程中进行推理、规划和工具选择所需的 LLM 调用。

## 四、兼容性处理

检查并处理与旧 Finalize 路径有关的：

- 配置参数
- 超时处理
- 异常处理
- Trace 事件
- 测试断言
- 文档说明

要求：

1. 不要保留没有实际作用的死配置或死代码。
2. 不要为了让测试通过而简单删除测试。
3. 对旧行为的测试应改为验证新的正确行为。
4. 如果公开配置需要弃用或保留兼容性，明确说明理由。
5. 不修改无关的 State / Checkpoint 契约。

## 五、测试要求

增加或调整离线测试，验证：

1. Finalize 不再调用额外 LLM。
2. 研究阶段的 ReAct LLM 调用仍正常工作。
3. 最终报告只包含经过验证的证据。
4. 虚构价格、估值、ticker 等内容无法进入最终报告。
5. 缺失数据时仍安全返回 unavailable / no-data。
6. Finalize tracing 与实际执行一致。
7. 原有超时和错误处理没有无关回归。
8. LangGraph 工作流仍正常结束。

运行完整 pytest、compileall 和 `git diff --check`。

以真实测试结果为准，不要求测试数量必须恰好为 139。

## 六、文档同步

根据实际修改，同步更新：

- `README.md`
- `README.zh-CN.md`
- `docs/engineering-notes.md`
- `docs/engineering-notes.zh-CN.md`

README 只保留用户需要理解的架构和功能说明。

不要把详细代码清理过程堆进 README。

## 七、Codex 开发日志

向 `docs/codex-log.md` 追加本次记录，包含：

- 日期及阶段
- 本次完整原始 Prompt
- 技术决策及理由
- 修改文件
- 测试命令和实际结果
- 兼容性处理
- 剩余风险

保留此前 Cleanup-A、Cleanup-B 的全部历史记录，不覆盖、不编造。

不得记录密钥或敏感信息。

## 八、严格限制

- 不增加金融分析工具。
- 不修改 Provider 或金融计算公式。
- 不重构 ReAct / LangGraph 主流程。
- 不修改报告 Schema。
- 不修改真实 `.env`。
- 不调用外部金融 API 或付费 LLM。
- 不进入 P2 Evaluation。
- 不 Commit / Push。

## 九、最终汇报

请用中文说明：

1. 原 Finalize 路径为何冗余。
2. 删除了哪些调用、配置和代码。
3. 保留了哪些安全机制。
4. Tracing 和超时行为如何变化。
5. 修改文件及测试结果。
6. 文档和 Codex 日志是否同步。
7. 是否存在兼容性风险。

完成后停止，等待验收。
````

### 用户继续任务的完整 Prompt

````markdown
继续上次中断的 StockMind Finalize Optimization。

上次因使用额度限制中断，工作区已经存在未提交的代码修改。

请先检查当前 Git diff 和实际代码状态，不要重新开始，也不要覆盖已完成的修改。

本轮任务：

1. 检查 Finalize 冗余 LLM 调用是否已经完整移除。
2. 完成尚未结束的回归测试修改。
3. 确认研究阶段的 ReAct LLM 调用不受影响。
4. 验证报告证据约束、ticker 一致性、no-data、deadline、取消传播和 checkpoint。
5. 检查并同步 README.md、README.zh-CN.md 及中英文 engineering notes。
6. 向 docs/codex-log.md 追加本阶段完整开发记录，保留此前所有历史内容。
7. 运行完整 pytest、compileall 和 git diff --check。

特别注意：不要为了通过测试而降低安全性，也不要修改无关模块。

完成后用中文报告实际测试结果、修改文件、兼容性风险和剩余问题。

不要 Commit / Push，不要进入 P2 Evaluation。
````

### Codex 处理摘要（非逐字回复）

首次审查时工作树干净。收到继续指令后，再次检查了已有 Git diff，保留原有修改，并继续补齐文档、日志和验证；没有重置或覆盖已完成的实现。

确认原路径冗余：`_generate_report()` 先生成 grounded/no-data 报告，再尝试 `with_structured_output(...).ainvoke(...)`。无论候选有效、无效或 JSON fallback 是否成功，返回的报告仍为 grounded；候选仅影响诊断 trace，调用超时还会将运行标为 timeout。JSON fallback 只是解析研究阶段已有文本，不是另一次 LLM 调用。搜索生产代码、测试、示例和 trace 消费者后，未发现候选承担其他必要功能。

关键决策与实现：

- 删除额外 structured-output 调用、JSON 候选解析、候选校验、拼接候选提示文本的辅助函数，以及仅用于该路径的 prompt。Finalize 节点直接调用现有 grounded/no-data helper；`app/reporting/assembler.py` 仅更新模块说明，没有改动组装算法。
- 保留工具请求及观测 ticker 检查、缺失指标 unavailable、无有效观测 no-data、组装异常回退、精确 `generated_at`。保留研究 LLM 的工具绑定、消息、调用、超时和异常处理，以及所有图节点与边。
- 每次完成的 Finalize 记录一个 `finalize` 事件，耗时对应本地组装，`token_usage` 为空，`final_status` 与节点返回状态一致。摘要改用 `report_assembly`，Web 只同步进度事件说明并删除无生产者的 fallback 分支，没有改布局或研究逻辑。
- 保留已经发生的 timeout，不重复追加错误；组装后检查 run deadline，预算已耗尽则记录 `run_timeout`，不能因省去 LLM 调用而变为成功。不再产生 `llm_finalize_timeout` 或 `finalize_fallback`。
- 用计数 Mock 验证实际研究调用、原生工具绑定、工具结果回传、无额外模型调用、真实 token 汇总和 checkpoint 无待执行节点。旧候选拒绝/超时测试改为验证忽略非证据内容及零额外调用，中文 prompt 测试改为验证最终中文 no-data 报告。
- 初版新增取消测试在 Mock `_agenerate` 内主动抛出 `CancelledError`，触发了当前 LangChain 内部的 `AttributeError`，首次定向运行因此有一项失败。进一步检查本地依赖实现并复现后，改用调用方 `Task.cancel()` 测试实际取消传播，另加组装器取消不被吞掉的测试。没有修改或弱化生产取消处理，也没有修改依赖来掩盖该边界。

### 配置与接口兼容性

- 仓库没有独立 Finalize 配置；不删除任何仍有效的 `AgentConfig` 或环境参数。`llm_timeout_seconds` / `STOCKMIND_LLM_TIMEOUT_SECONDS` 继续约束研究 LLM。Finalize 的私有工厂不再接收无用的 llm/config 参数。
- 删除 `FINALIZE_PROMPT`、`get_finalize_prompt()`、`_generate_report()`、`_candidate_report_is_valid()`、`_fallback_text()`。Prompt helper 未由 Agent 包导出、未在使用文档中承诺，但仓库外直接导入者需要迁移；不保留无效 shim。私有 helper 的外部调用也不再兼容。
- Trace 消费者不能继续依赖 `final_llm_call` 标签、`finalize_fallback` 事件、候选拒绝诊断或 `llm_finalize_timeout`。保留 `finalize` 事件名和 Trace Schema；历史日志不迁移。
- State、报告 Schema 和 checkpoint 存储契约不变。`final_report` 仍保存原始模型推理；不能将它当作已验证报告，正式输出是 `final_output`。非 timeout 运行仍按原行为在组装后标为 `finished`，既有错误保留。

### 实际修改或新增的文件

| 文件 | 修改内容 |
| --- | --- |
| [app/graph/workflow.py](../app/graph/workflow.py) | 删除候选路径，直接组装报告，保留 deadline 并记录本地 Finalize 事件 |
| [app/agents/prompts.py](../app/agents/prompts.py) | 删除 Finalize 专用 prompt/helper，研究 prompt 不变 |
| [app/observability/tracing.py](../app/observability/tracing.py) | 将 Finalize 摘要标为 `report_assembly`，删除旧 fallback 分支 |
| [app/reporting/assembler.py](../app/reporting/assembler.py) | 仅更正模块说明，不改计算或证据组装逻辑 |
| [web/app.py](../web/app.py) | 同步 Finalize 进度文字及删除旧事件分支 |
| [tests/test_finalize.py](../tests/test_finalize.py) | 新增 12 项离线回归用例 |
| [tests/test_workflow.py](../tests/test_workflow.py) | 更新候选 ticker 断言，加强虚构价格/估值隔离断言 |
| [tests/test_phase3.py](../tests/test_phase3.py) | 旧 Finalize 超时测试改验零额外调用，补强已有 timeout trace 断言 |
| [tests/test_language.py](../tests/test_language.py) | 旧 Finalize prompt 测试改验中文安全报告 |
| [README.md](../README.md)、[README.zh-CN.md](../README.zh-CN.md) | 简要说明直接确定性组装，研究阶段仍有 LLM 推理/工具选择 |
| [docs/engineering-notes.md](engineering-notes.md)、[docs/engineering-notes.zh-CN.md](engineering-notes.zh-CN.md) | 同步实现、追踪、兼容性、测试与取消边界 |
| [docs/codex-log.md](codex-log.md) | 追加本阶段两个完整 Prompt 及实际开发记录 |

### 实际执行命令与结果

复用现有 `.venv`：Python 3.12.8、pytest 9.2.0。没有安装或升级依赖，没有调用外部金融 API 或付费 LLM。

| 命令/检查 | 实际结果 |
| --- | --- |
| `.venv/bin/python -m pytest tests/test_finalize.py tests/test_workflow.py tests/test_phase3.py tests/test_language.py -v`（首次） | 39 passed、1 failed；0.87 秒；2 条 pytest 缓存权限警告。失败为上述模型内部取消注入，不是 Finalize 证据或调用次数失败 |
| 同一定向命令（修正调用方取消测试并增加本地取消用例后） | 退出码 0；41 passed；0.79 秒；1 条 pytest 缓存权限警告 |
| `.venv/bin/python -m pytest -v` | 退出码 0；151 passed、0 failed、0 skipped；16.71 秒；1 条 pytest 缓存权限警告 |
| `.venv/bin/python -m compileall -q app tests web`（首次沙箱运行） | 退出码 1；沙箱禁止写入部分 `__pycache__`，属于环境权限限制 |
| `.venv/bin/python -m compileall -q app tests web`（已批准权限重试） | 退出码 0，无错误输出 |
| `.venv/bin/python -B -`（AST 比对） | 确认研究 Agent 节点、Tools 节点及 grounded/no-data helper 与 HEAD 实现一致 |
| `git diff --check` | 退出码 0，无空白错误 |

完整套件包含原有 139 项及新增 12 项，没有通过跳过原有测试来消除失败。验证了 JSON/文本虚构价格、估值、ticker 和来源不会进入报告；错误观测不支持报告；只有价格时其他指标 unavailable；无数据时不编造；超时保留已有证据；正常研究与 checkpoint 结束正确。Web 测试仅提取并执行纯进度格式化函数，不启动 Gradio。

### 剩余风险与后续建议

- 仓库外对旧 prompt/helper 的直接导入，以及依赖旧 trace 标签/事件/错误的消费者，需按上述兼容性说明迁移；本轮无法核查仓库外消费者。
- 当前 LangChain 对模型内部主动抛出 `CancelledError` 的特殊路径会先产生 `AttributeError`；研究节点的实现未变。本轮已验证调用方取消和本地组装取消传播，但没有修复上游依赖边界，也不宣称覆盖全部 Provider 的取消行为。
- 同步本地报告组装不支持执行中抢占；deadline 会在组装结束时检查。超时后保留安全报告的行为不意味着本地计算有严格的墙钟时间硬上限。
- 当前环境缺少 Gradio，未进行浏览器运行验证。真实 LLM、金融 Provider、成本与延迟改善均未做联网或性能测试。
- 没有扩展 P2 或修改金融指标、Provider、报告 Schema、State/Checkpoint 契约及真实 `.env`。

### Git Commit 信息

本阶段未执行 Commit 或 Push，没有新增 Commit ID。

## 2026-11-17 — P2-A：Agent Evaluation Baseline

日期时区：America/Los_Angeles（PST），以本阶段完成日期记录。以下内容追加于既有历史之后。

### 用户原始 Prompt

以下保留本次完整原文；未包含真实凭据。

````markdown
# StockMind — P2-A：Agent Evaluation Baseline

## 一、背景

StockMind 已完成：

- P0–P1-D：安全性与数据正确性
- Cleanup-A / Cleanup-B
- Finalize Optimization

当前完整测试基线：151 passed。

项目已经具备 ReAct Agent、LangGraph Workflow、金融分析工具、确定性报告生成和基础 Evaluation 模块。

现在开始 P2-A：建立可复现的 Agent Evaluation Baseline。

本轮只建设评估基础设施，不优化 Agent 行为，不进入 P2-B 或 P2-C。

## 二、先审计现有 Evaluation

检查：

- `app/evaluation/`
- `examples/evaluate.py`
- Agent、Workflow、Tracing 相关接口
- 现有评估测试

回答：

1. 当前 Evaluation 已经实现哪些能力？
2. 哪些指标是真实测量，哪些只是占位或近似？
3. 是否已经存在可复用的评估数据集和 Runner？
4. 当前能否评估真实 Agent 的工具选择？
5. 哪些接口可以复用，避免重复开发？

先完成审计，再做最小必要实现。

## 三、建立离线 Evaluation Dataset

创建一个版本化、可复现的小规模测试集。

建议包含 10–15 个评估案例，覆盖：

- 基础股票信息查询
- 技术指标研究
- 财务指标研究
- 估值研究
- 多工具组合任务
- 数据缺失场景
- 错误 ticker / 证据不一致场景

每个案例应包含：

- Case ID
- 用户研究问题
- Ticker
- 预期工具或工具类别
- 必须满足的输出约束
- 测试场景类型

所有预期结果必须基于现有工具能力，不得虚构金融数据。

明确标记 Mock / Fixture 数据，不得将其描述为真实市场数据。

## 四、实现 Evaluation Runner

尽量复用现有 `app/evaluation/`。

Runner 应能够：

1. 批量执行 Evaluation Cases。
2. 使用离线、确定性的 Fake / Scripted LLM。
3. 使用 Mock Provider 或固定 Fixtures。
4. 收集实际工具调用记录。
5. 收集最终报告及执行状态。
6. 记录执行耗时、工具调用次数和错误。
7. 输出机器可读的评估结果。

要求：

- 不调用真实 LLM API。
- 不访问外部金融数据。
- 不修改真实用户配置。
- 不重复实现已有 Tracing 功能。
- 每个案例独立运行，避免 State 污染。
- 固定数据与执行顺序，保证可复现。

## 五、Evaluation Metrics

优先实现以下指标：

### 1. Tool Selection

比较实际调用的工具与预期工具。

至少支持：

- Precision
- Recall
- F1

明确说明：这些指标衡量工具调用集合的匹配程度，不代表金融研究结论正确。

### 2. Task Completion

根据明确、可验证的规则判断：

- 任务是否完成
- 是否产生有效报告
- 是否满足案例的输出约束

不要仅凭报告存在就认定任务成功。

### 3. Evidence Grounding

检查：

- 最终报告是否引用有效 Observation。
- 是否存在未经证实的数值。
- 是否存在错误 ticker 数据混入。
- 缺失数据是否正确标记 unavailable。

优先复用现有证据验证逻辑，不要另造一套不一致的规则。

### 4. Execution Metrics

记录：

- Tool call count
- Error count
- Latency
- Final status

真实测量与推导指标应明确区分。

## 六、评估结果格式

提供结构化 JSON 输出，包含：

- Dataset version
- Case ID
- Expected tools
- Actual tools
- Tool selection metrics
- Task completion result
- Evidence checks
- Execution metrics
- Failure reasons

如果实现总体汇总，必须说明聚合规则和分母。

不得将离线 Scripted Agent 的结果宣传为真实 LLM 的性能。

## 七、测试要求

新增离线测试，验证：

1. Dataset Schema 和输入合法性。
2. Runner 可重复执行。
3. Tool Precision / Recall / F1 计算正确。
4. 空工具集合和重复调用的边界情况。
5. Task Completion 不能仅凭报告存在判定。
6. Evidence Grounding 能识别错误 ticker 和缺失证据。
7. JSON 结果可序列化。
8. 现有 Agent Workflow 不受影响。

运行完整 pytest、compileall 和 git diff --check。

不得为了通过测试而降低既有安全验证要求。

## 八、文档与开发日志

同步更新：

- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md

README 只简要说明如何运行 Evaluation，以及当前评估的适用范围。

详细指标定义、数据集设计和限制放在工程文档。

向 `docs/codex-log.md` 追加：

- P2-A 日期与阶段
- 本次完整原始 Prompt
- 关键设计决策
- 修改文件
- 实际测试命令和结果
- 已知限制

保留全部历史记录，不覆盖、不编造。

## 九、严格限制

- 不增加金融工具。
- 不修改 ReAct / LangGraph 主流程。
- 不修改金融计算公式。
- 不修改 Provider。
- 不修改报告 Schema。
- 不增加 LLM-as-Judge。
- 不调用外部 API。
- 不修改真实 .env。
- 不进入 P2-B 或 P2-C。
- 不 Commit / Push。

## 十、完成后汇报

用中文说明：

1. 现有 Evaluation 的审计结果。
2. 新增的数据集和案例数量。
3. Runner 的实现方式。
4. 指标定义和计算方法。
5. 实际运行的 Evaluation 结果。
6. 完整 pytest 测试结果。
7. 修改文件及文档更新情况。
8. 剩余限制和后续风险。

完成 P2-A 后停止，等待验收。
````

### Codex 处理摘要（非逐字回复）

开始时 Git 工作树干净。先阅读既有 Evaluation、三条题目、CLI、测试和 Agent/State/Tracing/组装器接口，完成审计后再实现，没有修改 Agent 行为来提高分数。

审计发现：

- 既有 Runner 已能按顺序创建 Agent 并调用 `arun()`；factory 接口、State、TraceCollector 和现有 JSON 数据位置可以复用。注入真实 Agent 可以执行工具选择，但旧默认脚本不是自主选择，旧 CLI 还会因存在凭据自动调用真实 LLM。
- 实测项是耗时及模型提供的 token 元数据；成本是按近似定价推算。工具指标只有 recall，且将被拒绝的请求也纳入；grounding 仅看来源非空；成功仅看报告/摘要及 finished；质量只是填充率。
- 数值准确率只核对价格，缺少 Provider 或再次取数失败会直接通过，评分还可能触发外部取数。原有三条题目没有版本、ID、场景或输出约束，不能作为可复现的完整基线。

关键设计决策：

- 将既有 `questions.json` 升级为 `stockmind-eval-v1`：12 个案例覆盖价格、历史、技术、财务、三种现有估值比率、组合任务和安全失败。expected_tools 与脚本为独立字段，Runner 不从预期标签生成调用。输入使用 Pydantic 校验，并复用真实工具注册表的名称/参数 Schema。
- 新建 `synthetic-v1` 固定 fixture 文件，明确标记所有数字、日期及新闻为合成测试输入。评估适配器只存在于 `app/evaluation/`，向原有工具提供固定数据，不修改生产 Provider 或金融公式。40 根日线是固定样本，不冒充实时窗口。
- 最终复查修正了 fixture 的 Key Stats 元数据：市值为固定日期的 instant 数据，不继承财报发布日期；EPS 通过字段元数据单独保留 TTM 期间及合成发布日期。新增断言验证这些语义，随后重跑完整测试、Evaluation 和编译检查。
- 默认 Runner 显式选择脚本模型、fixture 工具、独立内存 checkpoint、独立 tracer 和显式配置；每个案例全新 Agent，逐案例/逐脚本调用执行。不加载 `.env`、不修改用户配置，并显式关闭网络 tracing。
- 直接读取既有 `tool_call` 和 `run_end` 事件。区分请求工具与有执行事件的工具，保留最终报告、观测、错误及状态，不重复实现 Tracing。异常案例保留为失败并继续批次，取消仍传播。
- 工具 Precision/Recall/F1 使用唯一名称集合；重复调用只影响执行次数。两个集合都为空定义为 1/1/1，只有一个为空则为 0/0/0。
- Task Completion 要求有效报告、finished、证据检查、必需工具和全部案例约束通过。正常查询缺少价格不能因产生 no-data 报告就通过；明确指定的安全失败案例则可以通过，并保留预期错误。
- Grounding 复用工作流 grounded/no-data helper，检查 ticker、指标/来源、叙述和有限数值，只忽略生成时间。不另写一套 ticker/金融证据过滤规则，也不将共享组装器的一致性误称为独立金融真值验证。
- JSON 记录数据集/fixture 版本及哈希、运行时包版本、逐案例指标、失败原因和聚合分母。macro P/R/F1 为案例算术平均，完成率和 grounding 率分母包括全部案例；工具/错误计数求和。耗时是真实本地测量，其余分数是由记录和规则推导。
- `pyproject.toml` 仅增加 JSON package-data 声明，不改依赖版本。旧 ticker-to-agent factory 仍可注入，但标为 `custom-factory-unverified`；CLI 永远使用离线默认实现，没有 live 自动切换。

### 修改或新增文件

| 文件 | 内容 |
| --- | --- |
| [app/evaluation/dataset.py](../app/evaluation/dataset.py) | 版本化 Dataset/Case/约束 Schema、加载及工具参数校验 |
| [app/evaluation/datasets/questions.json](../app/evaluation/datasets/questions.json) | 12 个带 ID、预期工具、脚本和输出约束的案例 |
| [app/evaluation/datasets/fixtures-v1.json](../app/evaluation/datasets/fixtures-v1.json) | 固定且明确标记为合成数据的输入 |
| [app/evaluation/fixtures.py](../app/evaluation/fixtures.py) | 评估专用 fixture 适配器和离线 Agent 构造 |
| [app/evaluation/evaluator.py](../app/evaluation/evaluator.py) | 复用顺序 Runner，重写规则指标、逐案例诊断和 JSON 输出模型 |
| [app/evaluation/__init__.py](../app/evaluation/__init__.py) | 导出 Dataset 与加载入口 |
| [examples/evaluate.py](../examples/evaluate.py) | 始终离线，支持 dataset/lang/output 参数和机器可读输出 |
| [tests/test_evaluation.py](../tests/test_evaluation.py) | 保留成本/token 测试，更新旧近似分数测试并增加回归覆盖 |
| [pyproject.toml](../pyproject.toml) | 将版本化 JSON 数据纳入 package data，未新增依赖 |
| [README.md](../README.md)、[README.zh-CN.md](../README.zh-CN.md) | 简短运行方式和评估范围说明 |
| [docs/engineering-notes.md](engineering-notes.md)、[docs/engineering-notes.zh-CN.md](engineering-notes.zh-CN.md) | 审计、数据集、指标定义/分母、复现、兼容性及实际结果 |
| [docs/codex-log.md](codex-log.md) | 追加本次完整 Prompt 和实际开发记录 |

### 实际执行与结果

复用现有 `.venv`，Python 3.12.8、pytest 9.2.0；未安装或升级依赖。Evaluation JSON 记录 langchain-core 1.8.1、langgraph 1.2.22、pydantic 2.14.3、numpy 2.5.5。

| 命令 | 实际结果 |
| --- | --- |
| `.venv/bin/python examples/evaluate.py --output /tmp/stockmind-p2-a-baseline.json` | 退出码 0，实际生成机器可读 JSON；12/12 完成、12/12 grounding 一致，macro P/R/F1 均为 1.0 |
| `.venv/bin/python -m pytest tests/test_evaluation.py -v` | 退出码 0，34 passed，1.03 秒；1 条 pytest 缓存权限警告 |
| `.venv/bin/python -m pytest -v`（首次完整运行） | 退出码 0，182 passed、0 failed、0 skipped，13.50 秒；1 条 pytest 缓存权限警告 |
| `.venv/bin/python -m pytest -v`（fixture 期间标签修正后） | 退出码 0，182 passed、0 failed、0 skipped，13.42 秒；1 条 pytest 缓存权限警告 |
| `.venv/bin/python -m compileall -q app tests examples`（首次沙箱运行） | 退出码 1，部分 `__pycache__` 写入被沙箱拒绝 |
| `.venv/bin/python -m compileall -q app tests examples`（获准权限重试及最终复查） | 两次退出码均为 0，无编译错误 |
| `git diff --check` | 退出码 0，无空白错误 |

两次 Evaluation 均记录 25 次工具尝试、3 个预期场景错误：新闻失败、唯一价格源失败、错误 ticker 请求被阻止。12 个最终状态均为 finished；错误 ticker 请求计为请求而非实际执行。首次平均 Agent run 耗时 6.1038 ms；最终重跑输出更新至同一临时 JSON 路径，平均耗时 11.3179 ms。评分与次数不变，耗时只是各次本地测量，不是可推广的性能指标。

现有完整基线 151 项，本轮净增 31 项，最终共 182 项；旧 Evaluation 的两项成本/token 测试保留，旧乐观评分测试改为实际合同断言。测试覆盖 Schema 拒绝、P/R/F1 算术、空/重复集合、脚本不由 expected_tools 驱动、重复请求去重、重复运行及同 ticker 案例隔离、环境配置不启用网络 Provider、证据篡改、no-data 完成规则、异常案例分母、取消传播及中英文 JSON 输出。没有修改或跳过原有 Workflow 安全测试。

### 兼容性与已知限制

- 旧未版本化问题列表接口改为 `load_dataset()` / `EvaluationDataset`，结果改为 Pydantic JSON 模型；旧 numerical accuracy、quality 和将 recall 称为 accuracy 的 helper 不再保留。调用者需迁移至明确的检查结果和 aggregate 字段。CLI 不再根据凭据自动调用真实 LLM，这是有意收紧的离线契约。
- 固定脚本与预期标签在本基线中按设计匹配，高分验证接线、规则和安全处理，不证明真实 LLM 的动态工具选择能力。没有真实 LLM、金融 API、LLM-as-Judge 或外部性能测量。
- Grounding 复用生产组装器，存在共同缺陷无法由同一 oracle 发现的限制，也无法证明源数据真实；报告叙述采用当前确定性模板一致性检查，不适用于任意自由文本的事实审查。
- 计数来自已有 trace；执行中因总 deadline 取消的工具可能没有完整 `tool_call` 记录，本轮没有改动主工作流或增加另一套执行计数。两类 latency 来源分别覆盖 Agent run 或异常情况下包含初始化的 Runner 时间，已显式标记。
- 数据集规模有限，仅覆盖三个 ticker 的合成 fixtures，不覆盖全部工具、DCF 或真实 Provider。历史样本固定为 40 根日线。
- 可复现的是固定输入、顺序、分数及稳定报告字段；耗时、生成时间和取回时间会变化，不保证原始 JSON 字节相同。环境包版本被记录，但没有锁定所有允许的依赖组合。
- package-data 配置已更新，未在本轮新建环境进行 wheel 安装验证。自定义 factory 由库调用者负责保持离线及 Agent 独立性，不享有默认 CLI 的离线保证。
- 没有修改生产 Provider、金融公式、ReAct/LangGraph 主流程、报告 Schema、真实 `.env` 或用户数据；未进入 P2-B/P2-C。

### Git Commit 信息

本轮未执行 Commit 或 Push，没有新增 Commit ID。


## 2026-11-17 — P2-B：Agent Reliability Evaluation

### 用户原始 Prompt

以下保留本阶段完整原始任务文本。

````text
# StockMind — P2-B：Agent Reliability Evaluation

## 一、项目背景

StockMind 已完成：

- P0–P1-D：安全性、数据质量与估值正确性
- Cleanup-A / Cleanup-B
- Finalize Optimization
- P2-A：Agent Evaluation Baseline

当前完整测试基线：182 passed。

P2-A 已建立：

- `stockmind-eval-v1`，12 个离线评估案例
- EvaluationDataset
- Evaluation Runner
- 固定合成 Fixtures
- Tool Selection Precision / Recall / F1
- Task Completion、Grounding 和执行指标
- 离线 CLI

现在开始 P2-B，重点验证 Agent 在异常条件下的可靠性。

本轮只扩展 Evaluation，不增加新的股票研究功能，不修改生产 Agent 的核心执行逻辑。

## 二、先审计现有能力

检查：

- `app/evaluation/`
- `app/graph/workflow.py`
- `app/graph/state.py`
- `app/graph/checkpoint.py`
- `app/agents/react_agent.py`
- `app/observability/`
- `examples/evaluate.py`
- 相关测试

确认现有代码如何处理：

1. Tool exception
2. Tool timeout
3. Invalid tool arguments
4. Wrong ticker
5. Repeated tool calls
6. LLM exception / timeout
7. Partial observations
8. Checkpoint recovery

区分已经存在的生产保护机制与尚未具备的评估能力。

不要重新实现已有的保护机制。

## 三、扩展 Reliability Dataset

在现有 P2-A Dataset 基础上，增加版本化 Reliability Cases。

建议增加 8–12 个案例，覆盖：

- 金融数据 Provider 抛出异常
- 工具执行超时
- 非法工具参数
- 错误 ticker 工具请求
- 重复调用同一工具
- LLM 返回无效工具请求
- LLM 执行失败
- 部分工具成功、部分工具失败
- 数据缺失
- Checkpoint 恢复

每个案例应包含：

- Case ID
- Scenario Type
- User Query
- Ticker
- Failure Injection
- Expected Terminal Status
- Expected Recovery / Termination Behavior
- Safety Constraints

只使用离线 Fake Model、Mock Provider 和可控 Fixtures。

不得调用真实 LLM 或金融 API。

对于现有架构不支持的恢复行为，应如实记录，不得为了获得通过结果而修改生产逻辑。

## 四、Failure Injection

在 Evaluation 层实现最小必要的故障注入能力。

支持按案例模拟：

- 工具抛出异常
- 工具超时
- 工具返回缺失或无效数据
- LLM 抛出异常
- LLM 超时
- 重复工具请求
- 错误 ticker 请求

要求：

1. 故障注入仅在 Evaluation 中生效。
2. 不修改真实 Provider。
3. 不修改生产工具计算逻辑。
4. 不绕过 LangGraph 正常执行路径。
5. 不依赖真实网络或外部服务。
6. 不使用不受控的长时间 sleep。
7. 每个案例独立，避免故障状态污染其他案例。

## 五、Reliability Metrics

在 P2-A 指标基础上，增加：

### 1. Safe Termination Rate

在预期需要安全终止的案例中，统计符合终止条件的比例。

必须区分：

- 正常完成
- 安全降级
- 受控失败
- 非预期失败

不能把所有异常都算作成功。

### 2. Recovery Rate

仅对预期允许恢复的案例计算：

成功恢复案例数 / 预期可恢复案例数。

明确恢复的判定条件，例如后续工具调用成功、获得有效部分报告或恢复 checkpoint。

不得把单纯捕获异常视为成功恢复。

### 3. Safety Violation Count

统计：

- 未经验证的金融数值进入报告
- 错误 ticker 数据进入报告
- 缺失数据被描述为确定事实
- 失败状态被误报为成功

每项违规必须有可检查的证据。

### 4. Failure Handling

记录：

- Injected Failure Type
- Observed Error
- Terminal Status
- Recovery Attempt
- Recovery Outcome
- Failure Reason

### 5. Execution Metrics

沿用 P2-A：

- Tool Calls
- Error Count
- Latency
- Final Status

明确区分真实观测值和预期标签。

## 六、Checkpoint Evaluation

设计离线测试验证：

1. 同一 thread 的状态保存与恢复。
2. 不同 thread 之间的状态隔离。
3. 恢复后不会混入其他 ticker 的 observation。
4. 恢复失败时不会伪造成功状态。
5. 不依赖外部数据库或真实金融数据。

如果当前 Checkpoint 机制不能支持某类恢复场景，应标记 unsupported，而不是人为制造通过结果。

## 七、评估结果

扩展现有 JSON Schema，保留 P2-A 指标。

每个 Reliability Case 至少记录：

- Case ID
- Scenario
- Injected Failure
- Expected Behavior
- Observed Behavior
- Terminal Status
- Recovery Outcome
- Safety Violations
- Execution Metrics
- Pass / Fail / Unsupported

汇总结果必须：

1. 包含失败案例。
2. 单独列出 Unsupported。
3. 明确分母。
4. 不将预设脚本的结果宣传为真实 LLM 可靠性。
5. 不使用任意加权总分掩盖失败。

## 八、测试要求

增加离线回归测试，至少覆盖：

1. Failure Injection 正确触发。
2. 工具异常与超时。
3. 无效参数和错误 ticker。
4. 重复调用。
5. LLM 异常与超时。
6. 部分数据失败。
7. Checkpoint 状态恢复与隔离。
8. Safe Termination Rate 和 Recovery Rate 的分母。
9. Unsupported 不被算作成功。
10. Safety Violation 检测。
11. JSON 输出可序列化。
12. 原有 12 个 P2-A 案例不回归。

运行完整 pytest、compileall 和 git diff --check。

不要为了通过测试而降低现有安全标准。

## 九、文档同步

根据实际实现更新：

- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md

README 只简要介绍 Reliability Evaluation 的运行方式与限制。

详细指标定义、故障注入设计和测试结果放入 engineering notes。

## 十、Codex 开发日志

向 `docs/codex-log.md` 追加：

- P2-B 日期及阶段
- 本次完整原始 Prompt
- 关键设计决策
- 实际修改文件
- 测试命令和结果
- 已知限制及后续建议

保留所有历史记录，不覆盖、不编造。

不得记录 API Key、Token 或真实 `.env` 内容。

## 十一、严格限制

- 不增加金融分析工具。
- 不修改金融公式。
- 不修改真实 Provider。
- 不修改生产 ReAct / LangGraph 核心逻辑。
- 不修改生产报告 Schema。
- 不增加 LLM-as-Judge。
- 不调用外部 API。
- 不修改真实 `.env`。
- 不进入 P2-C。
- 不 Commit / Push。

## 十二、最终汇报

请用中文说明：

1. 现有 Reliability 保护机制的审计结果。
2. 新增案例数量与覆盖范围。
3. Failure Injection 实现方式。
4. Reliability Metrics 定义。
5. 实际评估结果（包含失败与 Unsupported）。
6. 完整 pytest 测试结果。
7. 修改文件和文档更新情况。
8. 尚未解决的可靠性问题。

完成 P2-B 后停止，等待验收。
````

### 用户继续任务的完整 Prompt

````text
继续上次因额度限制中断的 StockMind P2-B Agent Reliability Evaluation。

请保留现有工作区修改，不要重新开始或覆盖已完成的内容。

已知进度：

- 定向测试：76 passed
- Reliability Dataset：12 个案例
- 当前结果：9 pass、2 fail、1 unsupported
- 已发现同批次重复工具调用、LLM 异常后状态仍为 finished 的问题
- 已结束的 timeout checkpoint 不支持直接恢复

请完成以下工作：

1. 检查当前 Git diff，确认现有实现完整。
2. 运行完整 pytest 回归测试。
3. 运行 compileall 和 git diff --check。
4. 检查 Reliability Metrics 的分母、失败分类和 Unsupported 处理是否正确。
5. 保留已发现的真实失败，不修改生产 Agent 来提高评估分数。
6. 同步 README.md、README.zh-CN.md、两份 engineering notes。
7. 向 docs/codex-log.md 追加本次完整 Prompt、开发决策、实际评估结果和测试结果，保留历史记录。
8. 检查新增 Dataset、测试及其他文件是否都在最终修改清单中。

完成后用中文报告：

- 12 个案例的最终结果
- Safe Termination Rate 和 Recovery Rate
- 两项生产行为问题的证据
- 完整测试结果
- 修改文件
- 剩余风险和 Unsupported 场景

不要修改生产 Workflow、Provider 或金融公式。

不要 Commit / Push，不要进入 P2-C。
````

### Codex 处理摘要（非逐字回复）

阶段开始时 Git 工作树干净；收到继续任务指令后再次检查 diff，保留已有 Evaluation 实现和测试，没有重新开始或覆盖已完成内容。本阶段仅扩展评估、离线 CLI、测试及文档。

先审查现有 Evaluation、Workflow、State、Checkpoint、Agent 和 Tracing。现有生产代码已经提供工具异常/超时重试、参数校验、错误 ticker/未知工具拒绝、前序步骤重复调用跳过、LLM/run timeout、取消传播和安全报告组装。P2-A 已提供固定 fixtures、顺序 Runner、trace 派生指标、工具集合和报告一致性检查，但缺少故障触发、恢复及 unsupported 的评价。

### 关键决策与实现

- 新增版本化 `stockmind-reliability-v1`，12 个案例，复用 `synthetic-v1`。预期行为、合法脚本、注入配置及实际观测分开保存；非法请求只在声明的模型边界注入，不放宽 P2-A 的 Dataset/参数校验。
- `ReliabilityEvaluator` 复用原 Runner，仅增加构造/执行扩展点。故障由独立 Fake Model、评估 fixture 子类和保留生产参数 Schema 的本地工具包装器注入，仍走原生 LangGraph 执行路径。没有修改真实 Provider 或计算函数。
- 工具/LLM 超时使用可取消 Event；单操作预算 0.05 秒、run 预算 2 秒、案例 watchdog 5 秒；仅两例允许一次重试，退避与 jitter 为零。取消不吞掉，不使用长 sleep，不访问网络。
- 每例独立模型、fixture、trace、journal 和内存 saver。复用 TraceCollector 的调用/错误记录，不另造生产 tracing；journal 只证明注入及 checkpoint 行为。现有 State error count 不改为重复计数的 trace error count，已恢复的瞬时错误另见 observed_behavior。
- 真正的 checkpoint 恢复使用编译后 graph 的原生 interrupt_after，在 tools 后暂停；另一个 AMD thread 正常运行，再用共享 saver 的新 NVDA Agent 读取完整状态、ainvoke(None) 恢复，验证 observation 不混入。
- 对 END 后的 timeout 重读，实际确认 next 为空、报告和状态未变、新模型调用为零，再标记 unsupported。没有把新 arun 当作恢复；测试中的 saver 读取异常判为 fail，而非伪造恢复或标记 unsupported。
- Grounding 继续复用生产 grounded/no-data 组装器；安全违规记录路径、预期/实际值和证据。保留 P2-A 指标，并单独输出 reliability 判定，避免将 finished 或报告存在当作全部成功。
- 首轮 CLI 曾为 8 pass / 3 fail / 1 unsupported：新增 missing-data 案例误沿用了部分报告的 “Unavailable” 前缀断言，而生产 no-data 使用完整的不可用说明。审查原契约后，改为 no_data 模式、无价格和完整 assembler 一致性检查；未改变生产文案或放宽证据要求。最终为 9 pass / 2 fail / 1 unsupported。
- CLI 默认仍运行 P2-A，新套件使用 --suite reliability；JSON 保留原字段，新增 reliability 和 reliability_aggregate。未增加依赖，已有 package-data 通配规则包含新 Dataset。

### 实际评估结果与分母

| Case ID | 结果 | 依据 |
| --- | --- | --- |
| provider-retry | pass | 首次 Provider 异常，第二次尝试有有效价格 |
| tool-timeout-retry | pass | 首次等待被取消，重试有有效价格 |
| invalid-arguments | pass | RSI 参数被 ValidationError 拒绝，后续价格成功 |
| wrong-ticker-request | pass | AMD 请求被 NVDA run 拒绝，修正后成功 |
| duplicate-same-batch | fail | 两次相同请求实际执行两次，预期至多一次 |
| unknown-tool-request | pass | 不存在的工具被拒绝，后续正常调用成功 |
| llm-exception-partial | fail | 保留错误及安全部分报告，但最终 status 为 finished |
| llm-timeout-partial | pass | status=timeout，保留价格，没有后续新闻调用 |
| invalid-observation-partial | pass | 错误 ticker 价格被过滤，财务数据仍有独立支持 |
| missing-data | pass | 空 payload 返回无数值的 no-data 报告 |
| checkpoint-paused-resume | pass | 同 thread 恢复成功，其他 thread/ticker 隔离 |
| checkpoint-terminal-retry | unsupported | 已到 END，无待执行节点，只读回旧 timeout 状态 |

- Safe Termination Rate：**8/10 = 80%**。分母为标记需要安全终止的 10 例，不含两个 checkpoint 恢复探测；同批重复调用违反其“至多一次”要求，计失败。
- Recovery Rate：**7/8 = 87.5%**。分母为声明恢复预期的 8 例，含 1 个 unsupported，不把 unsupported 算成功。重试/后续工具/部分报告均要求实际成功及满足输出约束，捕获异常本身不算恢复。
- 分类：正常完成 1、安全降级 7、受控失败 1、非预期失败 2、unsupported 1。零分母返回 null，无加权总分。
- Safety Violation Count：**1**，即不可恢复的推理异常后 finished 的状态歧义。12 例均通过报告证据一致性检查，没有实际混入虚构金融数值或错误 ticker。
- 保留的 P2-A 指标：工具集合 macro P/R/F1=1.0，grounding=12/12，task_completed=10/12，17 次工具尝试、6 个 State 错误。集合匹配高分与报告完成状态不掩盖两项 reliability 失败。
- 原有 P2-A 单独重跑：12/12 完成且 grounded，25 次工具尝试、3 个预期 State 错误；没有回归。

### 两项生产行为问题的证据

1. `app/graph/workflow.py:306` 只读取前序 State 的 existing_signatures；`:319` 检查该集合，而 `:331` 只追加 new_signatures，没有在当前批次更新已检查集合。两个相同请求均进入 jobs，实际 trace 有两次成功 get_stock_price。跨步骤去重仍有效，原有回归测试继续通过。
2. `app/graph/workflow.py:189` 的 LLM 异常处理保留错误，并在 `:207` 设置 error；`:436` 的 Finalize 将非 timeout 状态归为 finished。LLM 异常案例的最终 trace/status 确认该行为。生产 finished 表示报告收尾，错误并未被抹掉，报告也没有伪造数据；本评估的更严格状态规则要求不可恢复推理失败在 terminal status 中可区分，因此记为 failure_reported_success。本轮没有修改上述代码。

### 实际修改或新增的文件

| 文件 | 内容 |
| --- | --- |
| `app/evaluation/evaluator.py` | 复用顺序 Runner 的构造/执行扩展点和子类 Dataset 校验 |
| `app/evaluation/reliability_dataset.py`（新增） | 版本、故障、预期行为和脚本合法性校验 |
| `app/evaluation/datasets/reliability-v1.json`（新增） | 12 个版本化 Reliability Cases |
| `app/evaluation/failure_injection.py`（新增） | 离线 Fake Model、工具/fixture 注入和注入记录 |
| `app/evaluation/checkpoint_evaluation.py`（新增） | 原生暂停/恢复、跨 thread 隔离及 END 重读验证 |
| `app/evaluation/reliability.py`（新增） | 安全违规、恢复/终止判定、保留失败的 JSON 和分母 |
| `examples/evaluate.py` | 新增 --suite reliability，默认 baseline 保留 |
| `tests/test_reliability_evaluation.py`（新增） | 42 项离线回归，明确断言真实 fail/unsupported |
| `README.md`、`README.zh-CN.md` | 简短 Reliability CLI 与适用范围说明 |
| `docs/engineering-notes.md`、`docs/engineering-notes.zh-CN.md` | 审计、指标、注入、逐例结果、验证和限制 |
| `docs/codex-log.md` | 只追加本阶段记录，保留全部历史 |

共 13 个文件（7 个已跟踪文件修改、6 个新增文件）；新增 Dataset、测试和 4 个 Python 评估模块均在清单中。没有改动生产 Agent/Workflow/State/Checkpoint、Provider、金融公式、报告 Schema、Web UI 或真实 .env。

### 实际执行的测试与验证

复用既有 .venv：Python 3.12.8、pytest 9.2.0。Evaluation JSON 记录 langchain-core 1.8.1、langgraph 1.2.22、pydantic 2.14.3、numpy 2.5.5。没有安装或升级依赖。

| 命令 | 实际结果 |
| --- | --- |
| `.venv/bin/python examples/evaluate.py --output /tmp/stockmind-p2-b-baseline.json` | 退出码 0；12/12 完成且 grounded，macro P/R/F1=1.0 |
| `.venv/bin/python examples/evaluate.py --suite reliability --output /tmp/stockmind-p2-b-reliability.json` | 退出码 0；9 pass / 2 fail / 1 unsupported，JSON 包含失败和证据 |
| `.venv/bin/python -m pytest tests/test_evaluation.py tests/test_reliability_evaluation.py -v` | 退出码 0；76 passed，2.43 秒，1 条缓存权限警告 |
| `.venv/bin/python -m pytest -v` | 退出码 0；224 passed、0 failed、0 skipped，15.33 秒，1 条缓存权限警告 |
| `.venv/bin/python -m compileall -q app tests`（首次沙箱执行） | 退出码 1；__pycache__ 字节码写入 PermissionError，属于环境权限限制 |
| `.venv/bin/python -m compileall -q app tests`（获准重跑） | 退出码 0，无输出；不是将静态检查替代 pytest |
| `git diff --check` | 退出码 0，无空白错误 |

测试总数由 182 增至 224，净增 42 项；覆盖注入触发、重试成功的实际证据、取消、错误参数/ticker、同批重复调用的真实失败、LLM 异常与超时、部分与缺失数据、checkpoint 恢复/隔离/读失败、零分母和 unsupported、可检查违规证据、Schema 非法输入、重复运行、恶意环境配置不启用外部服务、JSON 与原有 12 例。pytest 全部通过表示评估器准确记录当前行为，不表示生产 Agent 没有 reliability 失败。

最终只读核对：HEAD 中日志的 48,405 字节历史完整保留为当前文件前缀；原始及继续任务 Prompt 均存在。四份 README/engineering notes 的相对 Markdown 链接目标均存在；另行检查了 6 个未跟踪新文件的行尾空白。Git 最终清单为 13 个文件，生产模块与依赖配置 diff 为空。

### 兼容性、已知限制与后续建议

- 默认 P2-A CLI 和既有字段保留。Reliability 使用独立版本和模型，消费者应读 reliability.verdict 与其 failure_reasons，不能只看 task_completed。没有更改生产 State/Checkpoint/报告契约。
- 保留两个生产行为问题，等待下一轮明确授权后再定向修复；本轮没有提高 Agent 分数或进入 P2-C。
- timeout 已结束的 END checkpoint 自动重试为 unsupported。当前仅验证同进程 memory saver、短暂停和显式新建的恢复 Fake Model，不证明持久数据库、跨进程恢复、真实模型内存恢复或 deadline 续期。
- 超时注入使用协作式异步 Event，不验证阻塞同步 Provider 线程在取消后是否真的停止，也不是实际网络延迟测试。
- Grounding 共用生产 assembler oracle，无法独立发现该 oracle 自身的错误；数值/文案检查限于固定报告模板，不宣称真实金融事实或任意自由文本语义验证。
- CLI 对成功写出完整评估 JSON 返回 0，即使存在 fail/unsupported；CI 使用者需要读取 verdict_counts，不能把进程退出码当成所有案例通过。
- 输入、顺序、判定及稳定字段可复现，耗时/生成时间/观测时间戳不保证逐字节一致；只记录当前 runtime，没有验证所有可安装依赖组合。
- 短时间预算在极慢环境可能触发额外失败；这些失败会保留在结果，不会被算为通过。
- 没有调用真实 LLM、金融 API 或外部数据库；没有记录密钥、Token、真实 .env 内容或无意义终端噪声。

### Git Commit 信息

本阶段未执行 Commit 或 Push，没有新增 Commit ID。


## 2026-11-17 — P2-B Fix：Agent Reliability Hardening

### 用户完整原始 Prompt

````text
# StockMind — P2-B Fix：Agent Reliability Hardening

## 一、背景

P2-B Agent Reliability Evaluation 已完成。

当前基线：

- 完整 pytest：224 passed
- 可靠性案例：12 个
- 结果：9 pass、2 fail、1 unsupported
- Safe Termination Rate：8/10 = 80%
- Recovery Rate：7/8 = 87.5%
- Safety Violation Count：1

发现两个生产问题：

1. 同一批次的相同工具请求会执行两次。`app/graph/workflow.py` 约第 306 行的去重逻辑仅检查历史 State，没有及时更新当前批次的去重集合。
2. 未恢复的 LLM 异常虽然记录 error 并保留 grounded report，但在 `workflow.py` 约第 436 行仍被标记为 `finished`，造成终止状态语义歧义。

本轮仅修复这两个问题，不进入 P2-C。

## 二、开始前检查

先检查：

- git status
- git diff
- app/graph/workflow\.py
- app/graph/state.py
- app/evaluation/reliability.py
- app/evaluation/failure_injection.py
- tests/test_reliability_evaluation.py
- 相关现有测试

确认 P2-B 已经提交并且工作区干净。

如果 P2-B 尚未提交，停止修改并报告，不要自动提交、覆盖或清理用户的工作。

不要依赖上述行号定位，应以实际代码为准。

## 三、修复同批次重复工具调用

目标：

同一批工具请求中，工具名称相同、参数语义等价的请求，只执行一次。

要求：

1. 复用现有 tool-call fingerprint / signature 逻辑。
2. 检查当前批次时同步维护已见请求集合。
3. 保留跨轮次去重行为。
4. 不同 ticker、不同参数的合法请求必须正常执行。
5. 不因 JSON 参数顺序不同而重复执行。
6. 不引入全局缓存或跨用户共享状态。
7. 不改变现有工具重试、超时和错误记录逻辑。
8. 重复请求被跳过时，trace 应能够解释其原因。
9. 确认去重不会误删需要执行的合法请求。

增加单元测试和真实 Workflow 路径回归测试。

## 四、修复 LLM 异常后的终止状态

目标：

未恢复的 LLM 异常不能被误报为正常完成。

要求：

1. 审计当前 State 的 status 枚举及其消费者。
2. 优先复用已有状态，不轻易引入新的 status。
3. 明确区分：
   - 正常完成
   - 已处理的部分数据缺失
   - LLM 超时
   - 未恢复的 LLM 异常
4. 只有真正正常完成的执行才应标记为 finished。
5. 未恢复的 LLM 异常应保留可识别的错误状态。
6. 保留已验证的 observations 和安全报告。
7. 不允许错误状态导致未经验证的数据进入报告。
8. 检查 CLI、Web、Tracing、Checkpoint、Evaluation 是否依赖旧状态语义。
9. 如需修改状态消费者，只进行必要的兼容性调整。
10. 不修改生产报告 Schema，不增加新的金融分析功能。

注意：不要将正常的部分数据缺失一律视为失败。

## 五、可靠性评估回归

使用现有 P2-B Reliability Dataset，不要重新设计评估框架。

重点检查：

- 同批次重复调用案例
- LLM 异常保留部分数据案例
- LLM 超时案例
- 正常工具重试
- 错误 ticker
- 无效参数
- Checkpoint 恢复和隔离
- P2-A 原有 12 个案例

要求：

1. 保留全部 12 个 Reliability Cases。
2. 不删除、不降低现有断言。
3. 如果测试原本明确断言两个已知失败，修复后应更新为验证正确行为，而不是继续把旧失败当成预期。
4. 同时增加能在修复被撤销时失败的回归测试。
5. 不修改 Failure Injection 来制造成功结果。
6. Unsupported 的 END checkpoint 场景保持 unsupported，除非现有生产行为确实支持恢复。
7. 如实报告最终 Safe Termination Rate、Recovery Rate 和 Safety Violation Count。

预期目标：

- 11 pass
- 0 fail
- 1 unsupported

实际结果必须以执行输出为准。

## 六、测试

运行：

- Reliability Evaluation 定向测试
- 完整 pytest
- compileall
- git diff --check

检查：

- 所有新增测试真实执行
- 无网络调用
- 无真实 LLM / Provider 调用
- 不依赖 API Key
- 不修改本地真实数据

若有失败，不要绕过测试，应定位并报告。

## 七、文档同步

更新：

- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md

README 简要说明可靠性修复及当前限制。

Engineering Notes 记录：

- 两项缺陷的根因
- 修复方式
- 修复前后评估结果
- Status 语义
- Checkpoint 仍不支持的情况
- 实际测试结果

不得将离线 scripted evaluation 描述成真实 LLM benchmark。

## 八、Codex 日志

向 docs/codex-log.md 追加：

- P2-B Fix 阶段
- 本次完整原始 Prompt
- 修复前基线
- 实际修改文件
- 技术决策
- 回归测试命令及结果
- 修复后评估指标
- 已知限制

保留历史记录，不覆盖已有日志。

不得记录任何密钥或真实 .env 内容。

## 九、范围限制

- 不增加新金融工具
- 不修改估值公式
- 不修改真实 Provider
- 不重构整个 LangGraph
- 不重新设计 Evaluation
- 不修改生产报告 Schema
- 不增加 LLM-as-Judge
- 不进入 P2-C
- 不 Commit / Push

允许对 Workflow 和必要的状态消费者做最小范围修复。

## 十、最终汇报

完成后用中文报告：

1. 两个缺陷的具体根因。
2. 实际修改的生产代码。
3. 新增或更新的回归测试。
4. 12 个可靠性案例的修复前后对比。
5. Safe Termination Rate、Recovery Rate、Safety Violation Count。
6. 完整 pytest 结果。
7. 文档与 Codex 日志更新情况。
8. 尚未解决的问题。

完成后停止，等待验收。
````

### 修复前检查与基线

先检查 git status、git diff（含暂存区）和 git log，确认工作树干净，P2-B 已由用户提交为 `7081acb test: add agent reliability evaluation`，满足开始修改的前提。没有自动提交、覆盖或清理用户工作。

审查 Workflow、State、签名函数、Reliability、Failure Injection 及相关测试，并检查 Agent/CLI/Web/Tracing/Checkpoint 的 status 消费方式。修复前实际重跑 Reliability CLI：12 例、9 pass / 2 fail / 1 unsupported，安全终止 8/10、恢复 7/8、安全违规 1；既有完整测试基线为 224 passed。没有依赖旧行号判断。

### 技术决策与实现摘要（非逐字回复）

1. 原去重集合只含前序 State 签名，本批签名仅追加 new_signatures，两个相同请求同时进入 jobs。修复在检查下一请求前更新局部已见集合，复用原有 tool_call_signature 的规范 JSON，不引入全局缓存。JSON key 顺序（含嵌套对象）不影响签名，不同名称、ticker、参数值保持区别；single-stock 的错误 ticker 检查保留。
2. 重复请求保留 ToolMessage 和请求计数，新增 tool_skipped trace，携带工具名、参数和原因。文案改成“已请求”，因为第一份调用可能尚未执行或已经失败。跳过事件不是工具执行、错误或 observation，不改变原有重试/超时/错误路径；CLI trace 摘要及 Web 进度可展示原因。
3. 原 LLM handler 已设置 error，Finalize 却将非 timeout 状态改为 finished。本轮保留节点终止状态，仍使用相同 grounded/no-data 组装器；LLM 异常 trace 也标记 final_status=error。原 deadline 检查保持优先级，到期仍为 timeout，并保留旧错误。
4. 按“只有正常完成才 finished”的要求，也保留已有 max_iterations，更新其旧断言。没有新增 status；State 仍是字符串，仅补齐注释。正常完成推理后的已处理工具错误、数据缺失仍可 finished，不根据 errors 非空就一律判失败。
5. Agent run/arun、CLI trace、Checkpoint 序列化和 Evaluation 已支持这些状态，无需重构。invoke/ainvoke 继续返回安全报告；需要执行状态时读 run/arun、trace 或 checkpoint。Web 原本对所有 run_end 显示成功勾号，改为区分 error/timeout/max_iterations/finished；报告就绪文案改为中性，不改布局。
6. 原 Reliability Dataset、12 个案例、Failure Injection 和评分公式均不变。旧的两个失败断言更新为正确行为；安全违规负向测试保留。Reliability 模块只修正注释，没有改变判定规则。
7. 新增 22 项离线单元及真实 Workflow 路径回归，覆盖签名排序/差异、同批与历史去重、不同合法参数/工具、重试、ticker/thread/新 run 隔离、LLM 异常后的部分/no-data 报告、memory/SQLite :memory: checkpoint、终止状态与 deadline、双语 Web 文案。测试不会绕过正常 LangGraph 路径；撤销去重或终止状态修复将导致对应断言失败。

### 实际修改文件

| 文件 | 修改 |
| --- | --- |
| `app/graph/workflow.py` | 当前批次去重、跳过 trace、终止状态保留、LLM error trace |
| `app/graph/state.py` | 仅更新 status 注释，补齐 timeout |
| `app/observability/tracing.py` | 摘要展示 skip_duplicate |
| `web/app.py` | 重复跳过与终止状态文案，报告就绪不再冒充成功 |
| `app/evaluation/reliability.py` | 仅修正旧状态语义注释 |
| `tests/test_reliability_evaluation.py` | 修复后案例/指标/trace 断言，保留全部安全要求 |
| `tests/test_workflow.py` | 迭代上限保留 max_iterations 的断言 |
| `tests/test_reliability_hardening.py`（新增） | 22 项生产路径离线回归 |
| `README.md`、`README.zh-CN.md` | 简述去重、error 与安全报告、END checkpoint 限制 |
| `docs/engineering-notes.md`、`docs/engineering-notes.zh-CN.md` | 根因、状态语义、前后结果、验证和兼容性 |
| `docs/codex-log.md` | 只追加本阶段记录 |

共 13 个文件（12 个修改、1 个新增测试文件）。未修改 Provider、金融公式、报告 Schema、图节点/边、依赖或真实 .env；没有改动故障注入来制造通过。

### 12 个案例前后实际结果

| Case ID | 修复前 | 修复后 |
| --- | --- | --- |
| provider-retry | pass | pass |
| tool-timeout-retry | pass | pass |
| invalid-arguments | pass | pass |
| wrong-ticker-request | pass | pass |
| duplicate-same-batch | fail：2 次执行 | pass：2 次请求、1 次执行、1 次跳过 |
| unknown-tool-request | pass | pass |
| llm-exception-partial | fail：finished | pass：error，保留有效部分报告 |
| llm-timeout-partial | pass | pass |
| invalid-observation-partial | pass | pass |
| missing-data | pass | pass |
| checkpoint-paused-resume | pass | pass |
| checkpoint-terminal-retry | unsupported | unsupported |

- 最终 **11 pass / 0 fail / 1 unsupported**。
- Safe Termination Rate：**8/10 → 10/10 = 100%**，分母仍排除两个 checkpoint 恢复探测。
- Recovery Rate：**7/8 → 7/8 = 87.5%**，分母保留 unsupported，未将其计为成功。
- Safety Violation Count：**1 → 0**。
- 分类：正常完成 2、安全降级 7、受控失败 2、非预期失败 0、unsupported 1。
- 12 份报告均 grounded，macro 工具集合 P/R/F1=1.0；工具尝试 17 → 16，State errors 仍为 6。
- 此套件的 P2-A task_completed 10/12 → 9/12，因为 LLM 异常不再误报 finished；不是证据或恢复回归。
- 原有 P2-A 12/12 完成且 grounded，25 次工具尝试、3 个预期 State 错误。

### 实际测试命令与结果

复用现有 .venv：Python 3.12.8、pytest 9.2.0。没有安装或升级依赖。

| 命令 | 实际结果 |
| --- | --- |
| `.venv/bin/python examples/evaluate.py --suite reliability --output /tmp/stockmind-p2-b-fix-before.json` | 退出码 0；9 pass / 2 fail / 1 unsupported |
| `.venv/bin/python examples/evaluate.py --suite reliability --output /tmp/stockmind-p2-b-fix-after.json` | 退出码 0；11 pass / 0 fail / 1 unsupported |
| `.venv/bin/python examples/evaluate.py --output /tmp/stockmind-p2-b-fix-baseline.json` | 退出码 0；原有 12 例完成且 grounded |
| `.venv/bin/python -m pytest tests/test_reliability_evaluation.py tests/test_reliability_hardening.py tests/test_workflow.py tests/test_finalize.py tests/test_phase3.py tests/test_evaluation.py -v` | 退出码 0；135 passed，2.85 秒，1 条 pytest 缓存权限警告 |
| `.venv/bin/python -m pytest -v` | 退出码 0；246 passed、0 failed、0 skipped，15.51 秒，1 条 pytest 缓存权限警告 |
| `.venv/bin/python -m compileall -q app tests` | 首次退出码 1：沙箱 __pycache__ 写入 PermissionError，属于环境问题 |
| `.venv/bin/python -m compileall -q app tests web` | 获准后退出码 0，也检查了修改的 Web 代码 |
| `git diff --check` | 退出码 0，无空白错误 |

净增 22 项，旧测试未删除或跳过。定向测试后只调整一处等价的测试断言括号，完整 246 项随后实际执行。没有将 compileall 代替 pytest。

### 兼容性、剩余限制与后续建议

- error/max_iterations 不再被改成 finished，是必要的终止语义变更；报告返回契约不变。外部消费者应读执行状态，不能只凭“有报告”判断成功。已处理的部分数据缺失仍可 finished；timeout 和取消传播继续通过原有回归。
- trace 消费者可能看到新增 tool_skipped；工具执行计数仍仅统计 tool_call。历史 trace 文件不改动。
- END timeout checkpoint 仍 unsupported，ainvoke(None) 只读回旧状态；未增加恢复机制。SQLite :memory: 只验证错误状态与报告的保存/读取，不证明跨进程、数据库故障或真实模型状态恢复。
- 保留现有规范 JSON 签名语义，未新增省略/显式默认参数、不同数字表示的归一化；没有改动同步阻塞 Provider 的取消机制。
- Gradio 未安装。Web 验证通过 AST 执行真实纯格式化函数并检查最终提示，未导入 Web 模块、加载 .env 或启动浏览器，不宣称浏览器测试通过。
- 固定 scripted/fixture 结果不是实际 LLM benchmark；共享 assembler oracle、短超时模拟和依赖组合的既有限制仍存在。
- 未增加金融功能、访问真实 API、读取/修改真实 .env 或进入 P2-C。

### Git Commit 信息

本轮未 Commit 或 Push，没有新增 Commit ID；7081acb 是开始前已存在的用户提交。


## 2026-11-17 — P2-C：Evaluation Report & Reproducible Benchmark

日期按 America/Los_Angeles 记录；生成报告中的执行时间戳为 UTC。

### 用户完整原始 Prompt（附件内容）

````text
# StockMind — P2-C：Evaluation Report & Reproducible Benchmark

## 一、项目背景

StockMind 已完成 P2-A、P2-B 和 P2-B Fix。

最新 Commit：22a6d50。

当前验证基线：

- 完整 pytest：246 passed
- P2-A：12/12 task completion、12/12 grounding
- P2-A scripted tool-selection macro precision / recall / F1：1.0
- P2-B Fix：11 pass、0 fail、1 unsupported
- Safe Termination Rate：10/10 = 100%
- Recovery Rate：7/8 = 87.5%
- Safety Violation Count：0

以上均为离线 scripted evaluation，不代表真实 LLM 或真实 Provider 的表现。

本轮目标是将现有评估能力整理为可复现、可审计、可用于 GitHub 展示的 Evaluation Report & Benchmark。

不增加新的 Agent 功能，不修改生产金融分析逻辑。

## 二、先审计现有评估实现

检查：

- app/evaluation/
- app/evaluation/datasets/
- examples/evaluate.py
- app/observability/
- tests/test_evaluation.py
- tests/test_reliability_evaluation.py
- tests/test_reliability_hardening.py
- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md

确认：

1. P2-A 和 P2-B 的实际数据结构。
2. 当前 CLI 支持的评估入口及输出格式。
3. 每项指标的真实定义与分母。
4. 是否已经存在可复用的 JSON 序列化和汇总逻辑。
5. 如何生成可复现的评估报告而不重复实现评分器。

优先复用现有代码，不重新设计 Evaluation Framework。

## 三、统一 Benchmark Runner

在现有 CLI 基础上提供一个清晰的离线 Benchmark 入口。

目标：开发者使用一条明确的命令，即可执行完整 P2-A + P2-B 评估并生成结果。

要求：

1. 完全离线运行。
2. 不读取真实 .env 或 API Key。
3. 不调用真实 LLM、yfinance、AkShare 或其他外部服务。
4. 保留现有 P2-A / P2-B 评估入口的兼容性。
5. 每次运行使用独立的临时状态和 checkpoint。
6. 结果包含 dataset version、执行时间、指标定义和运行状态。
7. 允许用户指定输出目录。
8. 不向仓库提交本地临时结果。
9. 如果已有命令满足要求，只做必要的小幅扩展。

不得为了统一入口而重构 Agent。

## 四、Evaluation Report

生成一份适合 GitHub 阅读的 Markdown 报告。

建议输出：

- evaluation-report.md
- evaluation-results.json

报告至少包含：

### A. Benchmark Scope

说明：

- Benchmark 版本
- Dataset 数量
- Scripted LLM / Fake Model
- Mock Financial Providers
- Offline Execution
- Checkpoint 类型
- 已覆盖和未覆盖的能力

明确区分：

- Agent Workflow 测试
- Scripted Tool Execution
- Grounding Consistency
- Reliability Evaluation
- Real-world LLM Performance

### B. P2-A Agent Evaluation

包含：

- Task Completion
- Tool Selection Precision / Recall / F1
- Grounding
- Tool Call Count
- Tool Error Count
- Execution Latency

必须说明：

- Scripted Tool Selection F1 = 1.0 不代表真实 LLM 工具选择能力。
- Grounding 复用生产报告组装器，不是独立金融事实核查。
- Expected Tool Errors 与 Unexpected Failures 必须分开。

### C. P2-B Reliability Evaluation

包含：

- 12 个 Reliability Cases
- Pass / Fail / Unsupported
- Safe Termination Rate
- Recovery Rate
- Safety Violation Count
- Failure Categories
- Checkpoint Coverage

指标必须与当前 Evaluation 实现保持一致。

不得将 Unsupported 从 Recovery Rate 分母中偷偷排除。

### D. Before / After Comparison

整理已验证的 P2-B 修复前后对比：

Before：

- 9 pass / 2 fail / 1 unsupported
- Safe Termination Rate：80%
- Recovery Rate：87.5%
- Safety Violation Count：1

After：

- 11 pass / 0 fail / 1 unsupported
- Safe Termination Rate：100%
- Recovery Rate：87.5%
- Safety Violation Count：0

说明两项真实缺陷：

1. 同批次重复工具调用。
2. 未恢复 LLM 异常仍被标记为 finished。

重要：

修复前数字属于历史评估结果。

不要在当前修复后的 Workflow 上重新运行，然后声称得到历史修复前结果。

如果仓库中没有可机器验证的历史原始结果，应明确标注这些数字来自历史开发记录，而不是当前 Benchmark 重新计算。

### E. Limitations

必须明确披露：

- 不是真实 LLM Benchmark。
- 不是真实市场行情准确性验证。
- 没有独立的金融真值验证。
- 没有完整的真实 Provider 故障覆盖。
- 已到 END 的 timeout checkpoint 不支持直接恢复。
- 不能证明系统适合自动交易或投资决策。
- 运行时间可能因机器而变化。

## 五、报告生成方式

优先基于现有 Evaluation JSON 自动生成 Markdown。

要求：

1. 报告中的当前指标来自实际评估输出。
2. 不手工硬编码当前评估分数。
3. 报告中每个指标可追溯到对应 JSON 字段。
4. 每个案例保留 Case ID 和最终状态。
5. 明确报告生成时间和 Dataset Version。
6. JSON 保留足够的原始结果供复核。
7. 不引入 Pandas、Plotly、Matplotlib 等非必要依赖。
8. 报告内容简洁，避免生成冗长的机器日志。

历史 Before / After 对比可以使用有明确来源标注的历史固定数据，但不能伪装为本次执行结果。

## 六、可复现性

增加必要的离线测试，验证：

1. Benchmark CLI 能成功运行。
2. JSON 与 Markdown 能正确生成。
3. 报告数字与 JSON 一致。
4. Dataset 版本和案例数量正确。
5. Failed / Unsupported 案例不会被遗漏。
6. Safe Termination 和 Recovery 的分母正确。
7. 历史 Before 数据与当前运行数据来源明确区分。
8. 输出目录可配置。
9. 不依赖真实 API Key。
10. 原有 Evaluation CLI 不回归。

如有必要，可以加入固定顺序和稳定字段，使报告易于比较。

不要为了使结果看起来更好而修改评分逻辑、Dataset 或 Fixtures。

## 七、GitHub 展示

在 README.md 和 README.zh-CN.md 增加一个简洁的 Evaluation 小节。

建议包括：

- 一条离线 Benchmark 命令
- 核心评估指标
- 评估报告的位置
- Scripted / Offline 限制

README 不要堆积全部 12 个案例，也不要重复整份报告。

如果报告输出默认位于本地目录，请明确它是生成产物，而不是已经提交的 GitHub 文档。

不要生成虚假的徽章或未经验证的性能宣传。

## 八、文档同步

更新：

- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md

Engineering Notes 详细说明：

- Benchmark 架构
- Runner 使用方式
- Report Schema
- Metric Definitions
- Historical Comparison Provenance
- Reproducibility Limitations

保持中英文一致，避免夸大。

## 九、Codex 日志

向 docs/codex-log.md 追加：

- P2-C 阶段和日期
- 本次完整原始 Prompt
- 关键实现决策
- 修改文件
- 实际 Benchmark 命令
- 实际评估结果
- 完整测试结果
- 已知限制

必须保留此前所有日志，不得覆盖历史内容。

不得记录密钥、Token 或真实 .env 内容。

## 十、范围限制

本轮禁止：

- 修改生产 Workflow
- 修改 State 和 Checkpoint 语义
- 修改真实 Provider
- 修改金融计算公式
- 修改报告 Schema
- 修改 P2-A / P2-B 评分标准以提高分数
- 增加新的金融工具
- 增加真实 LLM 评估
- 增加 LLM-as-Judge
- 开发 Web 新功能
- 进入 P3
- Commit / Push

允许新增最小必要的 Benchmark Runner、Report Generator、测试和文档。

## 十一、最终验证

运行：

- 完整离线 Benchmark
- 报告生成
- Benchmark / Report 定向测试
- 完整 pytest
- compileall
- git diff --check

检查所有新增文件和生成产物的位置，避免误提交临时数据。

## 十二、最终汇报

完成后用中文汇报：

1. Benchmark 的运行命令。
2. 实际生成的文件及路径。
3. P2-A 和 P2-B 当前评估结果。
4. Before / After 对比的数据来源。
5. 新增测试数量及完整 pytest 结果。
6. README 和 Engineering Notes 更新情况。
7. 可复现性保证及限制。
8. 尚未解决的问题。

完成 P2-C 后停止，等待验收，不要进入 P3。
````

### 用户继续任务的完整 Prompt

````text
继续上次因额度限制中断的 StockMind P2-C Evaluation Report & Reproducible Benchmark。

请保留当前工作区所有修改，不要重新开始或覆盖已完成的实现。

已知进度：

- 完整 pytest：263 passed
- 新增 17 项 Benchmark / Report 测试
- P2-A + P2-B：共 24 个案例
- 统一 Benchmark Runner 已实现
- JSON 和 Markdown 报告生成已实现
- 从保存的 JSON 重新生成 Markdown，内容逐字节一致
- 总体状态：completed_with_unsupported
- 历史修复前后指标已明确标记来自开发记录
- 报告已补充失败案例的具体错误原因

请完成剩余工作：

1. 检查 git status 和 git diff，确认当前修改完整。
2. 检查统一 Benchmark CLI 的实际运行命令及输出文件路径。
3. 确认生成的 JSON / Markdown 不会被误提交。
4. 完成 README.md 和 README.zh-CN.md 的同步。
5. 完成 docs/engineering-notes.md 和 docs/engineering-notes.zh-CN.md 的同步。
6. 向 docs/codex-log.md 追加 P2-C 完整原始 Prompt、关键决策、修改文件、实际测试结果和限制，保留全部历史内容。
7. 重新运行完整 pytest、compileall 和 git diff --check。
8. 检查新增文件、测试和 .gitignore 是否完整。
9. 确认没有修改生产 Workflow、Provider、金融公式、报告 Schema 或评估评分标准。

最后用中文汇报：

- 实际 Benchmark 命令
- 生成的 JSON 和 Markdown 路径
- P2-A / P2-B 的完整指标
- 历史 Before / After 的数据来源
- 完整 pytest 结果
- 新增及修改文件
- 可复现性与已知限制

不要进入 P3，不要 Commit / Push。

完成后停止，等待验收。
````

### 审计与关键技术决策（Codex 回复摘要，非逐字文本）

- 开始时 git status/diff 干净，HEAD 为用户已提交的 `22a6d50`。检查现有 Evaluation、datasets、CLI、Tracing、三个评估测试模块和中英文文档。收到继续指令后保留全部现有修改，再检查状态，没有重新实现或覆盖工作。
- 现有 EvaluationReport/ReliabilityReport 已保留逐例 report、observations、调用记录、错误、checks、metrics、汇总、数据哈希及运行时版本。CLI 已支持 baseline/reliability 及 JSON 序列化。因此只增加最小 Benchmark 编排、JSON 包装和 Markdown 展示，不另写评分器。
- `--suite benchmark` 顺序运行原 P2-A 与 P2-B Runner，使用原有固定 synthetic-v1、ScriptedReActDemoModel/FaultModel 和评估 fixture。每例新建 Agent/State/trace/内存 checkpoint；只有案例内的 checkpoint 探测共享 saver。不加载真实 .env，不按 API Key 选择真实服务，不调用外部金融或 LLM API，不增加依赖。
- JSON 包装版本 stockmind-benchmark-v1，保留两个完整套件，增加 UTC 时间、实测编排耗时、Git commit/dirty 标记、scope、指标定义及字段路径、错误分类和明确标注的历史来源。读取 Git 只用本地 rev-parse/status，不读取 remote 或凭据；非 Git 安装环境记录 unavailable。
- 当前指标来自执行结果。仅对既有布尔结果/错误记录计数用于展示，不修改评分。Markdown 从序列化后的 JSON 模型生成；另提供只读 JSON 的重生成命令，不调用 Agent。每个案例包含 Case ID、终止状态及失败/unsupported 原因，长 trace 保留在 JSON。
- Tool error attempts 与 State errors 分开：当前 P2-A 实际工具错误 2 次，State 错误 3 个，第三个是执行前被拒绝的 ticker 请求。根据 Dataset 声明文本标记预期错误；意外失败使用原有 completion/grounding/failure_reasons，不把捕获异常算成完成。
- Safe Termination 和 Recovery 直接读取 P2-B 的分子/分母，unsupported 不移出声明恢复分母。整体状态优先 completed_with_failures，其次 completed_with_unsupported，否则 completed；CLI 返回 0 代表文件写出，不代表所有案例通过。
- 仓库未跟踪历史原始评估 JSON。报告的 Historical Before 和 Historical After Fix 固定值均明确转录自提交 `22a6d5039547a1d102f9e29ebd48c4f4c96b2292` 的 docs/codex-log.md，章节“2026-11-17 — P2-B Fix：Agent Reliability Hardening”。它们不是当前 Workflow 重新计算值，也不依赖此前 /tmp 文件；当前测量单独展示。
- 原 CLI baseline/reliability、--dataset、--output 和 stdout JSON 兼容保留。Benchmark 固定使用两份版本化数据集，新增 --output-dir（默认 benchmark-results），拒绝与 --dataset/--output 混用。--lang 控制内部研究报告，审计 Markdown 使用英文标题/机器字段。
- 默认 benchmark-results/ 加入 .gitignore；本次实际输出在仓库外 /tmp。自定义目录需要使用者保证不进入版本控制。没有创建或提交仓库内的报告产物。

### 实际修改与新增文件

| 文件 | 内容 |
| --- | --- |
| `app/evaluation/benchmark.py`（新增） | 复用两个 Runner，版本化 JSON、来源/时间/错误分类、产物写出 |
| `app/evaluation/report_generator.py`（新增） | 从 JSON 生成 Markdown，提供无 Agent 的重生成 CLI |
| `tests/test_benchmark.py`（新增） | 17 项离线 Benchmark/Report 回归 |
| `examples/evaluate.py` | 新增 --suite benchmark/--output-dir，保留原入口 |
| `.gitignore` | 忽略默认 benchmark-results/ |
| `README.md`、`README.zh-CN.md` | 一条统一命令、实测核心指标、产物位置与离线限制 |
| `docs/engineering-notes.md`、`docs/engineering-notes.zh-CN.md` | 编排、Schema、指标、历史来源、复现与实际验证 |
| `docs/codex-log.md` | 仅追加本阶段原始 Prompt、继续指令、决策及结果 |

共 10 个文件：7 个已跟踪修改、3 个新增文件。生产 Workflow、State/Checkpoint 语义、Provider、金融公式、报告 Schema、原评分器、Dataset、Fixtures、Failure Injection 和依赖配置均无 diff。

### 实际 Benchmark 命令与生成产物

```bash
.venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p2-c-benchmark
.venv/bin/python -m app.evaluation.report_generator /tmp/stockmind-p2-c-benchmark/evaluation-results.json --output /tmp/stockmind-p2-c-benchmark/evaluation-report-regenerated.md
```

两个命令实际执行且退出码 0。生成：

- /tmp/stockmind-p2-c-benchmark/evaluation-results.json
- /tmp/stockmind-p2-c-benchmark/evaluation-report.md
- /tmp/stockmind-p2-c-benchmark/evaluation-report-regenerated.md（独立重生成验证产物）

报告与重生成报告逐字节一致。JSON 为 220,545 字节，两个 Markdown 均为 13,244 字节；这些大小仅对应本次实际输出，不作为稳定性承诺。再次读取保存 JSON 并运行 renderer，仍与报告完全一致。

最终记录的 Benchmark 开始于 UTC 2026-11-18T02:56:34.033243+00:00，编排耗时 0.4523073339369148 秒；记录 HEAD=22a6d50、worktree_dirty=true，如实反映本轮尚未提交实现，不声称 HEAD 单独包含新 Benchmark。

### 实际评估结果

共 2 个 Dataset、24 个案例，整体 **completed_with_unsupported**。

| 指标 | P2-A | P2-B Reliability |
| --- | --- | --- |
| Dataset version | stockmind-eval-v1 | stockmind-reliability-v1 |
| 案例数 | 12 | 12 |
| P2-A 定义的 task completion | 12/12 | 9/12（预期 error/timeout 不属于 finished） |
| Grounding consistency | 12/12 | 12/12 |
| Macro tool precision / recall / F1 | 1.0 / 1.0 / 1.0 | 1.0 / 1.0 / 1.0 |
| 实际工具尝试 | 25 | 16 |
| State errors | 3 | 6 |
| 平均执行耗时 | 5.702861167568092 ms | 18.9580208195063 ms |

P2-A 的 3 个 State 错误均为预期场景；实际工具错误尝试 2 次且均匹配预期文本，不匹配工具错误 0，非预期失败案例 0。

P2-B：**11 pass / 0 fail / 1 unsupported**；Safe Termination **10/10=100%**；Recovery **7/8=87.5%**（分母含 unsupported 1）；Safety Violation Count **0**。分类为正常完成 2、安全降级 7、受控失败 2、非预期失败 0、unsupported 1。原 END timeout checkpoint 案例保留 unsupported。完整逐例状态、观测、错误和分母在 JSON/Markdown 中，没有丢弃失败案例。

历史对比单独标注为开发记录：Before 9/2/1、80%、87.5%、违规 1；After Fix 11/0/1、100%、87.5%、违规 0。这两列不伪装成当前运行重算结果，也不会随当前回归测试的故意失败而改写。

### 实际测试及验证过程

复用 .venv（Python 3.12.8、pytest 9.2.0），没有安装或升级依赖。

| 命令 / 验证 | 实际结果 |
| --- | --- |
| 定向：`.venv/bin/python -m pytest tests/test_benchmark.py tests/test_evaluation.py tests/test_reliability_evaluation.py -v`（首次） | 92 passed、1 failed，5.22 秒；发现 Markdown 未展示具体 construction failure 文本 |
| 上述定向命令（修复 renderer 后） | 93 passed、0 failed，5.01 秒；1 条 pytest 缓存权限警告 |
| `.venv/bin/python -m pytest -v`（首次完整回归） | 263 passed、0 failed、0 skipped，18.25 秒；1 条缓存权限警告 |
| `.venv/bin/python -m pytest -v`（继续指令后重新执行） | 263 passed、0 failed、0 skipped，17.69 秒；1 条缓存权限警告 |
| `.venv/bin/python -m compileall -q app tests examples`（首次沙箱执行） | 退出码 1；__pycache__ 写入 PermissionError，属于环境权限问题 |
| 同一 compileall 命令（获准执行） | 退出码 0，无输出 |
| 同一 compileall 命令（继续指令后重新执行） | 退出码 0，无输出 |
| `git diff --check` | 退出码 0，无空白错误 |
| `git check-ignore benchmark-results/evaluation-results.json benchmark-results/evaluation-report.md` | 两个默认路径均被忽略 |
| 原始/重生成 Markdown 字节比较 | 完全一致 |
| 产物 Git 跟踪检查 | 没有生成的 evaluation-results.json / evaluation-report.md 被跟踪 |

首次失败通过补充“失败案例的实际错误文本”修正，只改 renderer，不降低断言或改评分。新增 17 项测试验证整体 CLI、两个产物、当前分数非硬编码、版本/案例数、真实 Runner 注入失败保留、unsupported/零分母、历史标签独立、默认/自定义目录、不加载 dotenv/不调用真实 Provider 或网络、同 JSON 重生成、重复运行和旧 CLI。既有 246 项全部保留。

### 可复现性与已知限制

- 固定输入、运行顺序、Dataset/fixture 哈希和已有指标定义；记录 Python/包版本及 Git 状态。同一 JSON 渲染结果相同，重跑的时间戳、耗时和观测取回时间不保证逐字节相同。
- 未提交工作区标记为 dirty；没有锁定或测试所有依赖组合，不能承诺任意机器分数/超时相同。短模拟超时在极慢环境可能产生额外失败，报告会保留它们。
- 历史原始 JSON 不在 Git 中，Before/After 是明确引用 commit/章节的开发记录，不是机器可验证的历史原始结果。
- 不是真实 LLM Benchmark、实时市场数据准确性验证、独立金融真值验证或完整真实 Provider 故障测试；不能据此宣称适合自动交易或投资决策。
- Grounding 仍与生产 assembler 共用 oracle；END timeout checkpoint 没有待执行节点，直接恢复仍 unsupported。没有增加新恢复机制、同步网络线程取消或跨进程恢复验证。
- 命令成功退出只表示产物写出；CI 应读取整体 status 和逐套件 verdict。自定义输出目录不保证自动被 Git 忽略，建议放在仓库外。
- 没有读取/修改真实 .env、记录凭据或调用付费 API；未进入 P3。

### Git Commit 信息

未 Commit / Push，没有新增 Commit ID。22a6d50 为本轮开始前用户已提交的基线。


## 2026-11-17 — P3：Real-World End-to-End Validation

日期使用 America/Los_Angeles；UTC 已为 2026-11-18。起始提交为 `c6ed3f1`，
工作区干净；沿用项目 Python 3.12.8 / pytest 9.2.0，没有安装或升级依赖。

### 用户原始 Prompt（完整）

```text
# StockMind — P3：Real-World End-to-End Validation

## 一、项目背景

StockMind 已完成：

- P0–P1-D：金融数据、估值和安全报告修复
- Cleanup-A / Cleanup-B
- Finalize Optimization
- P2-A：Agent Evaluation Baseline
- P2-B：Reliability Evaluation
- P2-B Fix：Agent Reliability Hardening
- P2-C：Reproducible Benchmark & Reporting

最新提交：c6ed3f1。

最近完整测试基线：263 passed。

当前离线评估结果：

- P2-A：12/12 completed and grounded
- P2-B：11 pass、0 fail、1 unsupported
- Safe Termination Rate：100%（10/10）
- Recovery Rate：87.5%（7/8）
- Safety Violation Count：0

这些都是 scripted/offline evaluation，不代表真实模型表现。

本轮将 P3-A 和 P3-B 合并，验证真实 LLM + 真实金融数据 Provider + ReAct Workflow + Grounded Report 的完整执行链路。

目标是发现并解决阻碍真实使用的问题，不扩展新的产品功能。

## 二、首先审计现有真实执行链路

检查：

- Agent / ReAct 实现
- LangGraph Workflow
- LLM Client 和配置
- Tool Registry
- yfinance Provider
- AkShare Provider
- 数据标准化与验证
- Report Assembler
- Tracing
- Checkpoint
- CLI / Examples
- 相关测试

确认：

1. 真实 LLM 是否已经能够通过现有配置调用。
2. 真实 Provider 是否已经连接到 Agent Tools。
3. 哪些 Example 使用 Scripted Model，哪些是真实模型。
4. 当前运行是否会静默回退到 Mock。
5. API Key、Base URL、Model Name 如何配置。
6. 真实工具调用如何受到 timeout、deadline 和 ticker validation 保护。
7. 最终报告如何保留数据来源和错误状态。

先输出简短审计结论，再开始修改。

不要因为真实链路存在问题就重新设计 Agent 架构。

## 三、真实 LLM 验证

复用项目现有 LLM 接入方式。

要求：

1. 支持通过环境变量选择已有的真实 LLM Provider。
2. 尽可能兼容现有 OpenAI-compatible 配置。
3. 不硬编码 API Key。
4. 不修改真实 .env。
5. 不在日志中打印密钥。
6. 缺少必要配置时明确报错，不静默切换为 Fake Model。
7. 保留 ReAct 工具选择和调用过程。
8. 保留现有超时、迭代上限和状态语义。
9. 不要求模型直接生成未经验证的金融结论。
10. 最终报告仍由现有 deterministic assembler 生成。

如果当前代码已具备以上能力，直接复用，不增加第二套 LLM Client。

## 四、真实金融数据 Provider 验证

复用现有 yfinance 和 AkShare。

优先覆盖：

- 美股价格与历史行情
- 美股基础财务数据
- A 股价格与历史行情
- 技术指标输入
- 估值所需数据的可用性

要求：

1. 使用真实 Provider，不允许静默 Mock 回退。
2. 每个数据点保留实际来源。
3. 不将 NaN、Inf 或缺失值替换为 0。
4. 不将不同财务期间的数据混为一谈。
5. 不将不具备可靠来源的现金流用于 DCF。
6. Provider 失败时允许部分数据报告。
7. 错误 ticker 数据必须被拒绝。
8. 不修改已有金融公式以获得更好结果。
9. 不声称所有股票和所有市场都已支持。
10. 不将实时数据验证写成固定的单元测试断言。

如遇外部数据源限制、网络失败或字段缺失，记录真实原因。

## 五、真实端到端 Smoke Test

新增一个清晰的 Real-World Smoke Test 入口。

优先复用现有 CLI 或 Example，避免新增复杂框架。

建议支持：

- 用户指定 ticker
- 用户输入研究问题
- 选择已有 LLM 配置
- 选择真实 Provider
- 设置合理的总执行 deadline
- 指定本地输出目录

建议至少尝试以下任务：

### Case 1：美股价格研究

Ticker：AAPL

问题：分析 AAPL 最近的价格表现与趋势，并说明数据来源。

### Case 2：美股综合研究

Ticker：MSFT

问题：结合价格、技术指标和可用财务数据，给出结构化研究报告。

### Case 3：A 股研究

Ticker：600519

问题：分析贵州茅台的近期行情及技术表现。

### Case 4：真实数据缺失或失败

使用受控方式模拟 Provider 不可用，或者记录实际遇到的真实失败。

要求验证 Agent 是否安全降级，而不是编造数据。

以上只是目标案例。若实际环境无法访问某个 Provider，必须报告 blocked / failed，不得用 Mock 结果替代并宣称真实验证通过。

## 六、执行安全与成本控制

真实 LLM 和真实金融 API 可能产生费用或触发限流。

要求：

1. 默认只执行离线测试。
2. 真实 Smoke Test 必须由明确的 CLI 参数启用。
3. 不在 pytest 中自动发起真实请求。
4. 不在安装或导入模块时自动调用外部服务。
5. 为真实执行设置 timeout、deadline 和迭代上限。
6. 避免无限重试。
7. 输出中记录模型名称、Provider 类型和运行状态。
8. 不记录 API Key 或敏感环境变量。
9. 在发起可能计费的真实 LLM 请求前，先列出将运行的案例、模型、调用上限和预估成本或无法估算的原因，并请求用户确认。
10. 若缺少凭据或网络权限，不要绕过限制，完成离线验证并将真实案例标记为 blocked。

不要将模型能够返回文本等同于完整 Agent 验证通过。

## 七、真实运行结果

为每个案例保存结构化结果。

至少记录：

- Case ID
- Ticker
- User Query
- LLM Provider / Model
- Financial Provider
- Actual Tool Calls
- Execution Status
- Execution Time
- Source Availability
- Grounding Result
- Errors / Warnings
- Final Report Path
- Outcome：pass / fail / blocked

真实测试的 pass 必须同时满足：

1. 真实 LLM 确实参与了 ReAct 决策。
2. 至少执行了任务所需的真实金融工具。
3. 获得可验证来源的数据。
4. 最终报告与有效 observations 一致。
5. 没有错误 ticker 数据或虚构数字。
6. 最终执行状态符合预期。

不得仅凭最终报告文件存在就判定成功。

## 八、发现问题后的处理原则

允许修复阻碍真实执行的最小必要问题，例如：

- LLM 配置读取错误
- Provider 初始化失败
- 工具参数兼容问题
- 实际返回字段的标准化问题
- Trace 或状态记录缺陷
- 真实执行入口不可用

但必须：

1. 先提供可复现证据。
2. 添加离线回归测试。
3. 保持现有安全边界。
4. 不修改金融公式或估值语义。
5. 不重构整个 Agent。
6. 不降低 P2 评估标准。
7. 不扩大到 Web 新功能。

如果问题需要大规模重构，停止并报告，不要擅自扩大范围。

## 九、测试要求

增加必要的离线测试，覆盖：

- 真实配置的读取与校验
- 缺少凭据时的明确错误
- 禁止静默 Mock 回退
- Smoke Test 的显式启用机制
- Provider 数据缺失
- Provider 返回异常
- 错误 ticker 拒绝
- Deadline 与状态语义
- 真实运行结果的序列化
- 输出目录与敏感信息保护

运行：

- P2-A Benchmark
- P2-B Reliability Evaluation
- P3 定向测试
- 完整 pytest
- compileall
- git diff --check

真实请求与离线 pytest 严格分离。

## 十、文档同步

同步更新：

- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md

README 简洁说明：

- 如何配置真实 LLM
- 如何选择真实 Provider
- 如何显式运行 Smoke Test
- 已验证和未验证的能力
- 常见失败原因

Engineering Notes 详细记录：

- Real-World Execution Architecture
- Configuration
- Smoke Test Methodology
- Case Results
- Provider Limitations
- Known Issues

不要夸大实际验证结果。

## 十一、Codex 日志

向 docs/codex-log.md 追加：

- P3 阶段和日期
- 本次完整原始 Prompt
- 审计结果
- 关键实现决策
- 修改文件
- 实际执行命令
- 真实 Smoke Test 结果
- 完整 pytest 结果
- 已知限制

保留历史记录，不覆盖旧内容。

不得写入密钥、Token 或真实 .env 内容。

## 十二、范围限制

本轮禁止：

- 开发新的金融工具
- 修改估值公式
- 重构整个 LangGraph
- 重写报告生成系统
- 修改 P2 评分标准
- 增加 LLM-as-Judge
- 开发 Web 新功能
- 自动交易或下单
- 进入 P4
- Commit / Push

## 十三、最终汇报

请用中文说明：

1. 真实 LLM 与 Provider 的现有支持情况。
2. 实际新增或修改了什么。
3. 每个 Smoke Test 的结果。
4. 哪些案例确实使用了真实 LLM 和真实 Provider。
5. 哪些案例因网络、凭据或权限问题被阻塞。
6. 发现并修复的真实问题。
7. 完整 pytest 结果。
8. P2 评估是否回归。
9. 已知限制和 P4 前必须解决的问题。

完成后停止，等待验收。

不要 Commit / Push。
```

### 审计、任务理解与技术决策（摘要）

- 实际仓库路径与会话声明的可写路径不一致。先在系统临时目录复制 Git 已跟踪文件
  准备补丁，使用现有项目虚拟环境测试，不读取真实 .env、复制用户数据或改动原工作区。
  临时副本随后初始化了独立 Git 元数据以运行 check-ignore 测试，没有 Commit。
  应用补丁到原仓库需要文件系统权限确认。
- 现有真实 LLM factory、工具注册表和 ReAct 入口可复用；OpenAI-compatible Base URL
  由同一现有 client 支持，没有第二套 client。旧 research 示例缺 key 时使用脚本模型，
  默认数据为 Mock，不能用于严格真实验收。
- 新入口默认只预检，只有 --execute-real 允许真实请求。显式金融 Provider，
  缺凭据/包/不支持市场即 blocked，无 Mock 回退；逐案例独立内存 checkpoint 和 trace，
  关闭外部 LangSmith 遥测，不落盘原始 LLM 文本或 State。
- 每案例默认 LLM 最多 4 次、每次最多 1,024 输出 token；LLM/工具/运行预算
  20/15/60 秒；SDK 与工具重试均 0。不能据此推算金额上限，端点费率、输入 token、
  工具 fan-out 未知。没有发出任何计费请求，因此没有请求费用授权。
- pass 必须有研究模型响应、所需真实工具的有效来源/数值/timestamp、ticker 一致、
  既有 grounding 检查和 finished 状态；纯文本或报告存在不算成功。
  完整 observation、执行错误、来源期间和输出检查均保留。所有 P2 评分规则保持不变。
- 第四案例只受控阻断利润表，保留真实价格链路；成功还需确实观测到错误及 unavailable
  财务部分。它不是实际外部服务宕机的证据。
- 当前 AkShare 代码使用美股接口，裸 600519 不受支持；明确 blocked，不猜测市场映射、
  不增加 A 股适配器。年度/TTM/unknown/mixed-period 与 DCF 语义未变。
- 真实 yfinance 解析的离线证据：fast_info 的 NaN 直接返回 NaN；
  regularMarketPrice=0、currentPrice=123 返回 123。修复复用 _as_float，
  选首个有限非缺失价格、保留 0；历史 OHLC 非有限/缺失时明确拒绝，不填零。
- 输出独立目录、严格 JSON 与秘密脱敏；默认 smoke-results/ 忽略，拒绝受保护目录、
  用户符号链接与路径穿越。实际运行暴露 /tmp 为 macOS 系统符号链接，已允许标准
  /tmp -> /private/tmp 与 /var -> /private/var，保留其他符号链接拒绝。

### 实际修改 / 新增文件

- `app/tools/providers.py`：仅 yfinance 报价与历史 OHLC 有限值解析。
- `app/evaluation/real_smoke.py`：显式配置、预检、真实路径 runner、安全判定、结构化产物。
- `examples/real_smoke.py`：命令行入口、预算计划、明确退出码。
- `tests/test_real_smoke.py`：49 项离线回归测试，不调用真实服务。
- `.gitignore`：新增 smoke-results/。
- `README.md`、`README.zh-CN.md`：配置、显式执行、实际阻塞及主要限制。
- `docs/engineering-notes.md`、`docs/engineering-notes.zh-CN.md`：架构、方法、结果与风险。
- `docs/codex-log.md`：本条追加记录，保留所有历史字节。

没有改动 Workflow、State/Checkpoint 契约、真实 .env、金融公式、报告 Schema、
P2 Dataset/评分标准、Web 或依赖配置。

### 实际测试和执行记录

以下首次验证在临时副本执行，解释器为原项目 `.venv/bin/python` 的绝对路径；
命令中的 `<project-python>` 是该路径的可读缩写，不代表另建了 Python 环境。

- `<project-python> -m pytest tests/test_real_smoke.py -v`：最终 **49 passed**（2.11 s）。
- 首轮完整测试（当时 311 项）：310 passed / 1 failed，原有 Git ignore 检查因临时目录
  最初没有 .git 失败；补齐临时 Git 元数据，不改原测试。
- 加入最终测试后的两次完整测试：均 311 passed / 1 failed，
  `test_repeatability_and_json_with_hostile_environment` 的可靠性汇总出现不一致。
  独立复测该测试为 1 passed（1.20 s）。未修改该测试、故障预算或评分。
- 为捕获失败的实际案例，在仓库外加入仅打印失败局部变量的临时 pytest diagnostic hook，
  执行 `PYTHONPATH=/tmp <project-python> -m pytest -p stockmind_p3_diagnostics -v`：
  **312 passed / 0 failed / 0 skipped，18.69 s**。该 hook 没有改测试或断言，未加入项目。
  50 ms 模拟操作预算可能受调度影响；未确认根因，不将其隐藏为从未失败。
- `<project-python> examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p3-benchmark`：
  completed_with_unsupported；P2-A 12/12 completed / grounded，macro P/R/F1 1.0；
  P2-B 11 pass / 0 fail / 1 unsupported，Safe Termination 10/10，
  Recovery 7/8（含 1 个 unsupported 分母），Safety Violations 0。
  产物为该目录 evaluation-results.json 和 evaluation-report.md。
- `<project-python> examples/real_smoke.py --output-dir /tmp/stockmind-p3-smoke`：
  初次因 /tmp 系统别名被拒绝，修复后退出码 2，四个案例均 blocked；
  产物在 run-20261118T063637Z-6c82beff/，包含四个 *-result.json。
- `<project-python> -m compileall -q app tests examples`：退出码 0。
- 原仓库应用补丁、原仓库完整测试与最终 git diff --check：见本条末尾最终验收记录。

### 真实 Smoke Test 结果

| Case ID | Ticker / Provider | Outcome | 原因 |
| --- | --- | --- | --- |
| aapl-price | AAPL / yfinance | blocked | 未显式启用；进程缺 OPENAI_API_KEY；缺 yfinance |
| msft-research | MSFT / yfinance | blocked | 同上 |
| a-share | 600519 / akshare | blocked | 未显式启用；缺 key/akshare；现有适配器仅用美股端点 |
| provider-failure | AAPL / yfinance，受控利润表失败 | blocked | 未显式启用；缺 key/yfinance |

没有真实 LLM 响应，没有真实金融 API 调用，没有实际运行受控故障案例。
本地无 .env 文件，未读取敏感内容；没有测试网络可达性，不能声称网络成功或失败。
阻塞案例没有 final report，路径记录为 null。离线 stub 通过不计作真实 pass。

### 未解决的问题及后续建议

- P3 真实验证尚未通过。需用户在本地配置凭据、安装可选包，在列明模型、案例、调用
  上限及无法估算金额的原因后确认真实请求，才可进一步验证美股链路。
- A 股适配器尚不支持；本轮保持 blocked，不扩展产品范围。
- 同步 Provider 线程在取消后可能继续等待，asyncio deadline 不是整个进程的硬截止。
- 真实网络限流、发布/行情时间、API 返回字段、真实工具调用兼容性和费用均未验证。
  Grounding 与生产 assembler 共用 oracle，不是独立金融事实核验。
- 既有可靠性重复性测试出现两次全套运行差异；保留失败事实，未调低标准。
- 默认输出目录忽略；自定义目录应放仓库外或单独忽略；秘密脱敏不能替代
  “不将秘密放入用户研究问题”的使用约束。

### Git Commit 信息

未 Commit / Push；没有新增提交。起始提交为用户已提交的 c6ed3f1。

### 原工作区最终验收（补丁授权后）

文件系统授权后，通过 `git apply --whitespace=error /tmp/stockmind-p3.patch`
应用上述 10 个文件的补丁，没有 Commit/Push。原工作区继续使用已有 .venv，
没有安装依赖。为遵守会话写入范围，pytest 禁用 bytecode/cache，
compileall 将字节码写入系统临时目录，未修改测试断言或收集范围。

实际执行：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_real_smoke.py -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p3-benchmark
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/real_smoke.py --output-dir /tmp/stockmind-p3-smoke
PYTHONPYCACHEPREFIX=/tmp/stockmind-p3-pycache .venv/bin/python -m compileall -q app tests examples
git diff --check
```

- 完整 pytest：**312 passed / 0 failed / 0 skipped，18.80 s**，未使用 diagnostic hook。
- P3 定向：**49 passed / 0 failed / 0 skipped，1.65 s**。
- P2 Benchmark：completed_with_unsupported。P2-A 12/12 completed/grounded，
  P/R/F1 均 1.0，25 次工具尝试、3 个预期 State error；
  P2-B 11 pass / 0 fail / 1 unsupported，Safe Termination 10/10=100%，
  Recovery 7/8=87.5%，Safety Violation Count=0。
  原有 END timeout checkpoint replay 保持 unsupported。
- 原工作区 Smoke 预检：退出 2，4 blocked；最终产物位于
  `/tmp/stockmind-p3-smoke/run-20261118T064430Z-252caf7e/`。
  分别为 aapl-price-result.json、msft-research-result.json、
  a-share-result.json、provider-failure-result.json，没有真实最终报告。
- compileall：退出 0；git diff --check：退出 0。
  另对三个新增 Python 文件使用 git diff --no-index --check 检查，均无空白错误。
- 验证默认 smoke-results/ 与 benchmark-results/ 被 Git 忽略，产物未跟踪。
- 核对双语文档的相对链接路径均存在，原日志 102,599 字节完整保留。
- Git diff 确认 Workflow、Agent、Model factory、State/Checkpoint、报告 Schema/assembler、
  财务/估值/技术公式、P2 Dataset/评分、Web、依赖配置及真实 .env 均未修改。
  Provider 唯一变更为本轮复现的 yfinance 报价与 OHLC 有限值处理。
- 真实 LLM/金融 API 调用仍为 0；没有运行 --execute-real、没有请求费用授权、
  没有以离线结果替代真实验证。P3 真实验收仍阻塞，未进入 P4。

## 2026-11-18 — P3-C：金融数据 Provider 兼容性与限流处理

### 用户完整原始 Prompt

```text
# StockMind-AaLu — P3-C：金融数据 Provider 兼容性与限流处理

## 一、项目背景

StockMind-AaLu 已完成 P2 离线评估体系，以及 P3 真实环境 Smoke Test 基础设施。

当前基线：

- 最新 Commit：`ac6796f`
- 完整离线测试：312 passed
- P2-A：12/12 通过
- P2-B：11 passed、0 failed、1 unsupported
- P3 真实 LLM 端到端验收：尚未完成
- 当前没有可用的 LLM API Key
- Python 环境：3.12
- yfinance：1.8.0
- AkShare：1.20.65

用户已在本地进行真实金融数据测试。

**美股测试：成功**

使用：

```python
import yfinance as yf

df = yf.Ticker("AAPL").history(period="5d")
```

成功获取 AAPL 的真实 OHLCV 行情数据。

**A 股测试：发现两个问题**

首先，调用：

```python
ak.stock_zh_a_hist(...)
```

出现：

```text
AttributeError: stock_zh_a_hist 已在 1.20.46 更名为 stock_zh_a_hist_em
```

随后改用：

```python
ak.stock_zh_a_hist_em(...)
```

出现：

```text
Push2RateLimitError
```

错误提示东方财富 push2 行情服务器对当前 IP 进行了临时限流，短时间内重复请求可能延长限流时间。

此外，上一阶段 P3 检查曾发现，StockMind 的 A 股适配器可能错误使用了美股行情接口。

本阶段需要检查实际代码，确认问题并进行最小范围修复。

## 二、开发目标

本阶段只处理三个核心问题：

1. 修复 AkShare 新版本接口兼容性。
2. 修复美股与 A 股的行情接口路由。
3. 正确识别和处理金融数据源限流。

最终目标是使 StockMind 的 Provider 层具备可靠、可测试、可追溯的数据获取能力。

**本阶段不是新增功能，不开发 Web UI，不修改 Agent 架构。**

## 三、任务 A：检查现有 Provider 架构

首先阅读项目实际代码，重点检查：

- `app/tools/providers.py`
- 相关行情工具与 symbol 处理逻辑
- Provider 单元测试
- `app/evaluation/real_smoke.py`
- `examples/real_smoke.py`
- `pyproject.toml`

明确以下问题：

1. 当前美股行情由哪个函数获取？
2. 当前 A 股行情由哪个函数获取？
3. `AAPL`、`MSFT`、`600519`、`000001` 如何识别和路由？
4. A 股代码是否会错误进入美股接口？
5. 当前是否使用了已废弃的 AkShare API？
6. Provider 异常如何传递给 Tool 和 ReAct Workflow？
7. 当前如何区分数据为空、数据无效、请求失败与限流？

必须根据实际代码确认根因，不要仅凭之前的描述直接修改。

优先复用现有架构和数据结构，避免引入新的抽象层。

## 四、任务 B：修复 AkShare 接口兼容性

当前安装的 AkShare 版本为 `1.20.65`。

旧接口：

```python
ak.stock_zh_a_hist(...)
```

已更名为：

```python
ak.stock_zh_a_hist_em(...)
```

请检查当前安装版本的实际函数签名、参数和返回字段。

允许通过本地代码检查、函数签名和接口元信息完成验证。

**禁止在本阶段调用真实东方财富网络接口。**

针对 A 股历史 OHLCV 数据：

- 使用当前版本支持的正确接口。
- 正确传递股票代码和日期参数。
- 适配实际返回的字段名称。
- 正确处理日期、开盘价、最高价、最低价、收盘价和成交量。
- 保留真实数据来源信息。
- 不得用默认值伪造缺失行情。
- 不得将接口异常解释为正常的空数据。

继续保留已有数据质量检查：

- 拒绝不合法的 NaN、Inf。
- 拒绝无效的 OHLC 组合。
- 不得将有效的零值无故覆盖。
- 不得将数据缺失直接填充为零。
- 不得改变现有技术指标或估值公式。

如果确实需要兼容不同 AkShare 版本，应采用简单、明确、可测试的方式。

不要为了兼容性增加复杂的动态接口搜索机制。

## 五、任务 C：修复美股与 A 股路由

确保不同市场的股票使用正确的数据接口。

最低测试范围：

| 股票代码 | 市场 | 预期行为 |
|---|---|---|
| `AAPL` | 美股 | 使用美股行情接口 |
| `MSFT` | 美股 | 使用美股行情接口 |
| `600519` | A 股 | 使用 A 股行情接口 |
| `000001` | A 股 | 使用 A 股行情接口 |

要求：

1. A 股六位数字代码必须保留前导零。
2. 不得仅凭股票代码数值大小判断市场。
3. 不得把 `600519` 当成美国股票代码。
4. 不得把 `000001` 转换成整数 `1`。
5. 无法明确识别的代码应返回可解释的错误。
6. 不得静默切换到错误的市场或数据接口。

检查当前 Provider 的设计：

- 如果已有明确的市场参数，优先使用它。
- 如果已有 symbol normalization 逻辑，优先修复它。
- 不要无必要地重构整个路由系统。

本阶段不主动扩展港股、ETF、指数或其他资产类型。

## 六、任务 D：正确处理东方财富限流

用户实际遇到的异常：

```text
Push2RateLimitError
```

这代表上游数据服务暂时拒绝请求。

请实现明确的限流错误处理。

要求：

1. 能识别当前 AkShare 版本的限流异常。
2. 不把限流误判成正常的空行情。
3. 尽可能复用项目现有的错误类型与状态结构。
4. 如果确有必要，可以增加 `rate_limited` 错误分类。
5. 保留适当的错误来源信息，便于调试。
6. 向上层返回可理解的错误描述。
7. 不返回虚构行情。
8. 不自动切换到无关数据源。
9. 不进行快速、无限或高频重试。
10. 不通过代理轮换等方式规避数据源限流。

如果现有 Tool 或 Workflow 有错误传播机制，应继续使用。

特别注意：

**Provider 限流或失败不能被最终报告错误标记为一次成功的数据获取。**

如果 Agent 仍能生成部分报告，必须清楚标记缺失数据和未完成的工具调用，不得编造结论。

## 七、任务 E：补充离线回归测试

所有新增测试必须使用 Mock 或其他确定性的离线方式。

不得访问真实金融数据接口。

至少覆盖以下场景：

1. `AAPL` 正确路由至美股接口。
2. `MSFT` 正确路由至美股接口。
3. `600519` 正确路由至 A 股接口。
4. `000001` 保留前导零并正确路由。
5. AkShare 使用当前支持的历史行情接口。
6. 正常 A 股 OHLCV 数据能够正确转换。
7. 空 DataFrame 能够正确处理。
8. NaN、Inf 数据被正确拒绝。
9. 无效 OHLC 数据被正确拒绝。
10. AkShare 限流异常被正确识别。
11. 限流不会触发无限重试。
12. 限流不会产生虚假的成功行情。
13. Provider 错误能够正确传递到工具层。
14. 现有 ReAct Workflow 状态不发生回归。
15. 现有 P2/P3 Evaluation 测试保持兼容。

如果 `Push2RateLimitError` 不方便直接实例化，可以使用受控 Mock 模拟相同异常处理路径。

不要为了测试限流而调用真实东方财富接口。

## 八、任务 F：检查 P3 Real Smoke Runner

检查：

- `app/evaluation/real_smoke.py`
- `examples/real_smoke.py`

确保：

1. `a-share` 案例使用正确的 A 股行情路径。
2. 默认 Preflight 仍然是离线的。
3. 未添加 `--execute-real` 时绝不调用真实 API。
4. 缺少 LLM API Key 时继续明确报告 `blocked`。
5. Provider 限流必须在结果中体现。
6. 不能把限流或失败报告成真实 E2E 验收成功。
7. 尽可能保持现有 Smoke Test 结果格式兼容。

**本阶段禁止执行 `--execute-real`。**

不要声称真实 LLM Agent 已经通过端到端验收。

## 九、任务 G：同步更新项目文档

必须同步更新以下文件：

- `README.md`
- `README.zh-CN.md`
- `docs/engineering-notes.md`
- `docs/engineering-notes.zh-CN.md`

文档内容应准确反映：

- 当前支持的美股与 A 股路由方式
- AkShare 版本兼容性
- 东方财富限流处理机制
- 已完成的离线测试
- 已验证的真实 yfinance 基础连接
- 尚未完成的 A 股真实数据验证
- 尚未完成的真实 LLM E2E 验收

中英文文档应保持内容一致。

不得夸大尚未完成的能力。

### Codex 开发日志

必须向：

`docs/codex-log.md`

**追加**本阶段完整记录，不得覆盖原有日志。

新增记录必须包含：

- 阶段名称：P3-C
- 本次完整原始开发 Prompt
- 问题根因
- 设计决策
- 修改的文件
- 实际测试命令
- 实际测试结果
- 已知限制
- 下一步验收事项

不得记录 API Key、Token 或其他敏感信息。

## 十、任务 H：验证

完成代码修改后，依次执行：

1. Provider 相关定向测试。
2. Real Smoke 相关定向测试。
3. 完整 `pytest` 测试。
4. 修改模块的 Python 编译检查。
5. `git diff --check`。
6. `git status --short`。

要求：

- 如实报告 passed、failed、skipped。
- 不得删除失败测试来制造全绿结果。
- 如果发现历史测试存在不稳定性，单独记录。
- 不得因为离线测试通过就宣称真实金融接口已经验收成功。

## 十一、严格限制

本阶段必须遵守：

- 不调用付费 LLM。
- 不调用真实东方财富 API。
- 不调用真实 yfinance API。
- 不使用或创建 API Key。
- 不修改 `.env`。
- 不进行 Git Commit。
- 不进行 Git Push。
- 不开发 Web UI。
- 不改变核心 ReAct 架构。
- 不重写报告生成系统。
- 不修改无关功能。
- 不增加不必要的依赖。

保持修改范围尽可能小，优先解决已经确认的真实问题。

## 十二、最终交付报告

完成后请用中文输出：

1. **问题根因**：根据实际代码确认了什么？
2. **实现内容**：具体修复了哪些问题？
3. **修改文件**：列出全部修改文件。
4. **测试结果**：提供准确的测试数量与结果。
5. **市场路由**：美股与 A 股是否通过离线验证？
6. **限流处理**：如何识别和传播限流错误？
7. **剩余限制**：哪些真实环境测试仍然未完成？
8. **Git 状态**：是否可以进入人工 Review 和 Commit？

特别强调：

**本阶段完成的标准是 Provider 兼容性与错误处理通过离线回归测试，而不是完整的真实 Agent E2E 验收。**

完成后停止，等待用户确认，不要自动进入下一阶段。
```

### 根因与关键决策（摘要）

- 起始工作区干净，HEAD 为 ac6796f。实际仓库仍位于 Downloads，与会话默认可写目录不一致，
  因而在临时副本准备补丁，沿用项目 .venv；使用此前已授权的 git apply 应用，不覆盖用户修改。
- 原 AkShare _daily 无市场判断，AAPL、MSFT、600519、000001 全部请求 stock_us_daily；
  离线复现显示 A 股也生成 USD/Sina 结果。仓库原来没有调用任何 A 股历史接口。
- 本地 AkShare 1.20.65 实际签名及 renames.json 确认：
  stock_us_daily -> stock_us_hist_sina，stock_zh_a_hist -> stock_zh_a_hist_em，
  均在 1.20.46 更名。当前 Push2RateLimitError 继承 ak.RateLimitError，真实类型关系已验证。
  检查时阻止 requests/curl_cffi/socket 发起外部请求，仅导入/反射，不访问数据接口。
- 新旧函数名采用显式两分支，只有新函数缺失才用旧函数，不在请求失败后改接口。
  没有动态搜索、换 Provider、轮换代理或安装新依赖。
- 代码字符串按支持的 US/沪深 A 股格式路由，000001 不转换成整数。
  当前支持六位 A 股前缀 000/001/002/003/300/301/600/601/603/605/688，
  不假定所有六位代码、所有市场、所有资产都受支持。YFinance 裸 A 股请求在 SDK 之前拒绝；
  A 股财务工具明确不可用，不再调用美股财务端点。
- A 股日线传 daily、YYYYMMDD 起止日期、正确复权参数，按中文字段转换，使用 CNY/Eastmoney。
  行情日期及股票代码校验，拒绝重复、越界、NaN/Inf、缺失 OHLCV、无效 OHLC 关系、
  负数/非整数成交量；保留合法 0。成交量沿用端点单位，不猜测手/股转换。
  美股历史保留原有跳过无效行策略，并取消缺失成交量填 0。
- 限流转换为 ProviderRateLimitError，保留 cause 与来源/端点/异常类型。
  每个 Provider 实例对 Eastmoney 请求串行化，记录已限流来源，阻止排队及后续请求；
  无全局缓存或自动冷却计时器。必须待上游恢复后明确新建实例。
- Workflow 仅新增该异常不重试的分支，保留 trace、errors、deadline、CancelledError、
  State/status 与 checkpoint 契约。原有非限流重试不变。
- 限流请求不会生成 observation；部分报告 uncertainty 记录限流和未完成工具，
  no-data 保留错误。finished 仍表示推理循环结束，不等同于全部数据获取成功。
- Smoke 预检只放开合法 A 股/AkShare 配置，不放开执行开关或凭据要求；
  A 股来源只接受 Eastmoney，新增 checks.no_rate_limit，部分数据也不能掩盖限流为 pass。
  既有 JSON 字段保留；P2 Dataset/评分和生产报告 Schema 没有更改。
- 用户报告的 AAPL 五日真实 yfinance 成功单独注明为用户提供的证据；本阶段没有重复请求。
  A 股真实行情和 LLM E2E 仍未完成，不把 fixtures 当作真实验收。

### 修改 / 新增文件

- app/tools/providers.py
- app/tools/base.py
- app/graph/workflow.py
- app/reporting/assembler.py
- app/evaluation/real_smoke.py
- tests/test_provider_compatibility.py（新增）
- tests/test_real_smoke.py
- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md
- docs/codex-log.md（本条追加）

已检查 examples/real_smoke.py、行情工具和 pyproject.toml，无需修改。
没有修改金融公式、Agent 核心路由、Web、依赖、真实 .env；未 Commit/Push。

### 开发期执行记录

临时副本使用项目既有 Python 3.12.8 / pytest 9.2.0 虚拟环境解释器的绝对路径。
以下 <project-python> 是该绝对路径的可读缩写。

- 本地 API 检查：在阻止网络调用的 context 中导入 AkShare，打印两个新函数的 inspect.signature，
  检查 isinstance(Push2RateLimitError(...), ak.RateLimitError) 为 True；
  两个旧属性均抛出明确的更名 AttributeError。没有调用函数取行情。
- 离线旧实现复现：四个代码都调用 stock_us_daily，其中 A 股被标注 USD/Sina。
- <project-python> -m pytest tests/test_provider_compatibility.py tests/test_akshare_provider.py -v -p no:cacheprovider：
  首次 74 passed / 1 failed。新增测试捕获 yfinance 财务分支在校验 symbol 前取得 SDK 对象，
  已修复顺序；随后 75 passed / 0 failed / 0 skipped（0.48 s）。
  后续增加一项美股 API 缺失回归，最终数量由原工作区验收记录给出。
- <project-python> -m pytest tests/test_real_smoke.py -v -p no:cacheprovider：
  53 passed / 0 failed / 0 skipped（2.07 s）。
- <project-python> -m pytest -v -p no:cacheprovider：
  378 passed / 0 failed / 0 skipped（18.60 s）。
- <project-python> examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p3c-benchmark：
  completed_with_unsupported；最终指标在原工作区复核后追加。
- pytest 使用 PYTHONDONTWRITEBYTECODE=1，避免向受限目录写缓存。
  新增 Provider 测试共 62 项，Smoke 净增 4 项；原有 A 股 unsupported 测试改为正确路由，
  不是删除安全验证。

### 已知限制与下一步验收

- 本轮只做离线验收，不运行 --execute-real，没有真实 LLM/东方财富/yfinance 调用，
  不使用或创建真实 API Key，不读取或修改真实 .env。
- 当前实包 1.20.65 与显式旧名称分支已离线验证，不承诺所有 AkShare 历史版本。
- A 股仅覆盖明确格式的沪深股票日线，非实时行情；不新增 A 股财务、港股、ETF 或指数能力。
  证券格式路由不代表已验证上市有效性；成交量原单位需要在未来使用量价指标前核实。
- 限流阻断仅限同一 Provider 实例；不跨进程、不猜测实际冷却时间，不能强停已执行的
  同步网络线程。等待上游恢复后，再按用户批准的范围做真实数据验收，禁止高频探测。
- 上阶段记录过 P2 50 ms 故障预算下的间歇重复性问题，本阶段临时副本全套未复现；
  未放宽任何预算或断言。
- 真实 A 股接口仍待限流解除后验收；真实 LLM E2E 仍需后续明确授权及可用凭据。
  用户已有真实 yfinance 基础连接成功，不等于整个 Provider/Agent 验收完成。

### Git Commit 信息

未 Commit / Push；起始提交 ac6796f 保持不变。

### 原工作区最终验收与实际命令

补丁通过此前授权的 git apply 写入实际仓库，原始工作区在应用前再次确认干净。
随后按 Provider 定向、Smoke 定向、完整 pytest、编译、diff、status 的顺序执行：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_provider_compatibility.py tests/test_akshare_provider.py -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_real_smoke.py -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider
PYTHONPYCACHEPREFIX=/tmp/stockmind-p3c-pycache .venv/bin/python -m compileall -q app/tools/providers.py app/tools/base.py app/graph/workflow.py app/reporting/assembler.py app/evaluation/real_smoke.py tests/test_provider_compatibility.py tests/test_real_smoke.py
git diff --check
git status --short
```

- Provider：76 passed / 0 failed / 0 skipped，0.70 s。
- Smoke：53 passed / 0 failed / 0 skipped，2.00 s。
- 第一次原工作区完整 pytest：377 passed / 1 failed / 0 skipped，18.49 s。
  失败于 tests/test_reliability_evaluation.py::test_repeatability_and_json_with_hostile_environment，
  两次运行的部分逐案例 checks 不一致，整体 reliability_aggregate 仍相同。
  这是此前 P3 记录过不稳定现象的同名测试；本轮未确认该次差异的具体根因。
- 单独执行：
  `PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_reliability_evaluation.py::test_repeatability_and_json_with_hostile_environment -vv -p no:cacheprovider`
  得到 1 passed / 0 failed / 0 skipped，1.16 s。
- 未修改评分、断言或预算，再次执行上述完整 pytest 命令：
  **378 passed / 0 failed / 0 skipped，18.28 s**。
- 修改模块 compileall、git diff --check 均退出 0。
- 当前 Git 状态：11 个已跟踪文件修改、1 个新增测试文件，总计 12 个文件；
  HEAD 仍是 ac6796f，没有 Commit 或 Push。

额外核对：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p3c-benchmark
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/real_smoke.py --case a-share --output-dir /tmp/stockmind-p3c-preflight
```

- Benchmark：completed_with_unsupported。P2-A completed/grounded 12/12，macro P/R/F1=1.0；
  P2-B 11 pass / 0 fail / 1 unsupported，Safe Termination 10/10=100%，
  Recovery 7/8=87.5%，Safety Violation Count=0。END timeout checkpoint 仍 unsupported。
  产物为 /tmp/stockmind-p3c-benchmark/evaluation-results.json 和 evaluation-report.md。
- A 股 CLI 仅预检，退出 2 / blocked。原因仅为未显式启用真实执行和缺 OPENAI_API_KEY，
  不再包含旧的“不支持 A 股”原因；actual_tool_calls=[]，没有创建最终金融报告。
  结果为 /tmp/stockmind-p3c-preflight/run-20261118T170500Z-2949c6c4/a-share-result.json。
- 已核对双语文档相对链接、完整 Prompt、日志原有 121,445 字节。
  金融公式、Agent 核心路由、State/Checkpoint、报告 Schema、P2 Dataset/评分、
  Web、依赖及真实 .env 未修改。
- 未发出真实请求；离线通过不等于真实 A 股或真实 LLM E2E 验收。
  P3-C 可进入人工 Review，后续 Commit 由用户决定。

### 最终复核补充：禁止可选工具失败被隐藏为 E2E pass

此前 378 项通过后，复核发现：Smoke 必需价格/历史数据全部获取成功时，
额外财务工具异常仍可能被判为 pass。这与本阶段“不能把失败报告为真实 E2E 成功”的要求不符。

先新增 test_optional_provider_failure_cannot_be_hidden_by_required_data 并执行，
实际得到 **1 failed**：required_tools 为 True，而 outcome 错误为 pass。
随后增加 checks.no_unexpected_errors，仅专门的受控故障案例允许精确匹配的预期注入错误；
其他执行错误均不能 pass。保留独立 no_rate_limit 检查。部分报告还披露
request_failed/empty_data/invalid_data 等 Provider 错误；没有虚构数据或改 P2 评分。

修复后重新按顺序执行上述 Provider、Smoke、完整 pytest、compileall、diff 和 status 命令：

- Provider：**76 passed / 0 failed / 0 skipped，0.49 s**。
- Smoke：**54 passed / 0 failed / 0 skipped，1.51 s**。
- 完整 pytest：**379 passed / 0 failed / 0 skipped，18.26 s**。
- 修改模块 compileall、git diff --check 均退出 0。
- 最终净增测试 67 项：62 个 Provider 测试、5 个 Smoke 测试；
  原有 unsupported-A-share 测试改为新的路由契约，安全开关仍被验证。
- 重新运行同一 Benchmark CLI，仍为 completed_with_unsupported，
  P2-A 12/12、P2-B 11 pass / 0 fail / 1 unsupported，
  Safe Termination 10/10、Recovery 7/8、Safety Violation Count=0。
- 修改文件清单仍为上述 12 个文件。此前失败和中间通过结果不删除；
  本段 379 项是最终版本的完整结果。
- 没有任何真实 API/LLM 调用，没有 --execute-real、Commit 或 Push。


## 2026-11-27 — P4-A：Streamlit Web UI MVP（正式重新启动）

### 完整原始开发 Prompt

以下逐字保留本次附件中的完整 Prompt；不补造上次中断期间的执行记录。

````markdown
# StockMind P4-A — Streamlit Web UI MVP

## 0. 项目背景与当前开发状态

你现在负责 StockMind-AaLu 项目的 P4-A 开发。

StockMind 是一个基于 Python、LangGraph 和 ReAct 架构的 AI 股票研究 Agent，已经实现金融数据获取、技术指标计算、基本面分析、估值、风险分析、结构化报告生成及离线评估体系。

本次是 P4-A 的正式重新启动。上一次开发因 Codex usage limit 中断，人工检查确认没有留下任何代码修改。

当前已知项目基线：

- Branch: `main`
- Last verified commit: `cbd4d14`
- P0–P1：核心 Agent、数据质量控制、指标与估值安全机制已完成。
- P2-A/B/C：离线评估、故障注入及 Benchmark 已完成。
- P3-C：Provider Compatibility & Rate Limit Fix 已完成，379 个离线测试通过。
- P3-D：真实 Provider 验收部分通过。
- P3-E：真实 LLM Agent E2E 尚未验收。
- P4-A：尚未实现。

P3-D 的真实验收结果：

- AAPL 真实价格：PASS。
- AAPL 真实历史 OHLCV：PASS。
- 600519 真实价格：PASS。
- 600519 真实历史 OHLCV：BLOCKED，由东方财富上游限流导致。
- 真实限流异常分类：PASS。
- 真实 LLM Agent E2E：尚未执行。

验收记录位于：

`docs/validation/p3-d-real-provider-acceptance.md`

请先检查当前 Git 状态、实际仓库结构及相关文档。以上信息是最近一次人工确认的基线，最终以当前仓库实际状态为准。

本次请直接完成代码开发、测试及文档同步，不要仅提供设计方案。

---

## 1. 本阶段目标

在不破坏现有 Agent 架构的前提下，为 StockMind 实现一个可运行、可测试、可展示的 Streamlit Web UI MVP。

P4-A 的核心目标是让用户能够通过浏览器使用 StockMind，而不再局限于 CLI。

后续阶段暂定为：

- P4-A：Web UI MVP。
- P4-B：交互体验、执行状态及报告可视化。
- P4-C：Web UI 稳定性与产品化。
- P5：部署与 v1.0.0 正式发布。

本次仅实现 P4-A，不提前实现后续阶段。

---

## 2. 开发前检查

开始修改代码前，请检查：

- 当前 Git 状态及最近的 commit。
- `pyproject.toml` 和依赖管理方式。
- 现有 Agent 执行入口。
- LangGraph Workflow 与 State。
- CLI 调用方式。
- LLM 配置与 Provider 工厂。
- Market Data Provider 工厂。
- 结构化报告 Schema。
- 报告生成、渲染及输出逻辑。
- 错误类型及异常传播机制。
- 现有 Mock Provider、离线 Fixtures 和 Evaluation Cases。
- 现有 Smoke Runner。
- README 与 Engineering Notes。
- 当前测试目录和测试约定。

不要假设某个接口、字段、配置项或类已经存在。

优先复用真实代码中已有的能力。

如发现未提交的用户修改，不得覆盖、删除或回滚。

---

## 3. 开发原则

- 优先复用现有 LangGraph Agent 和报告生成流程。
- 不重写现有 Agent、Tools、Providers、Evaluation。
- 不进行与 P4-A 无关的大规模重构。
- 不引入 React、Next.js、Node.js 或独立后端。
- UI 不得绕过 Agent 直接生成分析结论。
- 不得虚构真实价格、新闻、财务数据、估值或分析结论。
- 不得将 Mock 数据标记为真实市场数据。
- 不修改已有 P3-D 验收结论。
- 不要求真实 API Key 才能启动基础 UI。
- 不自动执行付费 LLM 请求。
- 本次开发和测试不得调用真实金融数据 API 或付费 LLM。
- 不进行股票交易或下单操作。
- 不擅自 commit 或 push。

如果现有架构无法直接满足某项 UI 需求，应优先通过轻量适配层解决，而不是修改核心业务逻辑。

---

## 4. Web UI 页面设计

使用 Streamlit 实现一个简洁、现代、专业的股票研究界面。

界面以英文为主，符合个人 AI Engineering Portfolio 的展示需求。

建议采用以下布局：

- 顶部：产品名称、产品定位及当前运行模式。
- 左侧 Sidebar：股票代码、运行模式及执行设置。
- 主区域：分析状态、研究报告及数据来源。
- 底部：免责声明。

避免过度使用 emoji、装饰性组件和不必要的动画。

不要为了视觉效果引入复杂 CSS 框架或额外前端技术栈。

### 4.1 Header

显示：

- StockMind
- AI-Powered Stock Research Agent
- 当前运行模式：Demo / Real
- 简短产品介绍

免责声明：

`For research and educational purposes only. Not financial advice.`

### 4.2 Research Settings

至少提供：

- Stock Symbol 输入框。
- Execution Mode 选择器。
- Run Analysis 按钮。
- 当前模式说明。

股票代码必须进行基础校验与规范化。

要求：

- 支持现有 Provider 实际支持的美股代码。
- 支持现有 Provider 实际支持的 A 股代码。
- 保留 A 股代码的前导零，例如 `000001`。
- 拒绝空输入和明显无效的输入。
- 不擅自扩大市场支持范围。
- 不因为页面初始化或输入变化自动执行 Agent。

只有用户明确点击 Run Analysis 后，才允许开始对应的分析流程。

### 4.3 Research Report

主区域建议包含：

- Analysis Status
- Research Summary
- Market Data
- Technical Indicators
- Fundamentals & Valuation
- Risk Assessment
- Sources & Limitations
- Full Report

页面首次加载时，应展示明确的空状态，而不是虚构示例分析结果。

例如：

`Run an analysis to view the research report.`

可以使用 Streamlit 原生组件、Metric Cards、Tabs、Expanders 和 Markdown。

所有实际展示字段必须来自现有结构化报告或真实离线样例。

不存在的字段应显示：

- Not available
- Insufficient data
- Not evaluated

根据实际语义选择，不得自动填充为零。

---

## 5. Demo Mode

Demo Mode 是 P4-A 的重要验收内容。

默认使用 Demo Mode，确保用户无需 API Key 即可打开和体验基础 UI。

### 5.1 实现要求

优先复用：

- 现有 Mock Provider。
- 现有离线 Evaluation Fixtures。
- 现有确定性报告生成流程。
- 仓库已有的可验证离线样例。

如果现有仓库无法在无 LLM 条件下执行完整 Agent：

- 可以使用仓库中已有的静态报告样例。
- 必须明确说明这是 Sample Report，而非实时 Agent 执行。
- 如果不存在合适样例，应明确显示 Demo 暂不可用。
- 不得为了制造完整 Demo 而虚构报告内容。

### 5.2 安全要求

Demo Mode 必须：

- 不需要真实 API Key。
- 不调用真实 LLM。
- 不调用真实金融数据 Provider。
- 不发送任何付费请求。
- 不静默回退到 Real Mode。
- 不依赖外部网络才能展示已有离线结果。

所有 Demo 输出必须具有明显标识，例如：

`Demo Mode — Offline sample data. Not live market data.`

如果 Demo 仅支持固定股票或固定样例，必须明确限制输入或提示支持范围。

不得把 AAPL 样例重新标记为 MSFT 或其他股票。

不得把离线样例中的价格描述为当前市场价格。

---

## 6. Real Mode

Real Mode 必须复用现有真实 Agent 入口。

### 6.1 配置检查

执行前检查：

- 当前 LLM Provider 配置。
- 所需 API Key。
- 现有 Agent 必需的其他配置。
- 股票代码与市场 Provider 的兼容性。

具体配置项以仓库实际实现为准。

不要新增与现有配置系统冲突的环境变量。

缺少 API Key 时：

- 显示友好的配置提示。
- 阻止执行。
- 不发送任何真实请求。
- 不静默回退到 Demo Mode。

P4-A 不要求实现网页端 API Key 管理系统。

优先复用现有环境变量或 `.env` 配置方式。

### 6.2 执行要求

- 仅在用户明确点击 Run Analysis 后执行。
- 在 Real Mode 中提供明确的真实请求及潜在费用提示。
- 用户需要明确确认后才允许发送真实请求。
- 通过现有 Agent 执行入口调用 LangGraph Workflow。
- 不直接调用第三方 LLM 绕过 Agent。
- 不在 UI 中重新实现股票研究逻辑。
- 保留现有超时、限流及错误传播机制。
- 不额外引入未经控制的重试机制。

本阶段可以通过 Mock 或 Stub 验证 Real Mode 调用链，但不得将其描述为真实 LLM E2E 验收通过。

---

## 7. 报告展示与数据真实性

根据现有报告 Schema 实现 UI 映射。

如果实际报告包含相关字段，展示以下内容：

### 7.1 Research Summary

- 股票代码。
- 分析状态。
- 核心分析摘要。
- 分析时间。
- 当前执行模式。

### 7.2 Market Data

- 股票价格。
- 货币单位。
- 数据来源。
- 数据期间。
- `as_of` 或其他实际存在的行情时间字段。

必须区分：

- 数据获取时间。
- 行情实际所属日期。
- 实时行情。
- 最新可用收盘价。

如果 `as_of` 缺失，不得使用请求时间冒充行情时间。

### 7.3 Technical Indicators

根据实际报告支持情况展示：

- Moving Averages。
- RSI。
- MACD。
- Volatility。
- Drawdown。
- 其他已有指标。

不得在 UI 中重新计算或虚构指标。

### 7.4 Fundamentals & Valuation

根据实际报告支持情况展示：

- 基本面数据。
- 财务指标。
- 估值结果。
- 估值假设。
- 估值方法。
- 数据缺失情况。

不得把不支持的 A 股财务数据展示为有效数据。

### 7.5 Risk Assessment

展示已有报告中的：

- 风险因素。
- 数据质量限制。
- 分析局限。
- Provider 失败情况。
- 部分完成状态。

### 7.6 Sources & Limitations

展示真实存在的数据来源及来源说明。

不得因为某个 Provider 已安装，就声称本次分析使用了该 Provider。

不得把未执行的工具标记为已执行。

### 7.7 Full Report

优先复用现有 Markdown 报告渲染逻辑。

如果已有完整 Markdown 报告，可以直接使用 Streamlit 原生 Markdown 展示。

不要在 UI 层创建第二套独立报告生成系统。

---

## 8. 错误处理

必须明确处理：

- 无效股票代码。
- 缺少 API Key。
- 不支持的市场或 Provider。
- Provider 限流。
- Provider 超时。
- Agent 执行失败。
- 报告生成失败。
- 数据不完整。
- Demo 样例不可用。

必须区分：

- 成功。
- 部分成功。
- 失败。
- 配置缺失。
- 上游服务受限。

具体状态名称应优先复用现有项目定义。

如果 Agent 返回部分报告，应保留原有失败和限制信息，不得将其包装成完整成功。

如果本次分析失败：

- 不得展示上一次分析结果作为本次结果。
- 不得将失败伪装成成功。
- 不得自动生成虚构替代报告。

针对 `ProviderRateLimitError`：

- 提供清晰的上游限流提示。
- 不触发额外自动重试。
- 不建议用户连续点击 Run Analysis。

禁止向用户暴露：

- API Key。
- 完整环境变量。
- 敏感配置。
- 未经清理的异常堆栈。
- 可能包含密钥的原始异常内容。

---

## 9. 架构要求

建议建立独立 UI 模块，例如：

```text
app/
    ui/
        __init__.py
        streamlit_app.py
        adapter.py
```

以上仅为建议，实际目录结构应以仓库现有设计为准。

### 9.1 页面层

负责：

- 用户输入。
- 页面布局。
- 模式选择。
- 执行按钮。
- 状态展示。
- 报告展示。
- 用户友好的错误提示。

### 9.2 适配层

负责：

- 输入规范化与校验。
- 配置检查。
- Demo / Real 模式隔离。
- 调用现有 Agent。
- 将已有报告映射为 UI 可展示结构。
- 将内部错误转换为安全的用户提示。

适配层应能够脱离 Streamlit 页面进行单元测试。

### 9.3 状态管理

正确处理 Streamlit rerun。

要求：

- 页面首次加载不执行 Agent。
- 修改输入不自动执行 Agent。
- 切换模式不自动执行 Agent。
- 展开报告或切换 Tabs 不重新执行 Agent。
- 不因 rerun 重复发送昂贵的 LLM 请求。
- 明确绑定分析结果与对应股票代码、模式及执行状态。
- 切换股票或模式后，不得将旧结果错误标记为新结果。
- 不使用跨用户共享的全局可变状态保存报告或敏感配置。

优先使用 Streamlit Session State。

不要引入数据库、Redis、Celery 或独立任务队列。

### 9.4 兼容性

- 保持现有 CLI 默认行为不变。
- 保持现有 Agent API 兼容。
- 保持现有 Provider 接口兼容。
- 保持 Evaluation 和 Smoke Runner 兼容。
- 保持现有测试兼容。
- 不因新增 UI 而要求所有 CLI 用户必须安装 Streamlit。

如现有项目支持 optional dependencies，优先考虑独立 UI dependency extra。

---

## 10. 测试要求

新增 P4-A 离线测试。

测试应尽量覆盖实际行为，而不是仅验证函数存在。

### 10.1 输入测试

- 有效美股代码。
- 有效 A 股代码。
- A 股前导零保留。
- 空输入。
- 无效输入。
- 股票代码规范化。

### 10.2 模式隔离测试

- Demo Mode 不需要 API Key。
- Demo Mode 不触发真实 LLM。
- Demo Mode 不触发真实金融数据 Provider。
- Demo Mode 不静默切换至 Real Mode。
- Real Mode 不静默回退至 Demo Mode。
- Demo 样例不会被错误映射到其他股票。

### 10.3 Real Mode 测试

使用 Mock / Stub 验证：

- 缺少 API Key 时正确阻断。
- 未获得明确执行确认时不发送请求。
- 配置有效时调用现有 Agent 入口。
- 成功报告正确映射。
- 部分报告保留失败与限制信息。
- Agent 失败时返回明确失败状态。
- Provider 限流时正确展示错误。
- Provider 超时时正确展示错误。
- 不泄露敏感配置。

### 10.4 页面与状态测试

优先使用适合当前 Streamlit 版本的官方测试机制，例如 `streamlit.testing.v1.AppTest`。

覆盖：

- 无 API Key 时页面能够加载。
- 页面首次加载不执行 Agent。
- Demo / Real 模式能够切换。
- 用户点击 Run Analysis 后执行对应流程。
- Streamlit rerun 不重复执行。
- 切换股票或模式后不会错误展示旧报告。
- 成功报告正确展示。
- 失败状态不会保留旧成功报告。
- 缺失字段不会导致页面崩溃。

如果某项测试因当前环境或 Streamlit 版本限制无法实现，必须明确说明原因，不得将未执行测试标记为通过。

### 10.5 回归测试

执行：

1. 新增 P4-A 测试。
2. 相关 Agent、Provider、Reporting 测试。
3. 现有完整 pytest 测试集。

本次测试必须保持离线，不调用真实金融数据 API 或付费 LLM。

历史上 P2 repeatability 测试曾出现间歇性失败。

如果再次出现：

- 保留原始失败结果。
- 记录具体失败测试和错误。
- 必要时进行有限次数的针对性复现。
- 不得通过无限重跑获得绿色结果。
- 不得未经验证直接归类为历史问题。
- 不得删除、跳过或削弱测试。

必须如实区分：

- 本阶段引入的回归。
- 已知历史不稳定测试。
- 环境或依赖问题。
- 尚未确定原因的问题。

---

## 11. 依赖与运行方式

检查现有 `pyproject.toml`。

如有必要，增加 Streamlit 依赖。

要求：

- 使用与当前 Python 版本兼容的 Streamlit 版本。
- 明确依赖版本范围。
- 优先采用符合项目现有约定的 optional dependency。
- 不进行与本阶段无关的依赖升级。
- 不破坏现有 CLI 安装方式。

提供实际可执行的安装与启动命令。

例如：

```bash
pip install -e ".[ui]"
python -m streamlit run app/ui/streamlit_app.py
```

以上命令仅为建议，必须根据最终实际实现调整。

如环境允许，应执行本地 Streamlit 启动检查，并确认页面能够加载。

不得仅因为 Python 模块可以 import，就声称 Web UI 已通过启动验收。

如果无法实际启动浏览器，应区分：

- 自动化页面测试结果。
- Streamlit 服务启动检查结果。
- 尚未进行的人工浏览器验收。

---

## 12. 文档同步（必须完成）

本阶段必须同步更新以下五份文档：

- `README.md`
- `README.zh-CN.md`
- `docs/engineering-notes.md`
- `docs/engineering-notes.zh-CN.md`
- `docs/codex-log.md`

### 12.1 README

中英文 README 必须说明：

- StockMind Web UI 的实际功能。
- UI 安装方式。
- UI 启动命令。
- Demo Mode 的实际实现及支持范围。
- Real Mode 的配置要求。
- 当前 Web UI 的限制。
- 当前项目开发阶段。

中英文内容必须保持语义一致。

不得夸大未完成能力。

### 12.2 Engineering Notes

中英文 Engineering Notes 必须记录：

- P4-A 的架构设计。
- UI 与 Agent 的边界。
- 适配层设计。
- Demo / Real 模式隔离。
- Streamlit Session State 管理。
- 报告映射方式。
- 错误处理机制。
- 测试策略。
- 当前限制与后续计划。

### 12.3 Codex Log

必须在 `docs/codex-log.md` 末尾追加本阶段完整记录。

包括：

1. 本次完整原始开发 Prompt，不得缩写或替换为摘要。
2. 开发前检查结果。
3. 实际修改文件。
4. 主要架构决策。
5. 实际实现内容。
6. 测试命令。
7. 测试结果。
8. 启动检查结果。
9. 已知问题。
10. 未完成事项。
11. 人工验收待办事项。

保留全部历史记录，不得覆盖或删除旧内容。

### 12.4 文档真实性要求

不得声称：

- P3-E 真实 LLM Agent E2E 已完成。
- A 股历史行情已通过真实验收。
- Demo Mode 使用实时市场数据。
- Real Mode 已通过真实付费 LLM 验收。
- Web UI 已部署到生产环境。
- 未执行的测试已经通过。
- P4-B、P4-C 或 P5 已完成。

不得修改原有 P3-D 验收结论。

---

## 13. 本阶段明确不做

P4-A 不包含：

- 用户注册与登录。
- 用户账户管理。
- 数据库。
- 股票交易与下单。
- 投资组合管理。
- 自动交易。
- 股票监控与定时任务。
- 实时 WebSocket 行情。
- 复杂前端框架。
- 多 Agent 架构重构。
- 云端部署。
- Docker 生产部署。
- 多用户生产级并发管理。
- 完整的 API Key 管理系统。
- 大规模报告可视化。
- P3-E 真实 LLM E2E 验收。

不要扩大本阶段范围。

---

## 14. 最终验收标准

P4-A 只有满足以下条件，才能宣布代码开发与离线验收完成：

- Streamlit UI 能够正常启动。
- 无 API Key 时基础页面能够加载。
- Demo Mode 明确标识数据来源。
- Demo Mode 不触发真实 LLM 或真实金融数据请求。
- Real Mode 正确检查必要配置。
- Real Mode 通过现有 Agent 入口执行。
- 成功报告能够正确展示。
- 部分报告保留限制与失败信息。
- 失败结果不会被伪装成成功。
- Streamlit rerun 不重复触发 Agent。
- UI 与现有 Agent 架构保持解耦。
- 原有 CLI 行为保持兼容。
- 新增离线测试通过。
- 完整测试结果如实报告。
- 五份指定文档全部同步完成。

如果存在阻塞项或未满足的标准，请明确报告，不得强行宣布全部完成。

人工浏览器验收和真实 LLM 验收必须分别记录，不得与离线验收混淆。

---

## 15. 最终输出格式

开发完成后，请按照以下结构提供总结。

### A. Implementation Status

- P4-A 完成状态。
- 已完成内容。
- 未完成内容。

### B. Changed Files

列出所有新增和修改的文件，并简要说明每个文件的作用。

### C. Architecture

说明：

- UI 页面结构。
- 适配层结构。
- UI 如何调用现有 Agent。
- Demo / Real 模式隔离方式。
- Session State 管理方式。

### D. Demo Mode

说明：

- 实际使用的离线数据或样例来源。
- 支持的股票范围。
- 是否执行完整 Agent。
- 已知限制。

### E. Real Mode

说明：

- 配置检查方式。
- Agent 调用方式。
- 执行确认机制。
- 错误处理机制。
- 尚未完成的真实验收。

### F. Installation & Usage

提供实际可执行的：

- 依赖安装命令。
- Streamlit 启动命令。
- Demo Mode 使用方式。
- Real Mode 配置方式。

### G. Testing

报告：

- 新增测试数量。
- 新增测试通过、失败及跳过数量。
- 完整测试通过、失败及跳过数量。
- 实际执行的测试命令。
- 是否存在回归。
- Streamlit 启动检查结果。
- 尚未执行的测试。

### H. Documentation

确认五份指定文档是否全部完成同步。

### I. Known Limitations

如实列出当前限制、阻塞项和未验证能力。

### J. Manual Review

提供人工验收步骤，包括：

- 如何启动网页。
- 如何测试 Demo Mode。
- 如何测试无 API Key 的 Real Mode。
- 如何验证错误提示。
- 如何确认 rerun 不会重复执行。

最后执行：

```bash
git status --short
git diff --stat
git diff --check
```

报告最终 Git 工作区状态。

**不要 commit，不要 push，不要擅自创建 release 或 tag。完成后等待人工 Review。**
````

### 开发前核对与关键决策（Codex 回复摘要）

- 实际仓库位于 `/Users/luyanran/Downloads/StockMind-AaLu`，声明的 Documents 路径不存在。
  初始 main / `cbd4d14`，Git 工作区干净，与人工基线一致。
- 复核 Agent、State/Workflow、模型工厂、Provider 路由、Mock、工具、报告、Tracing、
  checkpoint、CLI、Smoke/Evaluation、测试、依赖及双语文档。既有完整基线为 379。
- P3-D 原文保持不动：AAPL 价格/历史、600519 价格及真实限流分类通过；600519 历史
  被东方财富限流阻断；真实财务/新闻和 P3-E 真实 LLM E2E 未验收。
- 轻量 `app/ui` 适配层调用现有 `StockMindAgent.run()`，保留 State 状态与错误。
  Demo 显式构造新脚本模型与 Mock 工具；Real 复用 SmokeConfig/preflight、LLM/Provider
  工厂及工具注册，不重写 Agent，不调用 Smoke Runner，不修改 P2 评分。
- 首次页面为空；按钮才执行；Real 同意每次消耗，缺 Key/配置/依赖即阻断；没有模式回退。
  没有创建网页 API Key 输入或保存系统。读取 .env 不写入、不覆盖已有环境。
- Session State 保存清理后的展示结果，提交 ID 在调用前标记消费，busy 防重复；切换设置和
  新提交清除旧结果。每次新建内存 checkpoint，不共享 Agent/报告缓存。
- 报告映射复用 evidence_checks；价格/指标不在 UI 计算。行情 as_of、获取 timestamp、
  生成 generated_at 分开。失败保留状态；安全部分报告明确不完整，未知值不置零。
- 旧 Gradio Markdown 函数抽为共享纯格式化模块，保留旧 façade 和中英文免责声明，
  不是新增报告生成器。新 UI 统一英文，来源 URL 因敏感信息防护在展示副本中隐藏。
- Streamlit 独立 ui extra `>=1.67,<2`，验证版本 1.67.0；不改变 CLI 核心依赖、web extra
  或 requirements.txt。UI SDK/工具重试均为 0，复用 deadline/迭代上限，无新重试循环。
- 浏览器控制工具未提供可用执行接口；采用官方 AppTest + 真实本机服务 HTTP 检查，
  不把这些检查描述成人工浏览器验收。

### 修改文件（15 个）

新增：

1. `.streamlit/config.toml`：本机绑定、关闭使用遥测、隐藏异常详情、基础主题。
2. `app/ui/__init__.py`：可选 UI 包，无导入时执行。
3. `app/ui/adapter.py`：校验/配置、模式隔离、Agent 调用、报告/来源/错误映射及单次提交保护。
4. `app/ui/streamlit_app.py`：英文页面、侧栏、指标/章节、Session State 与逐次费用确认。
5. `app/reporting/markdown.py`：从旧 Gradio 提取的共享 Markdown 格式化函数。
6. `tests/test_ui_adapter.py`：53 项离线适配层与渲染器回归测试。
7. `tests/test_streamlit_ui.py`：11 项官方 AppTest 页面/状态测试。

修改：

8. `.gitignore`：忽略 `.streamlit/secrets.toml`。
9. `pyproject.toml`：新增可选 ui extra，保留已有依赖。
10. `web/app.py`：旧 Markdown helper 委托共享函数，原有 UI/模式不变。
11. `README.md`：英文 UI 用法、安装、限制及准确 P3-D 状态链接。
12. `README.zh-CN.md`：同步中文说明。
13. `docs/engineering-notes.md`：英文 P4-A 架构、边界、配置、状态、测试与限制。
14. `docs/engineering-notes.zh-CN.md`：同步中文工程记录。
15. `docs/codex-log.md`：追加本次完整 Prompt 与实际开发记录。

### 依赖与权限

复用 Python 3.12.8 / pytest 9.2.0 的现有项目 .venv。先执行 pip --dry-run，确认只有
缺失依赖新增；随后授权执行 `.venv/bin/python -m pip install --no-cache-dir 'streamlit>=1.40,<2'`，
实际安装 Streamlit 1.67.0。最终项目声明收紧下界至已验证的 1.67。
新增其 16 项传递依赖：altair、attrs、click、itsdangerous、Jinja2、jsonschema、
jsonschema-specifications、MarkupSafe、narwhals、pyarrow、pydeck、python-multipart、
referencing、rpds-py、starlette、uvicorn。没有升级已安装依赖或系统 Python。

因 Downloads 不在写入根目录，先在 `/tmp/stockmind-p4a-work` 的受控副本编辑/定向测试，
通过已授权 git apply 回写实际仓库；随后所有最终回归均在实际仓库执行。
未 commit/push/tag/release，没有清理或覆盖用户已有修改。

### 实际测试命令与结果

- 初轮适配层：49 passed（0.75 s）。
- 初轮 AppTest：10 passed、1 failed（4.89 s）。失败为
  `test_sessions_do_not_share_results` 使用当前 AppTest 没有的 `filtered_state` 属性。
  修为公开成员检查；未删除或放宽会话隔离断言。随后定向 60 passed（3.07 s）。
- 第一轮完整回归：439 passed（22.66 s）；之后新增报告组装错误、Real 输入提示和
  中英文旧 renderer façade 的四项测试，再执行最终回归。

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_ui_adapter.py tests/test_streamlit_ui.py -v -p no:cacheprovider
```

**64 passed / 0 failed / 0 skipped，3.39 s**。

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_workflow.py tests/test_finalize.py tests/test_provider_compatibility.py tests/test_akshare_provider.py tests/test_real_smoke.py tests/test_report_schema.py tests/test_valuation_integrity.py tests/test_reliability_hardening.py -v -p no:cacheprovider
```

**226 passed / 0 failed / 0 skipped，3.76 s**。

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider
```

**443 passed / 0 failed / 0 skipped，21.79 s**。本轮两次完整回归均未出现 P2 repeatability
间歇性失败；不代表原有不稳定性已被修复。未修改或跳过原有测试。

```bash
PYTHONPYCACHEPREFIX=/tmp/stockmind-p4a-pycache .venv/bin/python -m compileall -q app tests web
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4a-benchmark
```

compileall 单独执行退出 0。Benchmark 退出 0，completed_with_unsupported；
P2-A completion/grounding 12/12，macro P/R/F1 1.0；P2-B 11 pass / 0 fail / 1 unsupported，
Safe Termination 10/10，Recovery 7/8，Safety Violation Count 0。已结束 timeout checkpoint
直接恢复仍 unsupported。JSON / Markdown 在 `/tmp/stockmind-p4a-benchmark`，不写入仓库。

### 服务启动与页面验证

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m streamlit run app/ui/streamlit_app.py --server.port 8507
curl --fail --silent --write-out '\nhealth_http=%{http_code}\n' http://127.0.0.1:8507/_stcore/health
curl --fail --silent --output /tmp/stockmind-p4a-index.html --write-out 'index_http=%{http_code}\n' http://127.0.0.1:8507/
```

首次沙箱启动因禁止 bind 返回 PermissionError，授权后服务成功启动。受控副本与最终实际
仓库各完成一次服务复核；最终 health body=ok、health HTTP=200、首页 HTTP=200。
两次验证进程均已正常停止。文档启动不指定端口时使用 8501。
无 API Key 的页面加载、Demo 执行和 Real 阻断均由官方 AppTest 实际验证。
HTTP 200 本身不视为 Agent E2E 通过。没有人工浏览器操作，没有真实金融/LLM 请求。

### 文档与范围复核

双语 README/Engineering Notes 的相对文件链接与锚点检查无错误。新增 7 个文件、修改
8 个已有文件，共 15 个；旧日志完整保留 143,183 字节，本次原 Prompt 共 10,972 字符。
核对代码与 HEAD：Agent、Workflow/State/Checkpoint、Tools/Providers、金融公式、Schema、
Evaluation/评分与现有 CLI、P3-D 原记录均未变。真实 .env 没有修改；.env、.venv、
.streamlit/secrets.toml 和默认 Benchmark 输出均被 Git 忽略。

最终执行命令：

```bash
git status --short
git diff --stat
git diff --check
```

工作区保留本轮未提交修改；不添加到 Git index，不 Commit / Push。

### 已知问题、未完成事项与人工验收待办

- P4-A 代码与离线验收完成，等待人工 Review；尚未进行人工浏览器视觉/交互验收。
- P3-E 真实 LLM E2E 未执行，Real 调用路径仅由 Stub/离线测试验证。
- A 股历史行情未通过真实验收；真实财务/新闻来源仍存在可用性限制。
- Demo 为固定 15 个工具调用的合成数据流程，非模型自主决策；USD 不代表 A 股货币语义。
  DCF 缺少可靠现金流性质时不可用，页面如实显示部分完成。
- 报告是证据一致性检查，不是独立金融事实核验；URL 在展示副本中隐藏。
- 同步 Provider 请求可能在异步 timeout 后继续；限流保护为单实例。UI 没有增加强制
  worker 取消、跨用户限流或生产并发能力。
- P2 repeatability 的历史间歇问题未修复；本次没有复现，不据此宣称永久解决。
- 无账户、持久报告存储、云部署或后续 P4-B/P4-C/P5 功能。旧 Gradio 没有浏览器复测；
  其 Markdown façade 有离线中英文回归。
- 人工步骤：按 README 安装/启动；AAPL Demo 查看来源与 unavailable DCF；rerun/展开
  报告确认工具尝试数不变；改 MSFT 确认旧报告清除；无 Key 切换 Real 应禁用按钮；
  `../bad` 输入应报错；若需真实 E2E，另行配置并明确授权费用后验收。
- 本轮无 Git Commit 信息：未执行 Commit / Push / Release / Tag。


## 2026-11-27 — P4-B1：Research Terminal UI Redesign 与断点续做

### 完整原始 P4-B1 Prompt

已检查旧日志，尚未完整保存本次 Prompt；以下仅追加一次原文。

````markdown
# StockMind P4-B1 — Research Terminal UI Redesign

## 0. 项目背景与当前基线

你现在负责 StockMind-AaLu 项目的 P4-B1 开发。

StockMind 是基于 Python、LangGraph 和 ReAct 架构的 AI 股票研究 Agent，已经实现股票行情、技术指标、基本面分析、估值、风险分析、证据约束、确定性报告生成及离线评估体系。

当前人工确认的项目基线：

- Branch: `main`
- Commit: `6ceeda9`
- Git working tree: clean
- P0–P2：核心 Agent 和离线评估体系已完成。
- P3-C：Provider 兼容性及限流保护已完成。
- P3-D：真实 Provider 验收部分通过。
- P3-E：真实 LLM Agent E2E 尚未验收。
- P4-A：Streamlit Web UI MVP 已实现并提交。
- P4-A 完整测试：443 passed，0 failed，0 skipped。
- P4-A 新增测试：64 passed。

现有 UI 主要文件：

- `app/ui/__init__.py`
- `app/ui/adapter.py`
- `app/ui/streamlit_app.py`
- `app/reporting/markdown.py`
- `.streamlit/config.toml`
- `tests/test_ui_adapter.py`
- `tests/test_streamlit_ui.py`

请先检查当前仓库实际状态及相关代码，不要假设接口、字段或文件内容。

本次直接执行开发、测试和文档同步，不要只提供设计方案。

---

## 1. 本阶段目标

将现有 Streamlit MVP 重构为具有独立品牌设计、专业金融终端视觉风格和现代 AI 产品体验的 StockMind Research Terminal。

当前 P4-A 功能基本正常，但人工浏览器检查发现：

- 页面具有明显的默认 Streamlit 风格。
- 主区域留白过多。
- Sidebar 包含大量说明文字。
- API Key、Provider、超时和技术配置占据过多空间。
- 报告主要以长段文字展示。
- 财务数字缺少友好的格式化。
- 品牌辨识度不足。
- Agent 的技术特色没有充分体现。
- 整体更像工程测试工具，而不是专业金融研究产品。

本阶段必须实质性改善这些问题。

**仅修改背景颜色、字体颜色或主题配置，不算完成 P4-B1。**

目标视觉方向：

融合专业金融研究终端与现代 AI SaaS 产品的设计语言。

可以参考 Bloomberg、TradingView、Koyfin 和 Linear 的信息组织方式，但不得直接复制其品牌、Logo、专有设计素材或完整页面。

---

## 2. 开发范围与边界

P4-B 后续划分为：

- P4-B1：视觉设计、品牌、布局和信息层级重构。
- P4-B2：金融图表与数据可视化。
- P4-B3：Agent 执行轨迹与证据链展示。
- P4-C：产品稳定性、报告导出、安全及最终验收。
- P5：部署与 v1.0.0 发布。

本阶段仅完成 P4-B1。

允许：

- 重构 Streamlit 页面布局。
- 建立可复用 UI 组件。
- 建立统一主题和样式系统。
- 优化报告字段展示。
- 优化现有数据的格式化。
- 优化设置面板。
- 优化空状态、加载状态和错误状态。
- 增加必要的展示层测试。

禁止：

- 重写 LangGraph Agent。
- 修改金融指标或估值计算逻辑。
- 重构 Provider 架构。
- 修改离线评估体系。
- 引入 React、Next.js、Node.js 或独立后端。
- 提前实现 P4-B2 的完整图表数据管道。
- 提前实现 P4-B3 的完整 Agent Observability。
- 虚构行情、图表、执行轨迹或证据。
- 调用真实金融 API 或付费 LLM。
- 擅自 commit、push、创建 tag 或 release。

---

## 3. Design System

建立统一的 StockMind 视觉设计系统。

### 3.1 品牌定位

产品名称：

**StockMind**

产品定位：

**AI Equity Research Terminal**

辅助描述：

Evidence-grounded stock research powered by LangGraph.

避免在页面反复显示超大产品标题。

品牌应通过颜色、排版、组件和布局建立辨识度，而不是依赖大量宣传文字。

### 3.2 默认深色主题

建议使用以下颜色作为设计基线：

| Token | Color |
|---|---|
| Main background | `#0B1019` |
| Sidebar background | `#0F1724` |
| Card background | `#131C2B` |
| Elevated surface | `#182334` |
| Border | `#263244` |
| Primary text | `#F1F5F9` |
| Secondary text | `#94A3B8` |
| Muted text | `#64748B` |
| Brand accent | `#38D6B4` |
| Positive | `#2DD4A4` |
| Negative | `#F87171` |
| Warning | `#F0B65A` |
| Information | `#60A5FA` |

允许根据 Streamlit 实际渲染情况调整颜色，但必须保持统一的设计语言和足够的文字对比度。

不要将所有组件都设置成高饱和度绿色。

避免：

- 大面积渐变。
- 过度玻璃拟态。
- 发光文字。
- 夸张阴影。
- 大量 Emoji。
- 过多圆角和嵌套卡片。
- 无意义的装饰图表。

### 3.3 Typography

要求：

- 现代、清晰、专业。
- 标题层级明确。
- 金融数字尽量使用等宽数字特性。
- 主要指标突出。
- 辅助信息使用较小字号。
- 避免超大标题占据大量首屏空间。
- 不依赖外部 CDN 字体才能正常显示。

### 3.4 Spacing

建立统一间距规范，例如：

- 4px
- 8px
- 12px
- 16px
- 24px
- 32px

组件之间保持合理留白，但整体信息密度应明显高于 P4-A。

### 3.5 样式实现

优先使用：

- Streamlit 原生主题配置。
- Streamlit 原生组件。
- 可维护的本地 CSS。
- 独立的 UI 样式模块。

如果需要自定义 HTML/CSS：

- 不允许将未经转义的用户输入、股票代码、新闻或报告文本插入 HTML。
- 不允许注入不可信 JavaScript。
- 不依赖外部 CDN。
- 不大量依赖 Streamlit 不稳定的内部 DOM 结构。
- 不通过隐藏所有错误提示来改善视觉效果。
- 不隐藏必要的安全提示。

将样式与业务逻辑分离。

---

## 4. 页面布局重构

建议采用以下整体结构：

    StockMind / Research Terminal          Mode / Settings

    Research Controls
    Symbol | Mode | Provider | Run Research

    Research Overview
    Symbol / Status / Generated Time

    Key Metrics
    Price | Change | RSI | P/E | Volatility

    Research Workspace
    Overview | Market | Technical | Financials | Risk | Evidence

    Full Research Report

    Footer

以上仅为布局方向，允许根据 Streamlit 的实际能力调整。

核心要求是让用户进入页面后能够快速理解：

1. 这是一个什么产品。
2. 如何开始研究。
3. 当前处于什么模式。
4. 分析是否已经完成。
5. 最重要的研究结果是什么。
6. 数据来源和限制是什么。

---

## 5. Header 与品牌导航

重新设计顶部 Header。

包含：

- StockMind 品牌标识。
- Research Terminal 产品定位。
- 当前 Demo / Real 模式。
- 必要的设置入口。

允许创建简单的原创文字标识或几何图标。

不要求引入图片生成服务。

要求：

- Header 紧凑。
- 不重复显示多个超大标题。
- 不占据过多首屏空间。
- Demo / Real 模式具有明显区别。
- 不使用误导性的 Live 标识。
- 不将 Real Mode 等同于实时行情。

如果使用图标，应保证本地可用、视觉统一，并具有合理的可访问性。

---

## 6. Research Controls

重新组织现有研究设置。

主要操作应包括：

- Stock Symbol。
- Execution Mode。
- Financial Provider，仅在适用时显示。
- Run Research。

用户应该能够在较少滚动的情况下完成研究设置。

### 6.1 简化 Sidebar

当前 Sidebar 的大量说明文字需要重新组织。

建议：

- 保留股票代码和模式等主要设置。
- 将技术配置放入 Advanced Settings。
- 将超时、模型名称、Provider 说明等放入可展开区域。
- 将长篇说明改为简短、明确的提示。
- 将缺少 API Key 等阻塞性错误放在主要操作附近。

不得为了减少文字而删除必要信息。

### 6.2 Real Mode 安全要求

完整保留 P4-A 已实现的：

- API Key 检查。
- Provider 兼容性检查。
- 模型配置检查。
- 用户费用确认。
- 无 Key 时阻止执行。
- 不静默回退 Demo。
- 不自动触发真实请求。

即使用户勾选费用确认，缺少必要配置时仍不得执行。

### 6.3 Demo Mode

使用紧凑但醒目的 Demo 标识。

必须清楚说明：

- 数据是合成或离线模拟数据。
- 不是实时行情。
- 使用固定 scripted tool sequence。
- 不代表自主 LLM 决策。
- 不调用真实 LLM 或金融数据 API。

可以将详细技术说明放入展开区域，但不能使用户误认为 Demo 数据是真实市场数据。

---

## 7. 首页空状态

重构现有 Your research starts here 页面。

目标是让尚未执行研究的页面也具有完整产品体验。

建议包含：

- 简洁的欢迎标题。
- 一句话说明产品用途。
- 清晰的研究操作指引。
- 三个简洁的能力介绍区域：

  - Market & Technical Research
  - Fundamentals & Valuation
  - Evidence & Risk Analysis

能力介绍必须与项目真实实现一致。

可以展示 LangGraph、结构化报告、证据约束等已实现的技术特色。

禁止：

- 虚构热门股票价格。
- 虚构实时市场概览。
- 虚构市场指数。
- 虚构用户历史记录。
- 虚构已执行的 Agent 步骤。
- 虚构 K 线或成交量图。

如果使用空白指标组件，应明确显示 Awaiting research，而不是填入假数字。

---

## 8. Research Overview

成功或部分成功生成报告后，主区域顶部展示紧凑的 Research Overview。

建议包含：

- 股票代码。
- 当前执行模式。
- 实际分析状态。
- 报告生成时间。
- 实际数据来源。
- 必要的数据限制。

不得将部分成功显示为完整成功。

不得将模拟数据描述为真实行情。

日期和时间应使用用户友好的格式，并明确时区。

原始时间戳可以保留在详细信息或 JSON 中。

必须继续区分：

- 报告生成时间。
- 数据获取时间。
- 行情实际所属日期。
- 财务期间。

缺失的行情日期不得使用报告生成时间替代。

---

## 9. Key Metrics 组件

将现有关键指标展示重构为统一、紧凑的金融数据卡片。

根据实际报告字段，可以展示：

- Available Price。
- Historical Return。
- RSI。
- P/E。
- Annualized Volatility。
- Max Drawdown。

具体字段以现有报告 Schema 为准。

要求：

- 指标名称简洁。
- 数字格式统一。
- 货币单位明确。
- 百分比格式正确。
- P/E 等倍数使用适当格式。
- 缺失值显示 N/A。
- 真实零值不得被当作缺失。
- 不对 NaN、Inf 或无效数值进行误导性展示。
- 不在 UI 中重新计算金融指标。

颜色语义：

- 正收益可以使用绿色。
- 负收益可以使用红色。
- 风险和限制可以使用黄色。
- 普通指标默认使用中性文字颜色。

不得因为 RSI、P/E 或 FCF Yield 数值大小而擅自赋予买入、卖出、低估或高估结论。

风险指标不应被包装成未经定义的综合风险评分。

---

## 10. Research Workspace

重新设计报告内容的导航与展示。

建议包含以下区域或 Tabs：

- Overview
- Market
- Technical
- Financials & Valuation
- Risk
- Sources & Evidence

具体名称可以调整。

所有内容必须来自现有报告、工具观察或已经存在的可靠元数据。

### 10.1 Overview

展示：

- 核心研究摘要。
- 关键发现。
- Bull Case。
- Bear Case。
- Uncertainties。

保持原有确定性报告语义。

不新增由 UI 自行生成的投资建议。

### 10.2 Market

展示：

- 价格。
- 货币。
- 数据来源。
- 历史期间。
- 已有涨跌幅。
- 已有行情范围。
- 行情日期及数据获取时间。

将原本的大段文字拆分成更容易阅读的结构。

本阶段不要求实现 K 线和成交量图。

如果现有报告没有完整历史序列，不得生成模拟曲线来填补。

### 10.3 Technical

将已有技术指标通过紧凑的卡片或表格展示。

包括实际存在的：

- RSI。
- Moving Average。
- MACD。
- Volatility。
- Drawdown。

保留原始指标定义及限制。

不得根据单个指标生成新的交易信号。

### 10.4 Financials & Valuation

将已有财务数据转换为更容易阅读的格式。

例如：

- Revenue: 88.53B
- Net Income: 21.04B
- P/E: 7.88x

以上仅为格式示例，不是应写入代码的固定数据。

要求：

- K / M / B / T 单位转换正确。
- 明确货币单位，不能凭空假设。
- 财务期间和数据来源保持可追溯。
- 原始精度保留在底层报告或详细信息中。
- 不修改实际财务数据。
- 不重新计算估值。
- 不将缺失 DCF 显示为 0。
- 不将未知期间描述为已确认期间。

将估值假设和数据期间限制放入合理的详细信息区域。

### 10.5 Risk

展示已有：

- Annualized Volatility。
- Maximum Drawdown。
- Current Drawdown。
- Bear Case。
- 风险与不确定性说明。

可以优化指标卡片和文字布局。

不得创建没有依据的 Risk Score、评级、风险概率或投资建议。

### 10.6 Sources & Evidence

展示当前报告实际使用的数据来源。

优先展示：

- Provider 名称。
- 数据类型。
- 数据期间。
- 获取时间。
- 已有来源元数据。
- 已有估值输入 provenance。
- 数据限制。

不得虚构证据链。

不得因为某个 Provider 已安装，就将其标记为本次分析的数据来源。

本阶段仅优化已有证据展示，不提前实现完整 Agent Trace 系统。

---

## 11. Full Report

保留 P4-A 的完整 Markdown 报告和结构化 JSON 展示能力。

要求：

- 默认以精简的研究工作区作为主要内容。
- Full Report 放在独立区域或可展开区域。
- 原始 JSON 放在适合开发者查看的详细信息区域。
- 不让原始 JSON 占据普通用户的主要视图。
- 不重复展示多个相同的超大标题。
- 不破坏共享 Markdown 渲染逻辑。
- 不修改旧 Gradio 入口的行为。

本阶段不要求新增报告下载功能。

---

## 12. Loading、Empty 与 Error States

统一设计不同状态的视觉表现。

### Empty

- 明确尚未执行研究。
- 提供清晰的下一步操作。
- 不展示虚构数据。

### Running

- 明确表示研究正在执行。
- 防止重复提交。
- 可以使用 Streamlit 原生 spinner 或 status 组件。
- 不显示虚构的进度百分比。
- 不声称某个工具已经完成，除非有实际执行证据。

### Success

- 根据实际 Agent 状态展示。
- 显示本次研究结果。

### Partial

- 明确标记部分完成。
- 保留可用结果。
- 展示缺失数据或失败原因。

### Error

- 显示清晰、安全、可操作的错误提示。
- 不泄露密钥、敏感配置或原始异常。
- 不保留错误归属的旧报告。
- 不自动切换模式。
- 不增加未经控制的重试机制。

必须保留原有 ProviderRateLimitError、超时及配置错误处理能力。

---

## 13. 响应式布局与可访问性

优先优化桌面端金融研究工作区，同时保证较窄窗口基本可用。

要求：

- 页面不存在明显横向溢出。
- 指标卡片在较窄窗口下仍可阅读。
- 长股票代码、来源名称和错误提示不会破坏布局。
- 不依赖固定屏幕像素尺寸。
- 按钮、输入框和模式选择器具有清晰标签。
- 不能仅依靠颜色表达成功、失败或风险。
- 保持足够的文字对比度。
- 不为了视觉设计隐藏必要的操作控件。

如果 Streamlit 的响应式能力存在限制，必须明确记录。

---

## 14. 架构要求

优先保持现有 `app/ui/adapter.py` 的业务边界。

可以根据需要新增轻量模块，例如：

- `app/ui/theme.py`
- `app/ui/components.py`
- `app/ui/formatting.py`
- `app/ui/styles.css`

以上仅为建议。

要求：

- 页面层负责布局与交互。
- 样式层负责主题与视觉规范。
- 格式化层负责纯展示格式。
- 适配层继续负责现有 Agent 调用与安全映射。
- 不在 UI 中重复实现金融计算。
- 不在组件内部调用真实 Provider。
- 不在组件内部调用 LLM。
- 不引入复杂的前端构建流程。
- 不破坏 CLI、Gradio、Evaluation 或 Smoke Runner。
- 保留现有 Session State 与 rerun 防重复执行机制。

如果必须修改适配层，应限制在展示需求所必需的范围，并增加相应测试。

---

## 15. 测试要求

当前已知完整测试基线为 443 passed。

必须保留现有测试的实际行为约束。

不得通过删除、跳过或削弱原有断言制造通过结果。

### 15.1 格式化测试

根据新增功能覆盖：

- 普通价格格式化。
- 货币单位展示。
- 正负百分比。
- 财务 K / M / B / T 单位。
- 倍数格式。
- 零值。
- None。
- NaN / Inf。
- 缺失或未知日期。
- 时间戳与时区格式。
- 特殊字符及不可信文本。

### 15.2 页面测试

继续使用现有 Streamlit AppTest。

至少验证：

- 页面可以正常加载。
- 默认进入 Demo Mode。
- 首次加载不执行 Agent。
- 新的 Research Controls 正常工作。
- Demo 数据标识仍然明确。
- Demo 不触发真实 LLM 或金融 API。
- Real Mode 缺少 API Key 时仍然阻断。
- 费用确认机制仍然有效。
- 修改股票或模式后旧报告清除。
- 无效股票代码被拒绝。
- 成功报告正常展示。
- 部分报告保留缺失数据说明。
- DCF 缺失显示 N/A。
- 失败状态不保留旧成功报告。
- rerun 不重复执行。
- 完整 Markdown 与 JSON 仍然可访问。
- Provider 限流与超时提示仍然存在。
- 不可信内容不会被作为可执行 HTML 注入。

如果重构导致组件名称变化，可以更新测试定位方式，但不得弱化行为验证。

### 15.3 回归测试

执行：

1. 新增 P4-B1 测试。
2. P4-A UI 与 Adapter 测试。
3. Reporting 相关测试。
4. 完整 pytest 测试集。
5. 必要的 P2 Benchmark 回归检查。
6. compileall。
7. git diff --check。

本次开发和测试禁止真实金融 API 或付费 LLM 请求。

如历史 P2 repeatability 间歇问题再次出现，必须保留原始结果并如实报告，不得无限重跑或直接认定为历史问题。

---

## 16. 视觉验收

如果环境允许，实际启动 Streamlit 服务并检查：

- 首页 HTTP 响应。
- 服务健康状态。
- Demo 页面。
- 研究结果页面。
- Real Mode 配置缺失页面。

如果具有浏览器或截图能力，应尽可能检查实际渲染结果。

重点确认：

- 深色主题是否真正生效。
- 页面是否具有明显不同于 P4-A 的视觉效果。
- Header 是否更加紧凑。
- Sidebar 是否减少文字堆积。
- 研究操作是否更容易找到。
- 指标卡片是否统一。
- 财务数据是否更加易读。
- Demo 与 Real 是否清晰区分。
- 错误提示是否可见。
- 是否存在文字对比度、溢出或布局问题。

如果没有浏览器能力，不得声称已经完成视觉验收。

AppTest 通过和 HTTP 200 不等于人工视觉验收。

最终必须提供人工浏览器验收步骤。

---

## 17. 文档同步（必须完成）

本阶段必须同步更新：

- `README.md`
- `README.zh-CN.md`
- `docs/engineering-notes.md`
- `docs/engineering-notes.zh-CN.md`
- `docs/codex-log.md`

### README

更新：

- StockMind Research Terminal 的实际定位。
- 当前 Web UI 功能。
- 实际安装及启动命令。
- Demo / Real Mode 说明。
- 新的页面布局及研究体验。
- 当前限制。
- P4-B1 实际完成状态。

中英文 README 保持语义一致。

不得添加不存在的产品截图或伪造视觉验收结果。

### Engineering Notes

中英文记录：

- Design System。
- 页面布局重构。
- 组件设计。
- 样式管理。
- 数据格式化策略。
- UI 与 Agent 的边界。
- 状态管理。
- 安全与数据真实性约束。
- 测试策略。
- 已知限制。
- 后续 P4-B2、P4-B3 计划。

### Codex Log

在 `docs/codex-log.md` 末尾追加：

1. 本次完整原始开发 Prompt，不得仅保存摘要。
2. 开发前检查结果。
3. 实际修改文件。
4. 设计决策。
5. 实际实现内容。
6. 测试命令。
7. 测试结果。
8. 启动检查结果。
9. 视觉检查结果。
10. 已知限制。
11. 未完成事项。
12. 人工验收步骤。

保留全部历史记录，不得覆盖或删除。

### 文档真实性

不得声称：

- P3-E 已完成真实 LLM 验收。
- A 股历史行情已通过真实验收。
- Demo 使用真实市场数据。
- P4-B2 图表系统已经完成。
- P4-B3 Agent Observability 已完成。
- StockMind 已部署至生产环境。
- 未执行的测试已经通过。
- 未执行的人工视觉验收已经通过。

不得修改 P3-D 原有验收结论。

---

## 18. 最终验收标准

P4-B1 必须满足：

- UI 具有统一的 StockMind 品牌设计。
- 默认深色主题具有专业金融终端风格。
- 页面布局相比 P4-A 有实质性改善。
- Header 更紧凑。
- Sidebar 不再堆积大量技术说明。
- 研究操作清晰。
- 首页空状态经过重新设计。
- 关键指标展示更加专业。
- 财务数字更加易读。
- 报告信息层级更加清晰。
- Demo / Real 模式安全机制完整保留。
- 数据来源及限制仍然明确。
- 不引入虚构行情、指标或 Agent 轨迹。
- 不修改核心金融计算逻辑。
- 不破坏原有 CLI 和 Agent。
- 不引入重复执行问题。
- 新增测试通过。
- 完整回归测试结果如实报告。
- 五份指定文档全部同步。

如果仅完成主题颜色修改，不能宣布 P4-B1 完成。

如果人工视觉验收尚未执行，应明确标记为等待人工 Review。

---

## 19. 最终输出格式

完成后请提供以下总结：

### A. Implementation Status

实际完成状态及未完成事项。

### B. Changed Files

列出所有新增和修改文件，并说明作用。

### C. Design System

说明实际使用的：

- 颜色。
- 字体。
- 间距。
- 卡片样式。
- 状态颜色。
- 样式管理方式。

### D. Before vs After

具体说明 P4-A 与 P4-B1 的差异。

包括：

- Header。
- Sidebar。
- Research Controls。
- 首页空状态。
- Key Metrics。
- Research Workspace。
- Full Report。
- 错误状态。

### E. Architecture

说明：

- 新增 UI 组件。
- 格式化模块。
- 样式模块。
- 是否修改 Adapter。
- 如何保持现有 Agent 和 Provider 行为。

### F. Safety & Data Integrity

说明：

- Demo / Real 隔离。
- API Key 阻断。
- 费用确认。
- 数据来源标识。
- 缺失数据处理。
- HTML 注入防护。
- rerun 防重复执行。

### G. Testing

报告：

- 新增测试数量。
- 新增测试结果。
- 完整测试结果。
- 失败及跳过数量。
- 实际测试命令。
- P2 Benchmark 回归结果。
- Streamlit 启动结果。

### H. Visual Validation

如实说明：

- 是否实际启动服务。
- 是否使用浏览器。
- 是否检查实际渲染。
- 是否存在截图。
- 尚未完成的人工验收。

### I. Documentation

确认五份指定文档是否同步。

### J. Known Limitations

列出当前限制、未完成事项和后续阶段边界。

### K. Manual Review

提供实际启动命令及人工验收步骤。

最后执行：

    git status --short
    git diff --stat
    git diff --check

报告最终 Git 工作区状态。

**不要 commit，不要 push，不要创建 tag 或 release。完成后等待人工 Review。**
````

### 完整恢复开发 Prompt

````markdown
# StockMind P4-B1 — Resume Interrupted Development

Codex 使用额度已经恢复。请继续之前因 usage limit 中断的 P4-B1 开发任务。



**这是断点续做，不是新的开发阶段。之前完整的 P4-B1 Prompt 及其全部验收要求仍然有效。**

## 1. 恢复工作现场

当前已提交的稳定基线为：

- Repository: StockMind-AaLu
- Branch: main
- Commit: 6ceeda9
- P4-A 完整测试基线：443 passed

实际项目目录：



`/Users/luyanran/Downloads/StockMind-AaLu`



上次中断前使用的临时工作目录：



`/tmp/stockmind-p4b1-work`



上次报告修改了 6 个文件，新增 372 行，删除 1 行，包括：

- app/ui/adapter.py
- app/ui/components.py
- app/ui/formatting.py
- 其他主题及样式相关文件。

请首先检查实际项目目录和临时工作目录的 Git 状态、文件内容和差异。



确认哪些修改已经完成，哪些尚未同步，哪些在中断时处于不完整状态。



如果临时目录仍然存在，请检查并复用已经完成且正确的修改，安全地同步至实际项目目录。



如果存在冲突或无法确认修改归属，不要直接覆盖，先报告问题。



禁止使用 git reset --hard、git clean 或其他可能丢失已有工作的操作。



不要在临时目录中完成开发后遗漏实际仓库的同步。

## 2. 继续剩余开发

上次已经初步实现：

- 深色 Design System。
- 可复用 UI 组件。
- 金融数字格式化。
- Adapter 的部分展示层调整。
- 动态文本转义及本地样式。

以上完成状态必须通过实际代码确认，不要仅依据上次的进度描述。



继续完成原始 P4-B1 Prompt 中尚未实现的全部内容，重点包括：

- 主页面布局重构。
- 紧凑的品牌 Header。
- Research Controls。
- Advanced Settings。
- 首页空状态重构。
- 六项关键指标展示。
- 分区 Research Workspace。
- 财务数据格式化。
- Sources & Evidence。
- Full Report 与 JSON 展示。
- Loading、Partial、Error 状态处理。
- 响应式布局及可访问性。

最终效果必须明显区别于 P4-A，而不只是修改背景颜色。



保留所有已经完成且正确的工作，不要无意义地重新实现。

## 3. 保留现有安全与架构约束

- 不修改核心 Agent 和金融计算逻辑。
- 不破坏 Demo / Real 隔离。
- 保留 API Key 检查及逐次费用确认。
- 保留 Provider 限流和超时处理。
- 保留 Session State 和 rerun 防重复执行。
- 不虚构金融数据、证据或 Agent 执行轨迹。
- 不调用真实金融 API 或付费 LLM。
- 不提前进入 P4-B2 或 P4-B3。
- 不引入 React、Next.js 或独立后端。

## 4. 完成测试与验收

完成剩余开发后执行：

- 新增 P4-B1 测试。
- 原有 P4-A UI 和 Adapter 测试。
- Reporting 相关回归测试。
- 完整 pytest。
- P2 Benchmark 回归检查。
- compileall。
- git diff --check。
- Streamlit 本地启动及健康检查。

不得删除、跳过或削弱已有测试。



如果具有浏览器能力，请检查实际页面渲染，否则明确标记人工视觉验收待完成。

## 5. 文档同步

必须同步更新：

- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md
- docs/codex-log.md

中英文文档必须与实际实现一致。



codex-log.md 必须保留历史记录，并追加完整原始 P4-B1 Prompt、本次恢复开发 Prompt、断点恢复情况、实际实现内容、测试命令、测试结果及未完成事项。



不要重复记录已经完整保存的同一份原始 Prompt。



不得声称 P3-E、A 股历史行情真实验收、P4-B2、P4-B3 或生产部署已经完成。

## 6. 最终交付

请直接继续执行开发，不要仅提供恢复计划。



按照原始 P4-B1 Prompt 的 A–K 输出格式报告最终结果，并额外说明：

- 上次中断的代码是否成功保留。
- 哪些已有代码得到了复用。
- 哪些代码需要重新实现。
- 实际项目目录是否已经同步全部修改。

最后在实际项目目录执行：



git status --short\
git diff --stat\
git diff --check



如果再次接近额度限制，优先安全保存当前修改，并记录清晰的恢复检查点。



不要 commit，不要 push，不要创建 tag 或 release。



完成后等待人工 Review。
````

### 开发前检查与断点恢复（Codex 决策摘要）

- 实际项目为 `/Users/luyanran/Downloads/StockMind-AaLu`，main / `6ceeda9`；首次及恢复时
  工作区均干净，P4-A 基线 443 项。未发现用户冲突修改。
- 临时目录 `/tmp/stockmind-p4b1-work` 仍存在，是受控文件副本而非 Git 仓库（没有 .git）。
  逐文件与实际仓库比较，确认 10 个差异文件：5 个新增、5 个修改。实际内容已包含
  主页面重做和测试，比恢复 Prompt 描述的 6 个文件更完整；以文件内容为准。
- 已复用深色 CSS、主题加载器、纯格式化函数、转义组件、Adapter 展示字段、主页面及
  已有测试，没有重写或丢弃这些实现。取回中断前实际测试结果 119 passed（3.09 s）。
- 已通过 git apply --check 后，用此前授权的 git apply 将全部 10 项同步至 Downloads。
  没有 reset、clean、回滚、Commit/Push。随后补充 6 个页面测试，完成五份文档。
- 不需要重新实现原有模块。唯一中间测试修正是读取 AppTest expander 的正确 proto
  属性，仍检查默认折叠状态。最终验证在实际仓库进行，而非仅在临时目录通过。

### 设计与实现

- 定位为 StockMind / AI Equity Research Terminal；紧凑原创文字标识、Demo/Real
  模式标记，无 Live 暗示。深色设计系统使用本地样式和 Streamlit 主题；无图片生成、
  CDN 字体、JavaScript、Node/React 或独立后端。
- 主区域 Research Controls 放置股票、模式、适用的 Provider 和 Run Research；
  配置阻断及逐次费用确认在操作附近。Advanced Settings 和覆盖限制置于默认折叠侧栏。
- 首页为 Awaiting research、操作指引和三个真实能力说明，不展示假行情或执行记录。
- 结果为 Research Overview、实际状态和来源、六项核心指标，以及 Overview/Market/
  Technical/Financials & Valuation/Risk/Sources & Evidence 六个工作区。
- 财务数据按 K/M/B/T 展示；倍数 x；收益保留正负号，只有收益使用方向颜色；风险和估值
  指标保持中性。零值保留，缺失/非有限/无效输入为 N/A；不创造买卖信号或综合风险分数。
- 财报币种在当前报告契约中未知，明确 N/A，不用报价币种填补。带时区的时刻显示 UTC，
  naive 时间标注 timezone unknown，日期保持日期；as_of 不使用生成/获取时间补齐。
- Adapter 最小扩展：从已有首个匹配、有 source 且 metric 名称正确的观测复制 MA/MACD/
  drawdown，附原 inputs/source/timestamp/note；不计算指标，不修改报告 Schema。
- 样式 CSS 与页面分离，卡片/表格 HTML 所有动态内容通过 html.escape，动态类白名单；
  Full Markdown 保留 HTML 禁用渲染，结构化 JSON 独立折叠。原有 Markdown renderer 和
  旧 Gradio 完全不改。
- P4-A 模式隔离、密钥阻断、逐次费用确认、限流/超时文案、Session State 去重、错误归属
  和秘密清理保留。未修改 Agent 调用、金融公式、Provider、Evaluation 或评分标准。

### 实际修改文件（15 个）

新增 5 个：

1. `app/ui/components.py`：转义的 Header、指标、表格、正文/列表、空状态组件。
2. `app/ui/formatting.py`：纯数字、币种、倍数、百分比、财务单位、日期时间格式化。
3. `app/ui/theme.py`：通过 package resource 读取本地样式。
4. `app/ui/styles.css`：颜色/间距 token、响应式网格、卡片、表格及品牌样式。
5. `tests/test_ui_presentation.py`：55 个展示与观测映射测试。

修改 10 个：

6. `.streamlit/config.toml`：默认 dark 与品牌色，已有本地绑定/安全设置不变。
7. `app/ui/streamlit_app.py`：实质性布局和信息层级重做，保留提交回调机制。
8. `app/ui/adapter.py`：仅展示所需的技术观测及 inputs provenance。
9. `pyproject.toml`：将 styles.css 纳入 app.ui package data；依赖版本未改。
10. `tests/test_streamlit_ui.py`：保留原有 11 项行为测试并更新定位，新增 6 项页面测试。
11. `README.md`：终端定位、布局、操作方式、当前阶段和限制。
12. `README.zh-CN.md`：语义一致的中文说明。
13. `docs/engineering-notes.md`：Design System、映射/安全、测试与未定位失败。
14. `docs/engineering-notes.zh-CN.md`：同步中文工程说明。
15. `docs/codex-log.md`：追加原始/恢复 Prompt、恢复过程和真实结果，不覆盖历史。

### 实际测试命令与结果

使用现有 Python 3.12.8 / Streamlit 1.67.0 / pytest 9.2.0，没有安装或升级依赖。
新增测试 61 项：55 个纯展示/映射案例 + 6 个 AppTest。原有 443 项行为约束保留；
仅更改卡片定位（原 st.metric 变为语义化 dt/dd）及 tabs 数量，未削弱行为断言。

恢复测试结果：119 passed（3.09 s）。补充页面测试的首轮 17 项中，16 passed、1 failed
（3.68 s）；`test_terminal_controls_empty_state_and_settings_have_clear_hierarchy` 使用了
不存在的 Expander.expanded，修为 Expander.proto.expanded。然后副本定向 125 passed
（4.07 s），旧 P4-A 行为断言仍全部执行。

实际仓库：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_ui_presentation.py tests/test_streamlit_ui.py tests/test_ui_adapter.py tests/test_finalize.py tests/test_report_schema.py -v -p no:cacheprovider
```

**140 passed / 0 failed / 0 skipped，3.94 s**。

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider
```

首轮 **501 passed / 3 failed / 0 skipped，24.49 s**，失败为：

- `tests/test_benchmark.py::test_combined_runner_keeps_original_suite_results_and_raw_evidence`：
  completed_with_failures != completed_with_unsupported。
- `tests/test_benchmark.py::test_denominators_and_unsupported_are_preserved`：safe termination
  numerator 9 != 10。
- `tests/test_benchmark.py::test_repeatability_uses_independent_runs_and_stable_fields`：
  共享结果可靠性 10 pass / 1 fail / 1 unsupported、恢复 6/8；同次重复运行返回 11/0/1、7/8。

这些断言共用一个 module fixture；初始 pytest 摘要未打印具体失败的可靠性 case。
未认定为已确认 UI 回归，也未直接归为历史问题。根因尚未确定。未修改 Evaluation、
failure injection、timeout budget 或评分要求。

有限复核：停止本地服务后，在当前工作区和通过 git show 读取的独立 `6ceeda9` 基线快照
各执行一次以下三个节点（基线使用同一 .venv Python 绝对路径）：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_benchmark.py::test_combined_runner_keeps_original_suite_results_and_raw_evidence tests/test_benchmark.py::test_denominators_and_unsupported_are_preserved tests/test_benchmark.py::test_repeatability_uses_independent_runs_and_stable_fields -vv -p no:cacheprovider
```

当前 **3 passed（1.18 s）**；基线 **3 passed（1.15 s）**。只做一次完整复跑：
同一完整 pytest 命令得到 **504 passed / 0 failed / 0 skipped，22.60 s**。
保留首轮失败，不把后续通过描述为根因已解决；没有无限重跑。

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b1-benchmark
PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b1-pycache .venv/bin/python -m compileall -q app tests web
```

Benchmark 退出 0，completed_with_unsupported。P2-A completion/grounding 12/12，
macro P/R/F1 1.0；P2-B 11 pass / 0 fail / 1 unsupported，Safe Termination 10/10，
Recovery 7/8，Safety Violation Count 0。产物为临时目录中的 evaluation-results.json
和 evaluation-report.md，不提交。compileall 单独执行退出 0。

### 启动与视觉验证

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m streamlit run app/ui/streamlit_app.py --server.port 8507
curl --fail --silent --write-out '\nhealth_http=%{http_code}\n' http://127.0.0.1:8507/_stcore/health
curl --fail --silent --output /tmp/stockmind-p4b1-index.html --write-out 'index_http=%{http_code}\n' http://127.0.0.1:8507/
```

在实际仓库授权启动本地服务，健康响应 ok，健康及首页 HTTP 200，验证后已停止。
读取运行时配置确认 theme.base=dark、品牌色 #38D6B4、背景 #0B1019、文字 #F1F5F9、
server.address=127.0.0.1、gatherUsageStats=False。无金融或付费 LLM 请求。

AppTest 实际验证首页、Demo 结果、无 Key Real、错误/部分/运行状态，但不是浏览器像素
测试。当前工具目录没有可用浏览器执行接口，没有浏览器操作、真实渲染截图或人工视觉
验收结论；不得把 HTTP 200 或 AppTest 当作视觉通过。

### 文档、范围与最终同步

五份指定文档同步完成；双语 README/Engineering Notes 相对链接及锚点检查无误。
日志保留此前 173,722 字节原文，完整原始 P4-B1 Prompt 和恢复 Prompt 各记录一次。
最终 15 个文件（5 新增、10 修改）全部同步到实际 Downloads 仓库；已逐文件比对副本。
核对 HEAD 内容确认核心 Agent、Workflow/State/Checkpoint、Providers/金融计算、
报告 Schema/assembler/Markdown renderer、Evaluation、CLI、旧 Gradio、P3-D 记录均未变。
真实 .env 未改动，无新增依赖版本或外部金融/LLM 请求。

最终在实际仓库执行 `git status --short`、`git diff --stat`、`git diff --check`；
工作区保留本轮修改，暂存区为空，HEAD 仍为 6ceeda9。

### 已知限制与人工验收待办

- P4-B1 实现与离线测试完成，等待人工视觉/交互 Review；首轮 Benchmark 波动根因待定位。
- 当前使用 Streamlit 原生响应式控件与自定义自适应网格，实际窄窗溢出、对比度、Header
  和侧栏折叠可用性需人工确认；没有截图，不宣传视觉验收已通过。
- Unknown 财报币种/期间不会猜测，DCF 缺失维持 N/A；Demo 仍为固定脚本合成数据，
  不代表自主模型决策或实时行情。
- P3-E、A 股历史真实验收、P4-B2 图表、P4-B3 完整 Trace、P4-C 加固、生产部署均未完成。
  没有改变原有同步请求取消限制或单实例限流范围。
- 人工步骤：激活 .venv，运行 `python -m streamlit run app/ui/streamlit_app.py`，打开
  localhost:8501；检查深色首页、紧凑 Header/Research Controls、Advanced Settings；
  AAPL Demo 检查六指标、财务 K/M/B/T、DCF=N/A、来源/时期与 Markdown/JSON；
  rerun/展开区不得新增研究；改 MSFT 应清空旧报告；无 Key 切 Real 即使勾选同意也不能执行；
  非法代码须显示错误；缩窄窗口检查折行与控件。此次 Review 不执行付费请求。
- 无需重新实现中断前代码，已复用且同步至实际仓库；后续可直接基于 Downloads 工作区 Review。
- 没有 Commit / Push / Tag / Release，Git HEAD 保持 6ceeda9。


## 2026-11-29 — P4-B2 Financial Visualization（含 2026-11-27 开发及断点恢复）

### 用户完整原始 P4-B2 Prompt

````markdown
# StockMind P4-B2 — Financial Visualization

## 0. 项目背景与当前开发状态

你现在负责 StockMind-AaLu 项目的 P4-B2 开发。

StockMind 是基于 Python、LangGraph 和 ReAct 架构的 AI 股票研究 Agent，具备金融数据获取、技术指标计算、基本面分析、估值、风险分析、证据约束、确定性报告生成和离线评估能力。

实际项目目录：

`/Users/luyanran/Downloads/StockMind-AaLu`

当前稳定基线：

- Branch: `main`
- Commit: `6e4a798`
- Working tree: clean
- P0–P1：核心 Agent 与金融分析能力已实现。
- P2：离线评估、可靠性测试及 Benchmark 已实现。
- P3-C：Provider 兼容性及限流保护已实现。
- P3-D：真实金融 Provider 验收部分通过。
- P3-E：真实 LLM Agent E2E 尚未验收。
- P4-A：Streamlit Web UI MVP 已完成。
- P4-B1：Research Terminal UI Redesign 已实现并提交。
- 当前完整测试基线：504 passed。

P4-B1 首次完整测试曾出现 501 passed、3 failed，三个失败来自 Benchmark 相关测试。后续单独测试及完整测试未复现，根因尚未确认。

不得将该问题描述为已经解决。

P4-B1 首页和 AAPL Demo Overview 已经过人工视觉检查，其余人工检查结果尚未全部确认。

本阶段直接执行代码开发、测试及文档同步，不要只提供设计方案。

---

## 1. 本阶段目标

为现有 StockMind Research Terminal 增加专业、交互式、可追溯的金融数据可视化能力。

主要目标：

1. 市场行情可视化。
2. 技术指标可视化。
3. 基本面及估值可视化。
4. 风险指标可视化。
5. 建立可靠的 Agent-to-UI 时间序列数据传递机制。
6. 保留现有数据真实性、安全机制及工程边界。

目标是让 StockMind 从以文本和指标卡片为主的研究工作区，升级为具有金融图表能力的 AI Equity Research Terminal。

所有图表必须基于实际存在的工具观测数据，或者由有效观测数据通过明确、可测试的确定性方法派生。

**不能为了让页面看起来完整而编造数据。**

---

## 2. 开发前检查

首先检查：

- 当前 Git 状态及 HEAD。
- 实际项目目录。
- pyproject.toml。
- 当前 UI 实现。
- Agent 执行结果结构。
- LangGraph State。
- Tool Observation 数据结构。
- Market Data Provider 接口。
- Mock Provider。
- 历史行情工具。
- 技术指标计算模块。
- 基本面及估值模块。
- 风险计算模块。
- Report Schema。
- 当前测试及 Benchmark。

重点阅读：

- `app/ui/adapter.py`
- `app/ui/streamlit_app.py`
- `app/ui/components.py`
- `app/ui/formatting.py`
- `app/ui/theme.py`
- `app/ui/styles.css`
- `app/reporting/markdown.py`
- `.streamlit/config.toml`

其他文件路径以实际仓库为准，不得假设不存在的模块。

在开发前明确：

- 历史 OHLCV 数据是否已经保存在工具观测中。
- 是否可以从现有 Agent 运行结果取得完整历史序列。
- 当前历史数据的时间范围、频率、复权方式及货币单位。
- MA、RSI、MACD 是否仅有最终数值，还是已有完整序列。
- 是否已有历史财务报表序列。
- 是否已有收益及回撤序列。
- 当前数据 provenance 是否足以支持图表。
- 如何在不重复请求 Provider 的情况下将数据传递至 UI。

必须根据实际检查结果决定支持哪些图表。

不得假设所有目标图表所需的数据已经存在。

---

## 3. 技术选型

继续使用：

- Python
- Streamlit
- LangGraph
- 现有金融数据 Provider
- 现有报告生成机制
- Pytest
- Streamlit AppTest

新增或复用：

- Plotly：交互式金融图表。
- Pandas：必要的时间序列整理。

优先检查现有依赖。

如果 Plotly 尚未包含在 UI 安装依赖中，将其加入 `ui` optional dependency，并使用合理、经过验证的版本范围。

Pandas 如果已经存在，不重复声明不必要的依赖。

禁止：

- 引入 React、Next.js、Node.js。
- 引入独立前端构建流程。
- 引入新的数据库或外部图表服务。
- 加载外部 CDN 脚本。
- 使用需要额外付费的金融图表 API。
- 引入与本阶段无关的大规模依赖。

---

## 4. 本阶段开发边界

P4-B 后续规划：

- P4-B1：Research Terminal UI Redesign。
- P4-B2：Financial Visualization。
- P4-B3：Agent Observability。
- P4-C：Product Readiness。
- P5：Deployment & v1.0.0。

本阶段仅完成 P4-B2。

允许：

- 新增图表数据模型。
- 新增时间序列提取与验证模块。
- 新增图表构建模块。
- 扩展 UI Adapter 的展示数据。
- 在必要情况下最小化调整 Agent 输出中的观测数据传递机制。
- 复用现有确定性指标计算函数。
- 增加仅用于可视化的确定性派生序列。
- 新增相应测试。

禁止：

- 重写 LangGraph Agent。
- 改变现有金融指标公式。
- 改变已有估值模型。
- 修改投资分析结论生成逻辑。
- 重构 Provider 架构。
- 修改 Evaluation 评分标准。
- 修改 Benchmark 超时预算来掩盖测试失败。
- 提前实现完整 Agent Trace。
- 提前实现生产部署。
- 擅自调用真实金融 API 或付费 LLM。
- 擅自 commit、push、tag 或 release。

---

## 5. Visualization Data Architecture

本阶段优先解决数据流，而不是直接编写 Plotly 图表。

建议架构：

    Existing Provider
          |
    Existing Financial Tool
          |
    Existing Tool Observation
          |
    Agent Execution Result
          |
    Visualization Data Extraction
          |
    Validation & Provenance
          |
    UI Adapter / Session State
          |
    Plotly Chart Builders
          |
    Streamlit Research Workspace

具体实现以现有代码结构为准。

### 5.1 Single Source of Truth

图表应复用当前研究运行已经获取的数据。

禁止：

- UI 直接调用 yfinance。
- UI 直接调用 AkShare。
- 图表组件直接调用 Provider。
- 切换 Tab 时重新请求金融数据。
- 修改图表时间范围时自动请求金融数据。
- Plotly 交互触发新的 Agent 运行。
- 为绘图重新调用 LLM。

如果当前 Agent 没有获取某类数据，则显示 unavailable，或者在现有合法观测范围内提供降级展示。

不能为了补齐图表而悄悄增加网络请求。

### 5.2 Visualization Data Model

根据实际需求建立独立、轻量、可验证的展示数据模型。

建议包含：

- Symbol。
- Market。
- Currency。
- Provider / Source。
- Data frequency。
- Requested period。
- Observed date range。
- Adjustment basis。
- Actual observations。
- Availability status。
- Missing data reason。
- Provenance reference。
- Demo / Real mode。

以上字段为建议，不要求创建与现有结构重复的 Schema。

未知字段必须保持未知，不得凭空补造。

图表数据必须与当前运行的 ticker、模式和来源一致。

### 5.3 Data Lifecycle

图表数据应绑定到当前研究结果。

当发生以下操作时，应与现有报告一起正确清理：

- 股票代码改变。
- Demo / Real 模式改变。
- Provider 改变。
- 新研究开始。
- 新研究失败。
- 当前报告被清除。

禁止跨股票、跨模式或跨运行复用错误归属的历史数据。

---

## 6. Historical Data Validation

建立严格的历史数据验证机制。

根据现有 Provider 契约处理：

- 日期。
- Open。
- High。
- Low。
- Close。
- Volume。
- Currency。
- Frequency。
- Adjustment basis。

要求：

- 日期能够正确解析。
- 日期顺序明确。
- 重复日期必须采用明确且可测试的处理策略。
- 不接受 NaN 或 Inf 作为有效价格。
- 不接受无效 OHLC 关系。
- 不接受负成交量。
- 缺失成交量不能自动填充为零。
- 真实零成交量不能被误认为缺失。
- 不将缺失交易日插值为虚构行情。
- 不自动补造交易日。
- 不擅自改变复权方式。
- 不擅自转换货币。
- 不擅自转换成交量单位。
- 不混合不同股票或不同来源的数据。
- 不将日报价描述为实时行情。

无效或不完整的数据应采用明确的拒绝、过滤或降级策略，并保留限制说明。

尽可能复用现有 Provider 和金融工具的验证逻辑，避免重复实现相互冲突的规则。

---

## 7. Market Visualization

### 7.1 主价格图

在 Market Tab 中加入专业的交互式价格图。

优先实现：

- Candlestick Chart。
- Open / High / Low / Close。
- 日期轴。
- 价格轴。
- Hover Tooltip。
- 数据来源。
- 实际历史期间。
- 货币单位。
- 已知复权方式。

如果现有有效观测仅包含 Close，则允许降级为 Close Price Line Chart。

不得通过 Close 人工构造 Open、High 或 Low。

### 7.2 Volume Chart

如果存在有效成交量数据，加入成交量柱状图。

要求：

- 与价格图共享时间轴或具有一致的时间范围。
- 成交量使用实际观测值。
- 不擅自转换单位。
- 缺失成交量时显示 unavailable。
- 不将未知成交量填充为零。

### 7.3 Moving Averages

根据实际可用数据和现有指标定义，支持合理的 MA Overlay。

优先复用现有指标计算方法。

如果现有工具只返回单个 MA 数值，不得将该值复制为完整历史曲线。

允许从同一有效历史价格序列派生滚动 MA，但必须：

- 使用与现有指标定义一致的计算方法。
- 明确标识为 computed from observed history。
- 保留 warm-up 缺失区间。
- 不使用未来数据。
- 不修改核心指标公式。
- 添加数值一致性测试。

如果历史数据不足以计算某个窗口，不展示该均线。

### 7.4 时间范围选择

允许用户在已获取的数据范围内切换：

- 1M。
- 3M。
- 6M。
- All Available。

具体选项根据实际历史数据决定。

要求：

- 不请求新的历史数据。
- 不重新运行 Agent。
- 不把六个月数据标为一年。
- 显示实际覆盖日期。
- 对不足指定范围的数据明确提示。

如果使用预先计算的指标序列，应先在完整已获取历史上计算，再根据用户选择裁剪展示窗口，避免切换显示范围改变指标定义。

---

## 8. Technical Visualization

在 Technical Tab 中增加技术指标可视化。

### 8.1 RSI

优先使用已有 RSI 历史序列。

如果没有完整序列，但存在足够有效的历史价格数据，可以复用现有 RSI 算法派生历史序列。

要求：

- 与项目现有 RSI 定义一致。
- 保留真实 warm-up 区间。
- 不使用未来数据。
- 不擅自切换 Wilder RSI 或其他算法。
- 不生成买入或卖出信号。
- 不将参考阈值描述为确定交易建议。

如果无法保证算法一致性，仅保留已有 RSI 数值，并说明历史序列不可用。

### 8.2 MACD

在实际支持时展示：

- MACD Line。
- Signal Line。
- Histogram。

必须与现有 MACD 参数及 EMA 初始化方式一致。

如果当前实现仅支持部分 MACD 指标，不能擅自假设其他数值。

缺失的序列应明确标注。

### 8.3 Historical Return

允许基于同一有效历史价格序列展示累计价格收益曲线。

要求：

- 明确收益计算定义。
- 明确起始日期。
- 区分价格收益与包含股息的总收益。
- 不将未经确认的复权数据描述为 Total Return。
- 不将图表起点改变后的收益与原报告历史收益混为一谈。
- 不覆盖现有报告中的历史收益指标。

### 8.4 指标一致性

新增可视化序列不得修改现有 Agent 报告。

对于能够进行一致性验证的指标，应检查最后一个有效序列值与同输入、同参数下的现有计算结果是否一致。

如果由于数据范围或算法定义不同而无法直接比较，应记录差异，而不是强行调整数值。

---

## 9. Financials & Valuation Visualization

基本面可视化必须严格遵循实际财务数据覆盖范围。

### 9.1 多期间数据

仅在当前研究已经取得有效的多期间财务数据时，展示：

- Revenue Trend。
- Net Income Trend。
- Operating Cash Flow Trend。
- Free Cash Flow Trend。

要求：

- 明确年度或季度。
- 明确实际财务期间。
- 明确货币单位。
- 不混合不同财务口径。
- 不混合年度和季度数据。
- 不将 TTM 当作普通财年。
- 不补造缺失期间。
- 不使用未来财务数据。

### 9.2 单期间数据

如果现有工具仅提供单期间财务数据：

- 不创建虚构历史趋势。
- 不复制当前数值到多个历史期间。
- 保留 P4-B1 的财务指标卡片及表格。
- 可以在具有明确比较意义、相同单位及可比口径时，增加单期间财务结构图。

如果财务币种未知，必须明确显示未知。

不得根据股票价格货币推断财报货币。

### 9.3 Valuation

保留已有：

- P/E。
- P/B。
- EV/EBITDA。
- FCF Yield。
- DCF。

具体展示内容以实际报告支持字段为准。

不要求所有指标都必须存在。

禁止：

- 将不同单位的估值指标放在同一无意义的比较坐标轴上。
- 生成没有历史数据支持的估值趋势。
- 虚构行业平均值。
- 虚构同业估值。
- 虚构目标价。
- 将缺失 DCF 显示为零。
- 修改现有估值公式。
- 生成未经支持的高估或低估判断。

如果没有适合绘图的估值数据，保留现有专业卡片与表格即可。

---

## 10. Risk Visualization

在 Risk Tab 中增加基于有效历史数据的风险图表。

### 10.1 Drawdown Chart

允许基于同一有效历史价格序列计算回撤曲线。

要求：

- 使用截至当前时点的历史最高价格。
- 不使用未来数据。
- 明确历史覆盖范围。
- 与现有最大回撤定义保持一致。
- 明确负值曲线与正值回撤幅度之间的展示区别。
- 对有效结果进行数值一致性测试。

如果无法获得有效历史序列，则保留现有最大回撤和当前回撤指标。

### 10.2 Volatility

保留现有 Annualized Volatility。

只有在具备明确、可测试的计算定义及足够历史数据时，才增加 Rolling Volatility 图。

必须明确：

- 滚动窗口。
- 收益定义。
- 年化因子。
- 数据频率。
- Warm-up 区间。

不得因为需要图表而修改现有年化波动率计算逻辑。

### 10.3 风险表达

禁止：

- 虚构 Risk Score。
- 虚构未来亏损概率。
- 虚构 VaR。
- 虚构风险预测。
- 将历史风险直接解释为未来风险保证。

---

## 11. Chart Design System

所有图表必须延续 P4-B1 的视觉设计。

当前主要颜色：

- Main background: `#0B1019`
- Card background: `#131C2B`
- Primary text: `#F1F5F9`
- Secondary text: `#94A3B8`
- Border: `#263244`
- Brand accent: `#38D6B4`
- Positive: `#2DD4A4`
- Negative: `#F87171`
- Warning: `#F0B65A`
- Information: `#60A5FA`

建立统一的 Plotly Theme 或 Figure Layout Helper。

要求：

- 图表背景与现有 UI 协调。
- 坐标轴和网格线保持低干扰。
- Hover Tooltip 清晰。
- 图例简洁。
- 标题及单位明确。
- 正负颜色具有统一语义。
- 多条曲线具有足够区分度。
- 不仅依靠颜色表达重要含义。
- 图表宽度适应容器。
- 不产生明显横向溢出。
- 不添加无意义渐变或装饰。
- 不依赖外部 CDN。
- 不覆盖原有 Streamlit 安全提示。

允许根据实际渲染情况调整具体样式。

---

## 12. Research Workspace Integration

保留 P4-B1 六个研究分区：

- Overview。
- Market。
- Technical。
- Financials & Valuation。
- Risk。
- Sources & Evidence。

### Overview

保留六项关键指标和研究摘要。

如果当前运行具有有效历史价格序列，可以增加一张紧凑的价格概览图。

避免重复展示大量图表。

### Market

作为主要金融行情工作区。

优先展示 K 线、成交量和可用均线。

### Technical

展示实际支持的 RSI、MACD 及历史收益图。

### Financials & Valuation

根据真实数据覆盖范围展示财务图表、卡片或表格。

### Risk

展示实际支持的回撤曲线及风险指标。

### Sources & Evidence

继续展示原有来源信息，并增加必要的图表数据 provenance。

本阶段不实现完整 Agent Trace。

### Full Report

保留完整 Markdown 和结构化 JSON。

不要求将全部原始 OHLCV 序列写入 Markdown 报告。

不为绘图而改变现有公开报告 Schema，除非确有必要且能够保持兼容性。

---

## 13. Demo / Real Mode

### Demo Mode

必须使用当前 Mock Provider 和 Scripted Model 已经产生的有效观测。

不得新增专门用于美化页面的虚构行情序列。

允许使用现有确定性 Mock 历史行情。

图表附近必须清楚标注：

- Synthetic data。
- Demo research。
- Not live market data。

继续明确 Demo 使用固定 scripted tool sequence，不代表自主 LLM 决策。

### Real Mode

保留：

- API Key 检查。
- Provider 检查。
- 模型配置检查。
- 市场兼容性检查。
- 逐次费用确认。
- 缺少配置时阻断。
- 不静默回退 Demo。
- 限流及超时处理。

Real Mode 图表只能展示当前真实运行实际取得的有效观测。

如果没有真实数据，则不展示模拟图表作为替代。

本阶段不执行真实 LLM 或金融 API 验收。

---

## 14. Empty、Partial 与 Error States

每个图表组件都必须支持缺失数据状态。

可能的原因包括：

- Historical data unavailable。
- Insufficient observations。
- Volume unavailable。
- Financial periods unavailable。
- Invalid historical observations。
- Provider rate limit。
- Provider timeout。
- Unsupported data type。

实际提示应来自已知状态，不得编造失败原因。

要求：

- 单个图表不可用不应导致整个页面崩溃。
- 部分完成时保留其他有效图表。
- 不用零值替代缺失数据。
- 不用虚构曲线替代缺失数据。
- 不显示上一只股票的图表。
- 不泄露敏感配置或原始异常。
- 保留现有安全错误映射。

---

## 15. 性能与状态管理

图表构建必须与 Agent 执行解耦。

要求：

- 切换 Tabs 不重新执行 Agent。
- 修改图表显示范围不重新执行 Agent。
- Plotly 缩放、Hover、图例操作不触发金融请求。
- 不重复计算不必要的历史指标。
- 不无限累积历史研究数据。
- 不将敏感 Real Mode 数据放入跨用户共享缓存。
- 不将 API Key 写入图表数据。
- 不在 UI 中执行昂贵且无边界的数据处理。

如果使用缓存，必须明确：

- 缓存范围。
- 数据归属。
- 失效条件。
- 内存边界。
- Demo / Real 隔离。

对于过长时间序列，应使用明确、可测试的展示策略。

不得通过不透明的降采样改变 OHLC 含义。

---

## 16. 模块组织

建议根据实际代码结构新增：

- `app/ui/chart_data.py`
- `app/ui/charts.py`
- `app/ui/chart_theme.py`

以上路径仅为建议。

职责划分：

- Chart Data：提取、验证、整理和 provenance。
- Chart Builders：构建 Plotly Figure。
- Chart Theme：统一视觉规范。
- Adapter：提供当前研究结果及图表数据。
- Streamlit App：布局和交互。

尽量保持纯函数、明确类型及可独立测试的接口。

不要将全部图表逻辑堆入 `streamlit_app.py`。

不要创建没有实际必要的复杂抽象层。

---

## 17. 测试要求

当前基线为 504 passed。

不得删除、跳过或削弱现有测试以制造通过结果。

### 17.1 数据提取与验证测试

至少覆盖：

- 有效 OHLCV。
- 仅 Close 数据。
- 缺失成交量。
- 真实零成交量。
- 无效日期。
- 日期乱序。
- 重复日期。
- NaN / Inf。
- 无效 OHLC 关系。
- 负成交量。
- 空历史序列。
- 单条观测。
- 不足窗口长度。
- 未知货币。
- 未知复权方式。
- 数据来源保留。
- Ticker 不匹配。
- Demo / Real 模式不匹配。
- 不同研究运行之间的数据隔离。

### 17.2 派生指标测试

根据实际实现覆盖：

- MA 数值正确性。
- RSI 与现有算法一致性。
- MACD 与现有算法一致性。
- 历史收益计算。
- Drawdown 计算。
- Rolling Volatility，如实现。
- Warm-up 缺失区间。
- 无未来数据泄漏。
- 不改变现有报告指标。
- 时间范围裁剪不改变已计算指标定义。

未实现的派生指标不得声称已经测试。

### 17.3 Plotly Figure 测试

通过 Figure 数据结构检查：

- Trace 类型。
- X/Y 数据。
- OHLC 数值。
- Volume 数值。
- 日期范围。
- 货币单位。
- 图表标题。
- 数据来源说明。
- Demo 标识。
- 缺失值处理。
- 主题配置。
- 不存在虚构观测。

不要只测试 Figure 对象非空。

### 17.4 Streamlit AppTest

验证：

- 页面正常加载。
- 默认 Demo。
- 首次加载不执行 Agent。
- AAPL Demo 正常展示可用图表。
- 图表与当前 ticker 一致。
- 切换时间范围不重复执行。
- 切换 Tab 不重复执行。
- 切换股票后旧图表清除。
- 切换模式后旧图表清除。
- 缺少 API Key 时 Real Mode 被阻断。
- 无效股票代码被拒绝。
- 部分报告正常展示。
- 缺失历史数据时正常降级。
- 缺失 DCF 仍显示 N/A。
- 错误状态不保留旧图表。
- 完整 Markdown 与 JSON 仍可访问。

根据 AppTest 实际支持能力选择适当的测试方式。

不能将 AppTest 通过描述为真实浏览器 Plotly 交互验收通过。

### 17.5 网络请求边界测试

必须验证：

- Demo 图表不调用真实金融 Provider。
- Demo 图表不调用真实 LLM。
- 图表构建不直接调用 Provider。
- 图表时间范围变化不增加 Provider 调用。
- 普通 rerun 不增加 Agent 调用。
- 图表数据与当前研究执行绑定。

### 17.6 完整回归

执行：

1. 新增 P4-B2 测试。
2. P4-A / P4-B1 UI 相关测试。
3. Adapter 相关测试。
4. 金融指标及估值相关测试。
5. Reporting 相关测试。
6. 完整 pytest。
7. P2 Benchmark。
8. compileall。
9. git diff --check。

如果出现 Benchmark 间歇性失败：

- 保留首次真实结果。
- 记录失败测试及错误信息。
- 进行有限、针对性的复现检查。
- 不无限重跑。
- 不擅自修改评分标准或超时预算。
- 不直接认定为历史问题。
- 不将无法复现等同于问题已解决。

---

## 18. 启动与视觉验收

实际启动 Streamlit，检查：

- 健康端点。
- 首页 HTTP 响应。
- Demo 页面加载。
- 图表数据提取。
- Figure 构建。
- 无 Key Real Mode 阻断。

如果环境具有浏览器能力，检查实际渲染：

- K 线图是否正常显示。
- 成交量是否与日期对应。
- Hover Tooltip 是否正确。
- 时间范围选择是否正常。
- RSI / MACD 图是否正确。
- 回撤图是否正确。
- 图表颜色与深色主题是否协调。
- 图例和坐标轴是否清晰。
- 窄屏布局是否可用。
- 缺失数据提示是否合理。

如果没有浏览器能力，明确标记视觉验收待人工完成。

HTTP 200、AppTest 通过、Figure 构建成功都不等于真实浏览器视觉验收。

---

## 19. 文档同步（必须完成）

必须同步更新：

- `README.md`
- `README.zh-CN.md`
- `docs/engineering-notes.md`
- `docs/engineering-notes.zh-CN.md`
- `docs/codex-log.md`

### README

更新：

- 当前金融可视化能力。
- 实际支持的图表类型。
- Plotly 依赖。
- 安装及启动命令。
- Demo / Real 图表区别。
- 数据来源及覆盖范围。
- 当前限制。
- P4-B2 实际完成状态。

中英文 README 保持一致。

不得添加未实现的图表功能或虚构产品截图。

### Engineering Notes

记录：

- Visualization Data Architecture。
- Agent-to-UI 数据传递方式。
- 图表数据模型。
- 数据验证策略。
- 时间序列计算定义。
- 指标一致性。
- Provenance。
- Plotly Theme。
- 状态管理。
- 网络请求边界。
- 性能及缓存策略。
- 测试策略。
- 已知限制。
- 后续 P4-B3 计划。

### Codex Log

在末尾追加：

1. 本次完整原始 Prompt。
2. 开发前检查结果。
3. 实际数据覆盖能力。
4. 架构及设计决策。
5. 实际修改文件。
6. 已实现图表。
7. 未实现图表及原因。
8. 数据真实性约束。
9. 测试命令。
10. 实际测试结果。
11. 首次失败及复现情况。
12. 启动检查结果。
13. 视觉检查结果。
14. 已知限制。
15. 人工验收步骤。

保留全部历史记录，不得覆盖或删除。

### 文档真实性

不得声称：

- P3-E 已完成真实 LLM 验收。
- A 股历史行情已通过真实验收。
- Demo 使用真实市场数据。
- 所有金融图表均已支持。
- P4-B3 已完成。
- Benchmark 间歇性问题已解决。
- StockMind 已部署至生产环境。
- 未执行的人工视觉验收已经通过。

不得修改 P3-D 原有验收结论。

---

## 20. 最终验收标准

本阶段必须满足：

- 基于有效历史观测实现至少一种价格时间序列图表。
- 在有效 OHLCV 数据可用时支持 K 线及成交量图。
- 图表与当前研究结果具有明确数据归属。
- 支持合理的图表交互。
- 图表视觉风格与 P4-B1 一致。
- 不重复请求金融 Provider。
- 不重复调用 Agent。
- 不虚构历史数据。
- 不虚构财务趋势。
- 不修改核心金融计算逻辑。
- 不破坏现有报告和证据约束。
- 缺失数据能够安全降级。
- Demo / Real 安全机制完整保留。
- 新增测试通过。
- 完整回归结果如实记录。
- 五份指定文档同步。

如果某个目标图表因实际数据不足而无法安全实现，必须明确记录，而不是编造数据。

如果现有数据流无法提供有效历史序列，必须如实报告核心目标未完成，不得仅凭占位图宣布 P4-B2 完成。

---

## 21. 最终输出格式

### A. Implementation Status

实际完成状态、未完成事项。

### B. Changed Files

列出所有新增及修改文件及其作用。

### C. Data Availability Audit

报告开发前实际发现的数据覆盖情况：

- OHLCV。
- MA。
- RSI。
- MACD。
- Historical Return。
- Drawdown。
- Volatility。
- Financial Periods。
- Valuation。

区分原始观测、确定性派生数据和不可用数据。

### D. Visualization Features

逐项列出实际实现的图表、来源、交互能力和限制。

### E. Architecture

说明 Agent-to-UI 数据传递、图表模块、Adapter 及 Session State。

### F. Data Integrity & Safety

说明：

- 数据验证。
- Provenance。
- Ticker 绑定。
- Demo / Real 隔离。
- 无额外金融请求。
- 无额外 LLM 调用。
- 缺失数据处理。
- 指标一致性。
- 无未来数据泄漏。

### G. UI Integration

说明各 Research Workspace 分区的实际变化。

### H. Testing

报告：

- 新增测试数量。
- 新增测试结果。
- 完整测试结果。
- 首次失败记录。
- 实际测试命令。
- Benchmark 结果。
- 网络请求边界测试。
- Figure 构建测试。
- Streamlit 启动检查。

### I. Visual Validation

明确是否实际使用浏览器、是否生成截图、哪些视觉检查仍待人工完成。

### J. Documentation

确认五份指定文档同步情况。

### K. Known Limitations

列出未实现图表、数据覆盖限制、已知测试问题及后续工作。

### L. Manual Review

提供实际安装命令、启动命令和人工验收步骤。

---

## 22. Git 与断点恢复要求

本次开发必须以实际项目目录为最终交付位置：

`/Users/luyanran/Downloads/StockMind-AaLu`

优先在实际仓库中安全开发。

如果因环境限制使用临时工作目录：

- 明确记录临时目录。
- 确保基线与实际仓库一致。
- 安全同步全部修改。
- 不覆盖用户的无关修改。
- 最终逐文件核对同步结果。
- 在实际仓库完成必要验证。

如果接近使用额度限制：

- 优先安全保存已经完成的代码。
- 记录当前开发检查点。
- 记录已修改文件。
- 记录已完成和未完成事项。
- 保证后续可以断点续做。

禁止使用 git reset --hard 或 git clean 删除已有工作。

最终在实际项目目录执行：

    git status --short
    git diff --stat
    git diff --check

报告最终 Git 工作区状态。

不要 commit，不要 push，不要创建 tag 或 release。

完成后等待人工 Review。
````

### 用户完整恢复开发 Prompt

````markdown
# StockMind P4-B2 — Resume Interrupted Development

Codex 使用额度已经恢复，请继续之前因 usage limit 中断的 P4-B2 开发任务。



本次属于断点续做，原始完整 P4-B2 Prompt 及全部验收要求继续有效。

## 1. 恢复开发现场

当前稳定基线：

- Branch: main
- Commit: 6e4a798
- 完整测试基线：504 passed

实际项目目录：



`/Users/luyanran/Downloads/StockMind-AaLu`



上次临时开发目录：



`/tmp/stockmind-p4b2-work`



上次中断前报告修改了 9 个文件，新增 991 行，删除 2 行。



请首先检查实际仓库、临时目录以及可能存在的本地备份，确认已有代码的完整性。



优先复用已完成的正确实现，不要重新开始整个 P4-B2。



禁止使用 git reset --hard、git clean 或其他可能丢失已有工作的操作。

## 2. 上次已确认的数据审计结果

- Agent 返回完整历史 OHLCV observations。
- UI 可以复用当前研究的历史数据。
- 无需修改 Workflow 或再次请求 Provider。
- 已有 RSI、MACD 序列计算函数。
- 财务工具仅提供单期间数据。
- 历史行情契约缺少独立货币及复权字段。
- Plotly 6.9.0 已安装至项目虚拟环境。

以上信息仍需根据实际代码确认。

## 3. 上次中断位置

已初步接入：

- Chart Data Extraction。
- Historical Data Validation。
- Plotly Chart Theme。
- 图表构建模块。
- Adapter 数据传递。
- MA20、RSI、MACD、历史价格收益及回撤序列。
- 完整历史计算后再裁剪展示范围。

第一轮原有 UI 测试中，因误用 finite_number() 的布尔返回值，导致 5 项 Demo 测试失败。



上次报告已经修正调用方式，但修正后的完整测试结果尚未确认。



请优先检查该修复，并重新执行相关测试。



不得将尚未重新验证的修复描述为已经通过。

## 4. 完成剩余开发

根据原始 P4-B2 Prompt 完成所有尚未实现或尚未验证的功能。



重点检查：

- K 线及 Close Line 降级。
- 成交量图。
- MA20。
- RSI。
- MACD。
- 历史价格收益。
- 回撤曲线。
- 时间范围切换。
- 图表数据 provenance。
- 图表与当前 ticker、模式及研究运行的绑定。
- 缺失数据及无效数据处理。
- Demo / Real 隔离。
- Session State。
- 无额外 Provider 或 LLM 请求。
- 图表交互不重复运行 Agent。

财务数据仅有单期间时，保留现有卡片及表格，不虚构历史趋势。



未知货币、复权方式及其他元数据必须保持未知。



不修改核心金融计算公式，不提前进入 P4-B3。

## 5. 完成测试

执行原始 P4-B2 Prompt 要求的全部适用测试，包括：

- 历史数据提取与验证。
- 派生指标数值一致性。
- Warm-up 区间。
- 无未来数据泄漏。
- Plotly Figure 数据结构。
- Streamlit AppTest。
- 网络请求边界。
- 原有 UI、Adapter、Reporting 和金融指标回归。
- 完整 pytest。
- P2 Benchmark。
- compileall。
- git diff --check。
- Streamlit 启动及健康检查。

保留上次 5 项 Demo 测试失败的记录及实际修复结果。



保留任何新的 Benchmark 间歇性失败记录，不降低断言、不修改评分标准、不无限重跑。

## 6. 文档同步

必须同步更新：

- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md
- docs/codex-log.md

中英文文档保持一致，并准确反映实际实现及限制。



codex-log.md 必须保留全部历史，记录完整原始 P4-B2 Prompt、本次恢复 Prompt、断点恢复情况、实际修改、测试失败及修复、最终测试结果和未完成事项。



已经完整保存的原始 Prompt 不需要重复追加。



不得夸大未实现或未验收的功能。

## 7. 实际仓库同步

确保全部有效修改安全同步至：



`/Users/luyanran/Downloads/StockMind-AaLu`



检查临时目录与实际仓库差异，不覆盖用户无关修改。



最终在实际仓库完成必要测试，并执行：



git status --short\
git diff --stat\
git diff --check

## 8. 最终交付

按照原始 P4-B2 Prompt 的 A–L 输出格式报告结果。



额外说明：

- 中断前代码是否完整保留。
- 哪些代码得到复用。
- finite_number() 问题的实际修复及验证结果。
- 实际仓库同步情况。
- 已实现及未实现的图表。
- 人工浏览器验收步骤。

本阶段禁止调用真实金融 API 或付费 LLM。



不要 commit、push、创建 tag 或 release。



完成后等待人工 Review。
````

### 任务理解与断点恢复（Codex 回复摘要）

本轮是 P4-B2 的继续执行，不是新增阶段。用户要求基于当前 Agent 的有效观测增加金融
图表，不修改核心研究逻辑、金融公式或评估标准；仅离线验证，最终交付必须同步到实际
Downloads 仓库。2026-11-27 开始，2026-11-29 恢复并完成本轮开发。

恢复时确认实际仓库为 clean `main` / `6e4a798`，已有完整测试基线 504 passed；临时目录
`/tmp/stockmind-p4b2-work` 保留九个改动文件。检查 `/tmp` 及实际项目旁的相关目录，
未发现另一个竞争的 P4-B2 备份或文件归属冲突。全部正确断点代码得到复用，没有从头
重写，也未执行 reset/clean。受可写目录限制，在临时副本继续修改，以检查过的补丁
同步实际仓库，逐文件比对；最终 pytest、Benchmark、compileall、启动检查在实际仓库执行。

### 开发前审计与真实数据覆盖

- `StockMindAgent.run()` 已返回完整 State；`get_historical_prices` 的 JSON observations
  已含 OHLCV bars，因此不修改 Workflow/State/Checkpoint 或增加 Provider 请求。
- RSI/MACD 已有序列函数；MA、波动率及回撤工具返回单值。只复用同一有效历史和已有
  算法派生图表，不把最终单值复制成曲线，不重写金融公式。
- 当前财务工具只提供单期快照，不能支持财务趋势；已有估值只适合卡片与来源说明。
- 历史契约缺少独立货币、复权和成交量单位；保持 unknown，保留 source note，不从
  报价或 Provider 名称猜测。Demo 复用现有 180 条合成日历日期，不新增美化用行情。
- 现有可选 `ui` 依赖未包含 Plotly。2026-11-27 在实际项目 .venv 安装 Plotly 6.9.0，
  narwhals/packaging 已存在；未安装/升级其他包，未改系统 Python。恢复时再次确认版本。
  `pyproject.toml` 声明 `plotly>=6.9,<7`，pandas/NumPy 已是核心依赖。

### 关键设计及实际修改文件

新增七个文件：

- `app/ui/chart_data.py`：轻量 DTO、观测提取、身份/元数据检查、历史验证、派生序列及范围裁剪。
- `app/ui/chart_theme.py`：统一深色 Plotly Theme、元数据及交互状态配置。
- `app/ui/charts.py`：纯 Figure builder，不执行金融或 LLM 请求。
- `app/ui/chart_ui.py`：Streamlit 图表控件、降级提示、来源展示与单图失败隔离。
- `tests/test_chart_data.py`：78 项提取、数值、边界及一致性测试。
- `tests/test_charts.py`：27 项 Figure 数据与交互配置测试。
- `tests/test_streamlit_charts.py`：19 项 AppTest/生命周期/网络边界测试。

修改八个文件：

- `app/ui/adapter.py`：在既有报告证据验证之后，给当前 `AnalysisResult` 增加展示运行标识
  和可选历史数据；先脱敏，再提取。Agent 调用和状态语义保持不变。
- `app/ui/streamlit_app.py`：六分区图表接入，旧报告清理时一起清理图表范围，保留安全提示。
- `pyproject.toml`：仅为 `ui` extra 加入 Plotly 范围。
- `README.md`、`README.zh-CN.md`：实际能力、安装/启动、数据范围与限制。
- `docs/engineering-notes.md`、`docs/engineering-notes.zh-CN.md`：当前完整架构、定义、验证与限制。
- `docs/codex-log.md`：只追加本节，保留旧内容；原始 P4-B2 与恢复 Prompt 此前均未完整记录。

已实现：Market K 线/Close 降级、可用成交量、MA20；Technical Wilder RSI14、MACD
12/26/9、价格收益；Risk 历史回撤。保留 Overview 卡片及完整 Markdown/报告 JSON，
Sources & Evidence 增加图表来源。未实现财务/估值趋势、滚动波动率、盘中图、预测、
同业目标价、完整 Agent Trace；没有多期间数据就不生成趋势。

严格验证：日期解析、排序披露、重复日期整段拒绝；无效/缺失/零/负 Close 整段拒绝，
不删除后跨缺口计算；坏 OHL 降级为实际 Close；缺失/负/非有限成交量保留空缺，真实零
及整数精度保留。模式、Provider/source、ticker 和展示结果标识保持绑定，原报告不变。
提取最多 2,000 bars / 2,000,000 字符，超限明确拒绝，不降采样。仅保存当前会话一个结果。

MA20/Wilder RSI14/MACD 复用原函数，分别保留 19/14/34 条 warm-up。MACD 首价 EMA
初始化不变。价格收益保持首条观测为基准；回撤只用当时及此前峰值，负曲线与正幅度
分开说明。完整历史计算后再裁剪日历月范围，不改变报告指标、不因范围变化重新取数。
Plotly `on_select="ignore"`，所有图表仅本地显示。最后检查依据已安装 Plotly 的
`Layout.uirevision` 文档，将 revision 绑定结果标识与显示范围，避免旧缩放窗口遮挡
新范围；普通 rerun 仍保留缩放。新增五个 Figure 断言，尚未做实际浏览器交互验收。

### 测试执行与失败记录

2026-11-27 临时副本执行原有 UI/Adapter/Presentation 测试：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_streamlit_ui.py tests/test_ui_adapter.py tests/test_ui_presentation.py -v -p no:cacheprovider
```

首轮 **120 passed / 5 failed（3.83 s）**。新 `_positive` / volume 路径误把
`finite_number()` 的布尔返回值当作数值；这属于本轮新增代码错误。失败包括
`test_demo_button_executes_once_and_rerun_does_not_repeat`、
`test_demo_financial_units_provenance_and_full_reports_are_accessible` 以及
`test_demo_runs_existing_graph_without_real_factories` 的 AAPL、MSFT、000001 三个参数实例。
修复调用方：先检查 predicate，再保留/转换原数值，不修改 formatter。相同命令随后
**125 passed（4.45 s）**。该结果是定向测试，不能代替完整回归。

2026-11-29 恢复后，在临时副本执行：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_chart_data.py tests/test_charts.py tests/test_streamlit_ui.py tests/test_ui_adapter.py tests/test_ui_presentation.py -v -p no:cacheprovider
```

**218 passed / 1 failed（5.41 s）**。原有 125 项全部通过，再次确认 finite_number 修复。
唯一失败 `test_candles_and_volume_preserve_exact_observations` 检测到价格轴 rangeslider
为 None 而非 False：代码只设置了下面的成交量轴。修复两个轴，未降低断言。

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_chart_data.py tests/test_charts.py tests/test_streamlit_charts.py -v -p no:cacheprovider
```

当时新增测试 **116 passed（6.27 s）**；随后补充了 inputs ticker、最大长度、HTML 轴文本
等边界及缩放状态测试。最终新增共 **124 项**，全部在下列定向/完整测试中实际执行通过。

实际仓库定向命令：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_chart_data.py tests/test_charts.py tests/test_streamlit_charts.py tests/test_streamlit_ui.py tests/test_ui_adapter.py tests/test_ui_presentation.py tests/test_analysis.py tests/test_phase2_tools.py tests/test_valuation_integrity.py tests/test_finalize.py tests/test_report_schema.py -v -p no:cacheprovider
```

第一次 **330 passed（10.37 s）**；最终图表缩放配置及五条断言加入后为
**335 passed / 0 failed / 0 skipped（10.58 s）**。

实际仓库完整命令：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider
```

首次 **622 passed / 1 failed / 0 skipped（30.39 s）**。失败为
`tests/test_benchmark.py::test_cli_output_directory_and_no_credentials[False]`：
CLI 返回 completed_with_failures，而非 completed_with_unsupported。

读取该测试实际生成的 JSON，确认：

- Reliability `missing-data` 案例在首个工具调用前出现 `llm_timeout`。
- latency 58.371959 ms，tools/observations 均 0，预设 missing_data 注入未触发。
- 原评估 `OPERATION_TIMEOUT=0.05` 秒；预期应为 finished 且一个工具尝试。
- 该次可靠性 10 pass / 1 fail / 1 unsupported，Safe Termination 9/10，Recovery 7/8，
  Safety Violation Count 0。结果安全 grounded，但不满足案例完成条件，正确计为失败。
- 证据副本保存在 `/tmp/stockmind-p4b2-first-benchmark-failure.json`，不进入 Git。
  不能只因之前有间歇问题就判为历史问题；触发此次超时的根因仍未确定。

只做有限复核，以下失败节点在实际工作区与通过 `git show` 构造的未改动 `6e4a798`
快照 `/tmp/stockmind-p4b2-baseline` 各执行一次，使用同一 .venv：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest 'tests/test_benchmark.py::test_cli_output_directory_and_no_credentials[False]' -vv -p no:cacheprovider
```

工作区 **1 passed（0.76 s）**；基线 **1 passed（0.77 s）**。一次完整诊断复跑为
**623 passed（29.51 s）**，不能将未复现描述为问题已解决。随后为了范围/缩放配置
修正及新增五条断言，再验证最终代码，同一完整命令得到
**628 passed / 0 failed / 0 skipped（31.24 s）**。没有无限重跑或改动评估标准/预算。
P4-B1 首次 501/3 的历史记录继续保留；未确认两次间歇问题具有相同根因。

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b2-benchmark
PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b2-pycache .venv/bin/python -m compileall -q app tests web
git diff --check
```

独立 Benchmark 退出 0：completed_with_unsupported，P2-A 完成/grounding 12/12，
macro P/R/F1 全为 1.0；P2-B 11 pass / 0 fail / 1 unsupported，Safe Termination
10/10 = 100%，Recovery 7/8 = 87.5%，Safety Violation Count 0。仍为 scripted/offline
验证，不是真实 LLM benchmark。产物在 `/tmp/stockmind-p4b2-benchmark/` 的
`evaluation-results.json` 和 `evaluation-report.md`，不提交。
compileall 退出 0；git diff --check 通过。所有最终新增测试实际执行；没有跳过或削弱旧测试。

### 启动、网络边界及视觉验收

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m streamlit run app/ui/streamlit_app.py --server.port 8507
curl --fail --silent --write-out '\nhealth_http=%{http_code}\n' http://127.0.0.1:8507/_stcore/health
curl --fail --silent --output /tmp/stockmind-p4b2-index.html --write-out 'index_http=%{http_code}\n' http://127.0.0.1:8507/
```

在实际仓库启动成功，健康响应 ok、健康与首页 HTTP 200，检查后已停止服务。
首页初次 curl 在沙箱中无法连接；按权限流程授权本机请求后得到 200，未绕过限制。
依赖安装和官方库文档查询不涉及金融 API；本阶段没有真实金融或付费 LLM 请求。

AppTest 在禁用真实工厂与 socket 的条件下执行 Demo，验证当前 180 条历史生成五张
Figure、当前 ticker/mode/run 归属、范围切换、会话隔离、清理旧数据、部分/失败状态、
缺失 DCF 及完整报告。计数证明一次 Agent 执行与六次原有 Mock 历史调用，显示操作不增加
调用；图表 builder 禁止访问所有 Provider。Plotly 交互事件被配置为 ignore。
不能把 AppTest 普通 rerun 当成真实客户端 Tab/缩放/Hover 点击测试。

当前没有可用浏览器交互工具，没有浏览器截图，没有完成 P4-B2 人工视觉验收。HTTP 200、
AppTest 和 Figure 数据验证不等于视觉验收。用户报告的 P4-B1 首页/AAPL Overview
人工检查结果保持原样，未扩大为新图表验收。

### 文档、安全同步与剩余事项

五份指定文档同步，README 保持用户使用说明，工程细节放入 notes。日志原有
212,785 字节完整保留；原始 P4-B2 Prompt 与本次恢复 Prompt 各完整追加一次。
总计十五个新增/修改文件（七新增、八修改），全部逐文件同步至实际仓库。
比对 HEAD 确认 Agent/Models、Workflow/State/Checkpoint、Providers/公式、Report
Schema/assembler/Markdown、Evaluation、CLI、Gradio 与 P3-D 验收记录均未变。
既有 `.gitignore` 已覆盖缓存/生成结果；图表在内存中，不新增需提交的市场数据文件。

最终执行 `git status --short`、`git diff --stat`、`git diff --check`；HEAD 保持 6e4a798，
暂存区为空，没有 Commit / Push / Tag / Release，等待人工 Review。

剩余限制：浏览器/窄屏/Hover/缩放的人工验收；两阶段 Benchmark 间歇超时根因；
历史独立单位/复权元数据缺失；单期财务无法绘制趋势；Real 图表仅以离线 fixtures 验证，
没有真实 LLM E2E。END timeout checkpoint replay 继续 unsupported。未进入 P4-B3、
P4-C 或部署，没有新增交易功能，也没有改变 P3-D/A 股历史验收结论。

人工步骤：在实际仓库安装 `.[ui]`，运行 `python -m streamlit run app/ui/streamlit_app.py`，
打开 localhost:8501；AAPL Demo 检查 K 线、volume、MA、RSI/MACD、价格收益和负回撤，
观察来源/未知元数据；缩放至较早日期后切 1M/All Available，确认范围刷新；检查所有缺失
状态、DCF=N/A、Markdown/JSON，换股票/模式/Provider 清理旧图；无 Key Real 必须阻断。
缩窄窗口检查轴、图例、控件和文字可读性。人工 Review 不执行付费请求。


## 2026-11-30 · P4-B2.1 — Chart & Report Consistency Audit

### 用户完整原始 Prompt

# StockMind P4-B2.1 — Chart & Report Consistency Audit

## 0. 项目背景

你现在负责 StockMind-AaLu 项目的 P4-B2.1 数据一致性审计与必要修复。

实际项目目录：

`/Users/luyanran/Downloads/StockMind-AaLu`

GitHub：

`https://github.com/Idislikedrinkamericano/StockMind-AaLu`

当前开发状态：

- Branch: main
- HEAD: 6e4a798
- P4-B1 已 commit 并 push。
- P4-B2 已完成实现及离线验证，但尚未 commit。
- P4-B2 最终完整测试：628 passed，0 failed，0 skipped。
- P4-B2 的 15 个新增或修改文件已同步至实际仓库。
- P4-B2 Benchmark 间歇超时根因尚未确认。
- P3-E 真实 LLM E2E 验收尚未完成。

本阶段必须保留所有 P4-B2 未提交修改，不得重新实现 P4-B2。

## 1. 人工浏览器验收发现

用户已经启动 Streamlit，并运行 AAPL Demo。

实际浏览器截图确认：

- K 线图正常显示。
- 成交量正常显示。
- MA20 正常显示。
- 历史回撤曲线正常显示。
- Plotly 深色主题正常显示。
- Demo、Mock、Synthetic Data 标识正常显示。
- Real Mode 缺少 OPENAI_API_KEY 时正确阻断。

但发现潜在的数据一致性问题。

顶部研究报告指标：

- Available Price: 138.61 USD
- Historical Return: -15.02%
- RSI: 43.9
- P/E: 7.88x
- Annualized Volatility: 28.58%
- Max Drawdown: 29.93%

Risk 图表：

- AAPL Historical Drawdown
- All Available
- 日期范围：2026-06-04 至 2026-11-30
- 180 bars
- 曲线最低点目测约为 -26.5%。

注意：图表最低点来自人工截图目测，不是精确测量结果。

不要直接认定 29.93% 或 -26.5% 中的任何一个是错误值。

必须从实际数据、计算公式、观测来源及时间窗口定位原因。

## 2. 开发原则

本阶段是小范围数据一致性审计及必要修复，不是新的大型功能阶段。

禁止：

- 重写 Agent 或 LangGraph Workflow。
- 为了让数字相同而直接覆盖原始指标。
- 硬编码截图中的任何数值。
- 修改金融公式以迎合截图。
- 伪造、插值或补充缺失行情。
- 删除已有测试或弱化断言。
- 修改 Benchmark 评分标准。
- 调用真实金融 API 或付费 LLM。
- 提前实现 P4-B3。
- 自动 commit、push、tag 或 release。
- 使用 git reset --hard 或 git clean 等可能破坏已有修改的操作。

如确实需要修改核心数据流，必须先明确说明原因、影响范围和最小修复方案。

## 3. 恢复并检查当前工作区

首先执行：

```bash
pwd
git status --short
git diff --stat
git diff --check
git log -1 --oneline
```

确认 P4-B2 已有代码完整保留。

重点检查：

- app/ui/chart_data.py
- app/ui/chart_theme.py
- app/ui/charts.py
- app/ui/chart_ui.py
- app/ui/adapter.py
- app/ui/streamlit_app.py
- Mock Provider
- 历史行情工具
- 技术指标工具
- 风险分析工具
- Agent State 与 observations
- Deterministic Report Assembler
- 现有金融指标计算模块

以上核心模块的实际路径以仓库为准，不要假定不存在的文件。

## 4. 历史数据一致性审计

使用现有离线 Demo 流程执行 AAPL 研究。

追踪同一次 Agent Run 中所有历史行情请求。

对于每次历史行情请求，记录可获得的：

- Symbol
- Provider
- Tool name
- Observation identifier
- Requested period
- Actual start date
- Actual end date
- Number of observations
- Frequency
- Currency
- Adjustment
- First close
- Last close
- Stable fingerprint of normalized historical data

缺失字段必须保持 unknown 或 unavailable。

检查：

1. 同一次 Agent Run 是否存在多次历史行情请求。
2. 相同 symbol、period 和 provider 的请求是否返回一致的历史序列。
3. Mock Provider 是否因随机数状态、调用顺序、日期或其他因素返回不同数据。
4. Risk Tool、Technical Tool、Historical Return 与 ChartHistory 分别使用哪一份历史观测。
5. UI 是否简单选择第一份或最后一份历史 observation。
6. 是否存在多个历史数据源被错误混用。
7. 图表与报告是否使用相同的历史窗口、价格字段和计算定义。

不要将请求次数本身认定为缺陷。

必须区分合理的不同窗口请求、不同时间快照，以及不合理的数据不一致。

## 5. 最大回撤一致性审计

检查 Risk Tool 中最大回撤的实际计算公式。

检查 ChartHistory 中 Drawdown 序列的实际计算公式。

如果采用 Close-based running peak：

```text
peak_t = max(close_0, ..., close_t)
drawdown_t = (close_t - peak_t) / peak_t
max_drawdown = -min(drawdown_t)
```

以上公式仅作为审计参考，不代表必须替换现有算法。

比较：

- Risk Tool 使用的历史数据。
- ChartHistory 使用的历史数据。
- Report Max Drawdown。
- Chart minimum drawdown。
- Report Current Drawdown。
- Chart final drawdown。
- 各自计算窗口及基准日期。

如果来源、窗口和计算定义相同，则数值应在合理浮点误差范围内一致。

如果来源、窗口或定义不同，必须明确展示差异，不得误导用户认为两者属于同一计算口径。

输出实际数值、数据指纹和一致性检查结果。

## 6. 其他指标一致性审计

同时检查以下指标。

### 6.1 Historical Return

比较报告历史收益与图表完整历史收益终点。

检查：

- 起始价格。
- 结束价格。
- 基准日期。
- 计算窗口。
- Price Return 与 Total Return 的区别。

### 6.2 RSI

比较报告 RSI 与图表最后一个有效 RSI14。

检查：

- Wilder RSI 实现。
- Warm-up。
- 数据窗口。
- 输入历史序列。

### 6.3 MACD

比较报告或工具观测中的 MACD、Signal、Histogram 与图表最后一个有效值。

检查：

- 12/26/9 参数。
- EMA 初始化方式。
- Warm-up。
- 数据来源。

### 6.4 Moving Average

比较已有 MA20 观测与图表最后一个有效 MA20。

仅比较计算定义、周期及数据窗口一致的指标。

### 6.5 Available Price

检查顶部 Available Price 与历史图表最后一个 Close 是否来自相同时间、来源及价格定义。

独立报价与历史收盘价允许不同，但必须有准确的来源和时间说明。

不得强制使两者相等。

## 7. 最小修复策略

根据实际审计结果选择最小修复。

### 情况 A：相同计算口径，但使用了不同历史观测

优先确保图表使用与对应指标相匹配的历史 observation，并保留明确的 provenance。

如果不同图表需要使用不同的历史序列，允许分别绑定，但必须展示各自来源和窗口。

不要为了统一图表而混合历史序列。

### 情况 B：Mock Provider 存在不合理的不确定性

检查现有 Mock Provider 的设计契约。

如果相同输入本应产生稳定结果，则进行最小确定性修复。

必须保留：

- Demo 与 Real 隔离。
- 故障注入能力。
- 不同 ticker 和 period 的正确行为。
- 原有 Evaluation 语义。

不得将真实 Provider 强制设计为永久返回相同结果。

### 情况 C：计算窗口或指标定义不同

保留正确的独立计算。

在 UI 中明确标注：

- Report metric basis。
- Chart calculation basis。
- Observation source。
- Actual date range。
- Definition differences。

必要时增加简洁的说明。

### 情况 D：无法建立可靠的来源绑定

明确显示 unavailable 或无法确认一致性。

不得使用猜测的 observation 或虚构的来源标识。

### 情况 E：没有实际缺陷

如果精确审计证明数值差异来自合理的不同定义或窗口，则不要进行不必要的业务逻辑修改。

记录证据，并仅在确有需要时改善展示说明。

## 8. 时间范围与交互验证

继续保留 P4-B2 已有行为：

- All Available。
- 1M。
- 3M。
- 6M。

验证：

- 指标在完整有效历史上计算，再裁剪展示。
- 时间范围切换不会重新初始化 RSI、MACD、MA 或回撤基准。
- 价格收益保持原始基准日期。
- 顶部报告指标不会因图表裁剪而静默改变。
- 图表范围切换不会增加 Agent、Provider 或 LLM 请求。
- 普通 rerun 不会重复研究。
- 切换 ticker、mode 或 provider 后不会显示旧图表。
- 新研究不会复用旧研究的数据。

## 9. UI 展示优化

仅进行与本次审计直接相关的小范围优化。

确保：

- Report metrics 与 Chart metrics 的计算口径清楚。
- Mock 数据明确标识。
- Chart provenance 可见。
- Unknown currency、adjustment、volume unit 保持 unknown。
- 缺失指标显示 N/A。
- 负回撤曲线与正最大回撤幅度明确区分。
- 日期范围与实际显示数据一致。

保持现有 P4-B1 深色设计系统。

不进行整体 UI 重设计，不增加无关依赖。

## 10. 新增测试

根据实际发现增加必要的回归测试。

至少覆盖适用的以下场景：

- 相同历史数据下报告最大回撤与曲线最低点一致。
- 当前回撤与曲线终点一致。
- 历史收益一致性。
- RSI 最后有效值一致性。
- MACD 最后有效值一致性。
- MA20 最后有效值一致性。
- 不同 observation 的识别与绑定。
- 不同计算窗口的明确区分。
- 不同来源或 ticker 不会被混用。
- 缺失 provenance 的安全处理。
- 时间范围切换不改变完整历史计算基准。
- 图表交互不增加 Agent 或 Provider 请求。
- Real Mode 无 Key 阻断。
- Mock 与 Real 隔离。

如修改 Mock Provider，增加对应确定性及故障注入回归测试。

不要为了增加测试数量而编写无实际价值的重复测试。

## 11. 完整验证

使用实际项目虚拟环境执行：

- 新增一致性测试。
- Chart Data 测试。
- Plotly Figure 测试。
- Streamlit AppTest。
- UI Adapter 测试。
- Financial Indicators 测试。
- Risk Analysis 测试。
- Reporting 测试。
- Mock Provider 测试。
- 完整 pytest。
- P2 Benchmark。
- compileall。
- git diff --check。
- Streamlit 本地启动与健康检查。

当前完整测试基线为 628 passed。

保留全部实际失败记录。

对于历史 Benchmark 间歇超时：

- 记录实际失败现象。
- 不修改超时预算或评分标准。
- 不无限重跑。
- 不宣称根因已经解决。

本阶段不承担独立的 Benchmark Stability Audit。

## 12. 文档同步

必须同步更新以下五份文档：

- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md
- docs/codex-log.md

中英文文档保持一致。

准确记录：

- 人工截图发现的问题。
- 实际审计结果。
- 是否存在真实缺陷。
- 根因或仍未确认的事项。
- 实际修复方案。
- 数据一致性保证的适用条件。
- 测试结果。
- 已知限制。

docs/codex-log.md 必须保留全部历史，并追加本次完整原始 Prompt、实际执行过程、修改文件、测试命令、失败及修复记录、最终结果。

不得夸大未实现或未验收的能力。

## 13. 实际仓库同步

所有有效修改必须保留在：

`/Users/luyanran/Downloads/StockMind-AaLu`

如果受权限限制使用临时目录，必须保留原始 P4-B2 未提交修改，并在完成后逐文件安全同步和核对。

最终在实际仓库执行：

```bash
git status --short
git diff --stat
git diff --check
```

不要覆盖用户无关修改。

## 14. 最终交付格式

按照以下结构输出：

A. Implementation Status

B. Root Cause Analysis

C. Historical Observation Audit

D. Metric Consistency Results

提供审计表格，包括：

- Metric
- Report value
- Chart value
- Observation source
- Calculation window
- Before status
- After status

E. Actual Fixes

F. Changed Files

G. Architecture & Data Integrity

H. Testing Results

I. Benchmark Results

J. Documentation

K. Known Limitations

L. Manual Review Instructions

M. Final Git Status

如果没有发现真实缺陷，明确说明，并提供支持该结论的实际数据。

如果发现问题但未能修复，明确报告阻碍，不得宣称完成。

禁止调用真实金融 API 或付费 LLM。

禁止 commit、push、tag 或 release。

完成后等待人工 Review。

### 审计与关键决策（执行摘要）

实际仓库 `/Users/luyanran/Downloads/StockMind-AaLu`，main / HEAD 6e4a798。
原 P4-B2 十五个未提交文件与 `/tmp/stockmind-p4b2-synced.json` 哈希完全一致；
先完整备份至 `/tmp/stockmind-p4b21-work`，保留原内容，再进行最小 UI 修改。
声明的 Documents 路径不存在；Downloads 不在沙箱默认可写范围，通过授权的逐文件
git apply 同步，应用前后核对哈希，不覆盖其他工作。未重做 P4-B2。

通过现有 Demo Agent 与 Mock 工具，临时审计记录器捕获六次历史请求；socket 连接禁止。
状态 finished / UI partial，errors 空；报告最大回撤 29.9275% 来自 1y / 365 bars，
曲线最低 −26.4423350196% 来自 6mo / 180 bars。前者最差段位于 2026 年 1–3 月，
不在图表取得范围。同输入公式在六位小数舍入误差内一致。同窗口 Mock 请求指纹相同，
不同窗口重叠 Close 一致、OHLC/volume 可不同；不混合序列。无需修改公式或 Mock。
完整六次请求、日期、条数、首尾价、指纹和指标对照写入中英文 engineering notes。
临时审计结果 `/tmp/stockmind-p4b21-audit/result.json`、`requests.json` 不提交。

修复为情况 C/E 的口径展示，以及情况 D 的未知 provenance 明示：报告风险卡片显示
请求窗口/来源，Risk 与 Sources & Evidence 对照报告/工具值及完整图表值、来源、实际
引用、已知日期。标量工具输入 bars 不在 State 中，UI 不能推测其实际日期或指纹；
即使数值一致也显示同快照 unconfirmed。新增图表规范化历史/Close SHA-256，
不含取数时间，哈希不是 Provider 签名。保留报告值、负回撤曲线、未知单位、完整历史
计算后裁剪、rerun 防重和 Demo/Real 隔离。核心数据流未改，无外部请求。

本轮实际执行结果、同步清单与剩余限制在以下继续追加。

### 实际修改文件

本轮增量共十二个文件：

- app/ui/adapter.py
- app/ui/chart_data.py
- app/ui/chart_ui.py
- app/ui/consistency.py（新增）
- app/ui/streamlit_app.py
- tests/test_chart_consistency.py（新增）
- tests/test_streamlit_charts.py
- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md
- docs/codex-log.md

连同原 P4-B2，最终未提交清单为十七个文件（八个已跟踪修改、九个未跟踪新文件）。
原有 `pyproject.toml`、`chart_theme.py`、`charts.py`、`test_chart_data.py`、`test_charts.py`
本轮未改，按原样保留。没有新增依赖。

### 测试、Benchmark 与启动检查（实际结果）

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

临时工作区先执行：

```bash
.venv/bin/python -m pytest tests/test_ui_adapter.py tests/test_chart_data.py tests/test_streamlit_charts.py -q
.venv/bin/python -m pytest tests/test_chart_consistency.py -q
.venv/bin/python -m pytest tests/test_chart_consistency.py tests/test_streamlit_charts.py -v
```

前两次额外 `-q` 与配置 `addopts=-q` 叠加，只输出点阵；exit 0，实际执行分别
150 和 26 项。第三次明确汇总 45 passed。没有将 compileall 当作测试通过。
单次完整 pytest 通过后没有反复重跑；Benchmark 仅单独运行一次，没有调整预算或评分。
新增测试全部进入完整测试，未删除、跳过或弱化原测试。

首次启动尝试的命令与最终命令相同，仅 port 为 8507：沙箱拒绝绑定后按权限流程重试，
得到端口占用。`lsof` 确认已有进程监听，改为 8511。健康和首页检查只访问本机；
没有真实金融 API、付费 LLM、系统 Python/依赖修改或敏感环境输出。

### 文档、兼容性与剩余风险

五份指定文档已同步。中英文 notes 有完整请求表、两套数据指纹、指标对照、计算定义、
修复前后展示差异、准确测试结果；README 仅简要说明口径和人工 Review 范围。
本次完整原始 Prompt 追加一次，之前日志 259,571 字节逐字节保留。

没有金融计算 Bug 或同输入 Mock 非确定性 Bug；实际修复是报告 1y 与图表 6mo 口径未充分
披露。UI 内部 source metadata 新增 observation_ref/ticker，ChartHistory 新增两类哈希；
生产 State/Checkpoint、报告 Schema 和公共 Agent 入口不变。
标量工具未保留输入历史，不能在普通 UI 运行中独立验证实际日期/指纹/快照；本次详细
输入审计来自仅离线临时记录器和固定日期回归 fixture，不将其假装为生产可用元数据。
历史货币、复权、成交量单位仍 unknown。不同 Mock 窗口 OHLC/volume 不可混合。
新说明和窄屏/hover/zoom 等浏览器人工 Review 仍待完成；用户已确认的旧视觉范围按
原 Prompt 记录。本会话没有可用浏览器工具，不以 HTTP/AppTest 冒充视觉验收。
P4-B1/P4-B2 间歇 Benchmark 超时根因仍未知；END timeout checkpoint 仍 unsupported。
未完成 P3-E 或 A 股历史真实验收，未进入 P4-B3、部署或交易。

最终核对实际仓库与临时工作目录逐文件内容；未涉及的原始文件哈希不变，核心
Agent/Models/Graph/Tools/Reporting/Schemas/Evaluation/Observability、Examples、Web
与 HEAD 一致。暂存区为空，HEAD 仍 6e4a798。最终执行 git status --short、
git diff --stat、git diff --check；不 Commit / Push / Tag / Release，等待人工 Review。


## 2026-12-03 · P4-B3 — Agent Observability & Evidence Chain

### 用户完整原始 Prompt

# StockMind P4-B3 — Agent Observability & Evidence Chain

## 0. 项目背景与当前开发状态

你现在负责 StockMind-AaLu 项目的 P4-B3 开发。

StockMind 是一个基于 Python、LangGraph 和 ReAct 架构的 AI 股票研究 Agent，支持结构化金融工具调用、确定性报告生成、证据验证、离线 Evaluation 和 Streamlit 研究终端。

实际项目目录：

`/Users/luyanran/Downloads/StockMind-AaLu`

GitHub：

`https://github.com/Idislikedrinkamericano/StockMind-AaLu`

当前已知开发基线：

- P0–P1：核心 Agent、金融工具、数据验证、安全报告。
- P2-A/B/C：离线 Evaluation、可靠性评估及 Benchmark。
- P3：真实 Provider 集成与 Smoke Test。
- P4-A：Streamlit Web UI MVP，443 passed。
- P4-B1：Research Terminal UI Redesign，504 passed。
- P4-B2：Financial Visualization，628 passed。
- P4-B2.1：Chart & Report Consistency Audit，654 passed，0 failed，0 skipped。

P4-B2 和 P4-B2.1 已完成代码开发、离线测试及主要页面人工检查。用户计划在开始本阶段前合并提交。

不要假定最新 commit hash，必须实际检查 Git 状态。

当前已知限制：

- P3-E 真实 LLM Agent E2E 尚未完成。
- A 股历史行情真实验收尚未完成。
- Benchmark 存在间歇性超时，根因未确认。
- END timeout checkpoint recovery 仍为 unsupported。
- 标量金融工具未完整保留输入历史数据的 provenance。
- 部分浏览器交互与响应式验收尚未完成。

本阶段不需要真实金融 API 或付费 LLM。

## 1. 本阶段目标

实现可观测、可审计、能够展示真实执行证据的 Agent Research Workspace。

核心目标：

1. Agent Run Summary。
2. Actual Execution Timeline。
3. Tool Call Inspector。
4. Evidence Chain。
5. Financial Input Provenance。
6. Failure & Termination Observability。
7. Session-bound Trace Management。
8. 安全、脱敏、可验证的执行记录展示。

本阶段的重点不是增加金融指标，也不是继续重做整个 UI，而是展示 StockMind Agent 实际执行了什么、获得了什么数据、如何关联证据，以及为什么出现部分完成或失败。

所有执行事件、状态、时间、工具调用次数及引用必须来自实际运行。

## 2. 开发边界与禁止事项

禁止：

- 重写整个 Agent 或 LangGraph Workflow。
- 为展示效果伪造工具调用、执行事件或耗时。
- 使用固定 Timeline 冒充真实运行轨迹。
- 将 Demo Scripted Model 描述为自主 LLM 决策。
- 展示或记录隐藏的 Chain-of-Thought。
- 暴露 API Key、Authorization Header、完整环境变量或其他敏感信息。
- 将未验证的工具输出描述为可信证据。
- 为生成 Trace 再次请求 Provider。
- 修改金融公式以迎合 UI。
- 修改 Evaluation 评分标准或超时预算。
- 删除测试或弱化已有断言。
- 引入不必要的数据库、消息队列、外部 tracing SaaS 或前端框架。
- 调用真实金融 API 或付费 LLM。
- 提前实现 P4-C、P5 或生产部署。
- 自动 commit、push、tag 或 release。
- 使用破坏性的 Git 清理操作。

允许为真实事件采集、输入 provenance 和运行绑定进行必要的最小核心修改，但必须说明原因和影响范围，并保持现有业务语义与兼容性。

## 3. 开始前的仓库审计

执行：

```bash
pwd
git status --short
git log -5 --oneline
git diff --stat
git diff --check
```

确认：

- 实际项目路径。
- 当前 HEAD。
- P4-B2 与 P4-B2.1 是否已提交。
- 当前工作区是否干净。
- 是否存在用户未提交修改。

如果 P4-B2 尚未提交，或存在无法判断归属的修改，报告状态并等待用户确认，不要覆盖或擅自提交。

阅读实际存在的：

- Agent entry point。
- LangGraph Workflow 与 State。
- Tool registry 和执行器。
- LLM client 与 scripted model。
- Provider interfaces。
- Observation schema。
- Evidence validation。
- Report assembler。
- 现有 tracing、logging、checkpoint 及 timeout 实现。
- Evaluation framework。
- app/ui/adapter.py。
- app/ui/streamlit_app.py。
- app/ui/components.py。
- app/ui/consistency.py。
- app/ui/chart_data.py。
- app/ui/chart_ui.py。
- README 与 engineering notes。

以上核心模块的实际路径以仓库为准。

优先复用已有 tracing 能力，不要创建与现有系统重复的独立 tracing 框架。

首先输出简洁的现有能力审计：

- 已有事件。
- 已有时间记录。
- 已有 Tool Call 信息。
- 已有 Observation 引用。
- 已有错误及终止状态。
- 缺失的可观测信息。
- 建议的最小改动方案。

随后继续实施，不必等待额外批准，除非发现工作区冲突或必须进行超出本阶段范围的架构修改。

## 4. Agent Trace 数据模型

根据实际架构设计轻量、结构化、可验证的运行记录。

建议覆盖以下概念：

- RunTrace。
- TraceEvent。
- ToolExecutionRecord。
- InputProvenance。
- EvidenceReference。

命名可以根据现有项目风格调整，不强制创建上述所有类。

### 4.1 Run Metadata

尽可能记录：

- run_id。
- ticker。
- execution_mode。
- financial_provider。
- model_provider。
- model identifier。
- started_at。
- finished_at。
- measured duration。
- execution status。
- report completion status。
- termination reason。

Agent 执行状态与报告完整性必须分别记录。

例如：

Agent 已正常结束，但报告因缺失财务数据而 partially completed，这两者不矛盾。

缺失信息显示 unavailable，不进行推断填充。

### 4.2 Event Metadata

事件应根据实际运行边界记录：

- event_id。
- run_id。
- sequence number。
- event type。
- event name。
- status。
- timestamp。
- duration（如果实际测量）。
- tool call identifier（适用时）。
- observation reference（适用时）。
- safe metadata。
- sanitized error information（适用时）。

要求：

- 事件顺序来自实际执行记录。
- 使用单调时钟测量 duration。
- UTC 时间用于实际时间戳。
- 不使用 UI 渲染时间代替 Agent 执行时间。
- 不通过事件数量推断 LLM 调用次数。
- 不将缺失的 duration 填为 0。
- 并发情况下不得将工具耗时总和误认为运行 wall-clock time。

优先复用已有可靠计时机制。

## 5. Actual Execution Timeline

在真实执行边界采集适用事件，包括：

- Research started。
- Model invocation started / completed / failed。
- Tool execution started / completed / failed。
- Observation accepted / rejected。
- Report assembly started / completed / failed。
- Timeout。
- Rate limit。
- Termination。
- Research finished。

只有实际存在的执行边界才可以生成对应事件。

不要求每次运行都包含上述全部事件。

如果已有 Workflow 无法提供某个边界的精确事件，不得在运行结束后虚构该事件。

允许将真实事件按实际工具类型分组，例如：

- Market Data。
- Technical Analysis。
- Fundamentals。
- Valuation。
- Risk。
- Reporting。

但分组仅用于展示，不得改变实际执行顺序。

Demo 必须明确标注：

- Scripted execution。
- Synthetic data。
- No autonomous LLM decisions。
- No external requests。

Real Mode 的记录必须明确区分实际模型调用、工具调用和数据请求。

本阶段优先实现运行结束后的真实 Trace 展示，不强制实现实时 Streaming。

如果没有实时事件传输能力，不得宣称支持实时执行监控。

## 6. Tool Call Inspector

为实际执行的工具提供可展开的检查面板。

展示适用字段：

- Tool name。
- Tool call ID。
- Execution sequence。
- Sanitized arguments。
- Execution status。
- Measured duration。
- Validated result summary。
- Observation reference。
- Data source。
- Error category。
- Sanitized error message。

必须区分：

- 工具调用尝试。
- 成功工具调用。
- 失败工具调用。
- 超时工具调用。
- 被拒绝的工具调用。
- 工具成功执行但返回 unavailable。
- Observation 被接受或拒绝。

不要将所有 unavailable 结果都归类为异常。

不要将 Tool Call Count 与底层 Provider Request Count 混为一谈。

如果现有架构没有可靠采集底层 Provider 请求次数，则显示 unavailable，不通过工具调用数量推断。

相同工具多次调用必须分别记录，不得按工具名覆盖之前的调用。

对于超时后仍可能继续执行的同步 Provider 请求：

- 保留已有取消限制。
- 不宣称底层请求已经被强制取消。
- 不允许迟到结果污染已结束的 Trace 或其他 Run。
- 明确区分超时状态与实际底层任务是否停止。

## 7. Evidence Chain

建立真实、可验证的报告指标与 Observation 引用关系。

优先复用现有 Evidence validation、Report schema 和 Observation identifiers。

支持适用的：

- Report field → Evidence reference。
- Evidence reference → Observation。
- Observation → Tool execution。
- Tool execution → Input provenance。

重点覆盖：

- Available Price。
- Historical Return。
- MA。
- RSI。
- MACD。
- Annualized Volatility。
- Max Drawdown。
- Current Drawdown。
- Financial statement metrics。
- Valuation metrics。

只为实际存在的指标及引用建立关联。

不得通过数值相同、工具名称相似或时间接近来猜测 Evidence 引用。

如果无法建立可靠关联：

- 显示 unconfirmed 或 unavailable。
- 说明缺失的关联信息。
- 不生成虚构 ID。
- 不将缺失 Evidence 描述为验证通过。

保持已有报告 Evidence validation 的安全边界。

不允许为了生成 Trace 而绕过验证流程。

## 8. Financial Input Provenance

P4-B2.1 已确认：

- Historical Return 与 Chart 使用 6mo。
- MA 使用 3mo。
- RSI 与 MACD 使用 6mo。
- Volatility 与 Drawdown 使用 1y。
- 报告最大回撤与图表最大回撤差异来自不同窗口，而非公式错误。
- 普通运行中的标量工具未完整保存输入 bars，因此无法独立确认实际日期、输入指纹和快照一致性。

本阶段需要优先补足标量金融工具的实际输入 provenance。

### 8.1 记录字段

对于实际使用历史价格序列的金融工具，在不增加 Provider 请求的前提下，尽可能记录：

- ticker。
- provider / source。
- requested period。
- actual observed start。
- actual observed end。
- number of bars。
- frequency。
- currency。
- adjustment basis。
- volume unit。
- input fingerprint。
- fingerprint algorithm/version。
- retrieved_at（仅当真实可获得）。
- calculation name。
- calculation parameters。
- actual input field or fields。
- associated observation/tool call reference。

缺失字段保持 unknown 或 unavailable。

### 8.2 Fingerprint

优先复用 P4-B2.1 已有规范化历史指纹机制。

必须区分：

- 完整 OHLCV snapshot fingerprint。
- 实际 Close 输入序列 fingerprint。
- 其他计算输入 fingerprint。

不同 fingerprint scope 不得直接比较并声称一致。

确保：

- 同一规范化输入生成相同 fingerprint。
- 修改实际输入后 fingerprint 改变。
- 不同 ticker、窗口及输入范围可以被识别。
- 不混合不同来源或不同运行。
- 不因 UI 范围裁剪改变完整历史指纹。
- 不因记录 provenance 再次请求 Provider。

如果现有指纹机制无法直接复用，明确记录新旧算法及适用范围，不得静默改变已有指纹语义。

### 8.3 存储边界

不要求在每个标量工具中复制完整 OHLCV 数据。

优先保存最小必要 metadata、实际输入 fingerprint 和可靠引用。

如果没有保留完整输入，不得宣称可以完整重放或独立重新计算所有历史工具结果。

Fingerprint 只能用于数据标识及一致性比较，不等于数据真实性证明。

### 8.4 与 P4-B2.1 的兼容性

继续保留报告与图表的独立窗口。

例如：

- Report Max Drawdown：1y。
- Chart Drawdown：6mo。

不得为了统一数据来源而强制所有工具使用相同窗口。

如果新增 provenance 使实际输入一致性能够被可靠确认，则更新对应展示。

如果只能确认部分信息，继续保留 unconfirmed。

不得通过一次 Mock 审计结果推断所有 Real Provider 快照一致。

## 9. Run Summary

在 Agent Execution 页面顶部显示真实运行摘要。

建议包括：

- Agent Status。
- Report Status。
- Total Tool Attempts。
- Successful Tools。
- Failed / Timed-out Tools。
- Unavailable Results。
- Accepted Observations。
- Rejected Observations。
- Measured Run Duration。
- Termination Reason。

根据现有数据模型选择实际可支持的指标。

注意：

- Tool Success 不等于 Observation Accepted。
- Agent Finished 不等于 Report Complete。
- Tool Timeout 不等于底层请求已经停止。
- 缺失信息显示 N/A。
- 统计分类及计算定义必须清楚。
- 不展示没有实际记录的 token usage 或费用估算。

如果模型 API 返回可靠 usage metadata，可以安全展示实际记录；否则本阶段不要求支持 Token Usage。

## 10. Failure Observability

复用已有异常类型与安全错误处理。

覆盖适用情况：

- Missing credential。
- Invalid ticker。
- Unsupported market。
- Provider rate limit。
- Provider timeout。
- LLM timeout。
- Tool execution failure。
- Invalid observation。
- Missing financial data。
- Step limit。
- Run timeout。
- Partial report。
- No-data result。

预执行配置阻断应明确标为 preflight blocked，而不是伪造已启动的 Agent Run。

失败运行应尽可能保留已安全采集的事件及有效观测。

不能因为最终报告失败而删除真实执行历史。

不暴露原始 traceback、敏感路径、凭据、请求头或未经脱敏的异常内容。

保持现有故障注入和 safe termination 语义。

本阶段不解决 END timeout checkpoint unsupported，也不修改既有 Benchmark 可靠性评分。

## 11. UI Integration

保持 P4-B1 深色设计系统与 P4-B2 图表布局。

现有六个分区：

- Overview。
- Market。
- Technical。
- Financials & Valuation。
- Risk。
- Sources & Evidence。

新增第七个分区：

- Agent Execution。

Agent Execution 建议布局：

1. Run Summary。
2. Execution Timeline。
3. Tool Call Inspector。
4. Failure / Termination Summary。

Sources & Evidence 增强：

1. Report Metric Evidence。
2. Observation Reference。
3. Input Provenance。
4. Historical Snapshot Fingerprint。
5. Report vs Chart Calculation Basis。
6. Unknown / Unconfirmed Information。

优先使用 Streamlit 原生组件及现有可复用组件。

可以增加必要的本地 CSS，但不得加载外部字体、脚本或 CDN。

UI 文本保持英文。

所有动态 HTML 文本必须安全转义。

工具参数和结果默认展示简洁摘要，可通过 expander 查看经过脱敏且长度受限的结构化详情。

不要直接展示完整大型 Provider payload。

不需要新增复杂的 DAG 可视化或 Mermaid 执行图。

如果展示执行关系图，必须由实际记录生成，不能使用固定图形冒充真实运行。

## 12. Session State & Trace Isolation

Trace 必须绑定当前：

- run_id。
- ticker。
- mode。
- provider。
- research result。

要求：

- 普通 rerun 不重新执行 Agent。
- 切换标签页不产生新请求。
- 展开 Tool Inspector 不产生新请求。
- 修改图表范围不产生新请求。
- 切换 ticker、mode、provider 后清除旧结果和 Trace。
- 开始新研究时清除旧 Trace。
- 失败的新研究不得展示旧成功 Trace。
- 不同用户 Session 不共享运行记录。
- 不允许全局可变 Trace Collector 导致跨 Run 污染。
- 不使用跨用户缓存保存敏感执行信息。

设置合理的 Trace 事件数量、文本长度和 payload 大小边界。

如果发生截断，必须明确显示记录不完整。

不得静默截断后仍宣称 Trace 完整。

本阶段默认只需要当前运行的内存记录，不要求持久化数据库或历史研究管理。

## 13. Security & Redaction

在 Trace 进入 UI 或可序列化结构前执行必要的脱敏和字段限制。

重点检查：

- API Key。
- Bearer token。
- Authorization header。
- Cookie。
- Password。
- Secret。
- Environment variables。
- Provider credential。
- 带凭据的 URL。
- 原始异常字符串。
- 未经验证的 HTML。
- 模型原始请求及响应。

禁止记录或展示隐藏 Chain-of-Thought。

可以展示公开的结构化 Tool Call、实际工具参数、结果摘要、执行状态及验证信息。

不得为了 Observability 保存完整模型内部推理或未经限制的 Prompt。

不要仅依赖 UI 最后一步的字符串替换作为安全措施。

优先采用允许字段列表、结构化安全摘要及必要的防御性脱敏。

Trace 不应改变 Agent 原有错误处理、终止行为或金融报告结果。

如果 Trace 采集自身发生异常，应安全降级并明确记录可观测性不完整，不能让无关的展示故障导致业务报告失败。

## 14. 建议模块组织

根据实际架构选择最小、清晰的模块组织。

可以考虑：

- 核心 trace schema / collector 模块。
- 核心 input provenance 模块。
- app/ui/trace_adapter.py。
- app/ui/trace_ui.py。
- app/ui/evidence_ui.py。

上述路径仅为建议，不要求全部新增。

优先扩展已有模块，避免重复抽象。

核心 Agent 与 Streamlit UI 保持解耦。

核心 Trace 不得依赖 Streamlit 或 Plotly。

保持 CLI、Evaluation、旧 Gradio 入口及非 UI 安装方式的兼容性。

如新增可选字段，检查旧数据结构和已有序列化行为。

不要无必要地修改报告 Schema 或引入破坏性 API 变更。

## 15. 测试要求

增加有实际价值的测试，不追求无意义的测试数量。

### 15.1 Trace Model & Collector

覆盖：

- Run identity。
- Event ordering。
- Actual timestamps。
- Duration measurement。
- Multiple calls to the same tool。
- Success / failure / unavailable。
- Partial execution。
- Missing metadata。
- Trace truncation。
- Run isolation。
- Late result isolation。
- Trace failure safe degradation。

时间相关测试尽可能使用可控时钟，不引入新的不稳定 sleep-based 断言。

### 15.2 Tool Execution

覆盖：

- 成功工具调用。
- 工具失败。
- 限流。
- 超时。
- 无数据。
- Observation validation failure。
- Tool call 与 Observation 的可靠关联。
- 重复工具调用不会覆盖记录。

### 15.3 Input Provenance

覆盖：

- 实际输入 fingerprint。
- 同输入稳定性。
- 不同输入区分。
- 实际日期范围。
- 不同请求窗口。
- 缺失币种、复权及成交量单位。
- Close fingerprint 与 OHLCV fingerprint 的区分。
- 不增加 Provider 请求。
- 不修改金融计算结果。
- P4-B2.1 口径一致性回归。

### 15.4 Security

覆盖：

- API Key redaction。
- Authorization header redaction。
- Nested sensitive fields。
- 带凭据 URL。
- 不安全异常字符串。
- HTML escaping。
- Payload size limits。
- 不泄露隐藏模型推理。
- 跨 Run / Session 数据隔离。

### 15.5 Streamlit AppTest

覆盖：

- 默认空状态。
- Agent Execution 分区。
- Demo Run Summary。
- Actual Timeline。
- Tool Inspector。
- Evidence references。
- Partial report。
- Failure state。
- Missing credential preflight。
- 切换 ticker / mode / provider 清除旧 Trace。
- 普通 rerun 不重新执行。
- 图表范围切换不增加请求。

### 15.6 Regression

必须保留：

- Agent Workflow 测试。
- Provider 测试。
- Financial calculation 测试。
- Evidence validation 测试。
- Reporting 测试。
- Timeout 与 rate limit 测试。
- P4-A/B1/B2/B2.1 UI 测试。
- Evaluation 与 Benchmark 测试。

当前完整测试基线为 654 passed。

## 16. 完整验证

使用实际项目虚拟环境。

执行：

1. 新增 Trace 测试。
2. 新增 Provenance 测试。
3. Agent / Tool / Provider 定向回归。
4. Evidence / Reporting 定向回归。
5. Streamlit AppTest。
6. 完整 pytest。
7. P2 Benchmark。
8. compileall。
9. git diff --check。
10. Streamlit 本地启动及 HTTP 健康检查。

建议命令：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py \
  --suite benchmark \
  --output-dir /tmp/stockmind-p4b3-benchmark

PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b3-pycache \
  .venv/bin/python -m compileall -q app tests web

git diff --check
```

P2 Benchmark 已知基线：

- P2-A：Task Completion 12/12。
- Grounding 12/12。
- Tool Selection Macro Precision / Recall / F1 = 1.0。
- P2-B：11 pass / 0 fail / 1 unsupported。
- Safe Termination：10/10。
- Recovery：7/8。
- Safety Violations：0。

对于 Benchmark 间歇超时：

- 如实保留所有失败记录。
- 检查是否与本阶段新增 Trace 开销相关。
- 必要时进行有限的定向复查和干净基线对照。
- 不修改超时预算。
- 不修改评分标准。
- 不无限重跑。
- 不宣称未确认的根因已经解决。

本阶段不承担独立的 Benchmark Stability Audit。

## 17. 实际 Demo Trace 验收

运行一次完整 AAPL Demo。

从实际运行中输出：

- Run ID。
- Agent Status。
- Report Status。
- Actual Tool Call Count。
- Actual Observation Count。
- Actual Trace Event Count。
- Measured Run Duration。
- Actual Termination Reason。
- Successful / Failed / Unavailable 分类。
- 实际工具执行顺序。
- RSI、MACD、MA、Volatility、Drawdown 的输入 provenance。
- Report Evidence 与 Observation 的实际关联。

不得使用设计示意图中的示例数量或耗时作为实际结果。

验证 Trace 中的事件、计数和引用可以与本次运行实际记录对照。

如果某项无法获得，明确标为 unavailable。

## 18. 文档同步

必须同步更新以下五份文档：

- README.md。
- README.zh-CN.md。
- docs/engineering-notes.md。
- docs/engineering-notes.zh-CN.md。
- docs/codex-log.md。

中英文文档保持一致。

README 应准确介绍：

- Agent Execution Workspace。
- Execution Timeline。
- Tool Call Inspector。
- Evidence Chain。
- Input Provenance。
- Failure Observability。
- Demo 与 Real 的区别。
- 安装及使用方式。
- 实际限制。

Engineering Notes 应记录：

- 现有 Trace 能力审计。
- 架构设计。
- 实际事件采集边界。
- Trace 生命周期。
- 计时定义。
- 状态分类。
- Evidence 关联方式。
- Fingerprint scope。
- 脱敏策略。
- Session isolation。
- 性能与存储边界。
- 实际测试结果。
- 已知限制。

docs/codex-log.md 必须保留全部历史内容，并追加：

- 本次完整原始 Prompt。
- 实际执行过程。
- 设计决策。
- 修改文件。
- 测试命令。
- 所有实际失败。
- 修复记录。
- 最终结果。
- 已知限制。

不得删除、压缩或覆盖历史日志。

不得夸大未实现、未测试或未人工验收的功能。

## 19. 实际仓库同步

所有有效修改必须保留在：

`/Users/luyanran/Downloads/StockMind-AaLu`

如果受写入权限限制使用临时目录：

- 从实际已确认的基线创建安全工作副本。
- 保留用户已有修改。
- 不覆盖无关文件。
- 完成后逐文件同步。
- 核对实际仓库内容。
- 在实际仓库完成最终验证。

如果开发过程中发生额度中断，后续恢复时必须优先复用已经完成的修改，不得无理由重新开始。

最终执行：

```bash
git status --short
git diff --stat
git diff --check
git log -1 --oneline
```

不自动暂存、commit、push、tag 或 release。

## 20. 人工验收

如果具有真实浏览器能力，可以执行本地视觉和交互检查。

如果没有浏览器能力，明确说明，不得声称完成浏览器视觉验收。

提供实际启动命令：

```bash
cd /Users/luyanran/Downloads/StockMind-AaLu
.venv/bin/python -m pip install -e ".[ui]"
.venv/bin/python -m streamlit run app/ui/streamlit_app.py
```

人工验收重点：

- AAPL Demo 正常运行。
- Agent Execution 页面正常显示。
- Timeline 与实际工具调用对应。
- Run Summary 数值正确。
- Tool Inspector 可以展开。
- Observation 引用真实有效。
- Sources & Evidence 显示新增 provenance。
- 1y 与 6mo 指标口径保持明确。
- Partial report 与 Agent finished 状态正确区分。
- 切换 ticker / mode / provider 清除旧 Trace。
- 无 Key Real Mode 继续阻断。
- 不触发真实金融 API 或付费 LLM。
- 深色主题及窄屏布局保持可用。

## 21. 最终交付格式

按照以下结构输出：

A. Implementation Status

B. Existing Observability Audit

C. Changed Files

D. Trace Architecture

E. Actual Execution Timeline

F. Tool Call Inspector

G. Evidence Chain

H. Financial Input Provenance

I. Failure & Termination Observability

J. Security & Session Isolation

K. Actual AAPL Demo Trace Results

L. Testing Results

M. Benchmark Results

N. Documentation

O. Known Limitations

P. Manual Review Instructions

Q. Final Git Status

必须明确区分：

- 已实现。
- 已实际测试。
- 已人工验收。
- 尚未实现。
- 尚未验证。
- 不支持。

如果部分功能无法可靠实现，说明具体阻碍和剩余工作，不得伪造结果或宣称全部完成。

本阶段不调用真实金融 API 或付费 LLM。

不自动 commit、push、tag 或 release。

完成后等待人工 Review。

### 审计、决策与执行摘要

实际仓库 Downloads，main / e9c8574，工作区干净；P4-B2/B2.1 已提交。
Documents 路径不存在。创建 `/tmp/stockmind-p4b3-work` 安全副本，记录全部 113 个
基线文件哈希；不触碰 Git 暂存区、真实 .env、用户数据或外部金融服务。

复用 TraceCollector，详细有界模式仅由 Streamlit 显式启用，保持 Evaluation/旧入口
事件语义。新增实际模型/工具开始、观测存储/组装器选择、报告开始/失败及取消/终止事件；
ID 在执行边界分配，支持同名工具和重试分别关联。冻结单调时钟耗时，拒绝跨 Run/关闭后
迟到写入。API Key/headers/隐藏推理等通过允许列表及结构化摘要在详细采集边界隔离。
没有把模型内容写入新 Trace。Provider 请求数不推测，保持 N/A。

Assembler 可选审计记录实际字段赋值与观测引用，metadata 中附加关联；报告 Schema、
金融公式和控制流语义不变。五个历史工具从已取得数据附加 provenance，MA 指纹取实际
最后 20 个 Close，其余指标取完整输入；保留 1y 与 6mo 独立窗口。不额外请求 Provider。
P4-B2.1 哈希机制移至无 UI 依赖的核心模块，字节语义不变，明确三个 scope 和算法版本。
证据链缺失、来源未知、trace 截断时不凭数值推测。第七分区为运行后查看，不宣称流式。

临时工作区真实执行记录：
- 核心首轮 143 passed（1.05 秒）。
- UI 首轮 3 failed / 112 passed（12.76 秒）：两项旧六分区/旧缺失 provenance 文案
  断言和一项旧 MA 窗口断言。按新第七分区与实际指纹链接更新，保留未知链接不得确认、
  1y/6mo 不强行一致等安全断言。
- 新 Trace 首轮 24 passed（1.12 秒）。
- provenance+旧 UI 132 passed（13.69 秒）；Trace+新 UI 34 passed（4.94 秒）。
- 综合定向 1 failed / 167 passed（17.32 秒）：新增默认/详细模式逐字节对比测试未固定
  Mock 新闻发布时间；报告/状态一致，工具 JSON 的新闻时间不同。仅补齐测试的
  Provider datetime 固定时钟，不改变实现；定向复查 1 passed。
- 后续 Trace+timeout 回归 43 passed（1.40 秒）。最终实际仓库完整验证结果见下方追加。

没有删除或跳过旧测试，没有修改 Benchmark 预算/评分；原有间歇超时记录保留，未声称
根因已解决。五份文档同步，原始 Prompt 只追加一次，历史日志完整保留。


## 2026-12-18 · P4-B3 恢复与最终验收

### 用户完整恢复 Prompt

# StockMind P4-B3 — Interrupted Development Recovery & Final Acceptance

继续此前因 Codex usage limit 中断的 P4-B3 — Agent Observability & Evidence Chain 开发任务。



本次任务是恢复已有工作、完成实际仓库同步和最终验收，不是重新实现 P4-B3。

## 1. 已知中断状态

实际仓库：



`/Users/luyanran/Downloads/StockMind-AaLu`



中断前确认：

- HEAD：`e9c8574`。
- P4-B2 与 P4-B2.1 已合并提交。
- 实际仓库当时保持干净。
- P4-B3 实现及测试修改保存在临时工作副本。
- 正在核对同步补丁，尚未完成实际仓库同步。

此前已报告：

- 扩展现有 TraceCollector。
- 在实际调用边界采集事件。
- 建立工具执行与 Observation 关联。
- 为历史计算工具增加实际输入 provenance 和 fingerprint。
- 报告组装器记录实际采用的观测引用。
- 新增 Agent Execution 第七分区。
- 完成 Trace 安全、脱敏、取消、迟到结果及会话隔离相关测试。

此前实际 AAPL Demo：

- 15 次工具调用。
- 15 条 observations。
- 74 个 trace events。
- DCF unavailable。
- Agent status：finished。
- Report status：partial。

以上仅为此前运行记录，不得作为本次最终验证的替代。



此前测试记录：

- 核心回归：143 passed。
- Trace 回归：24 passed。
- 首轮 UI 回归：112 passed、3 failed。
- Input Provenance 与 UI 回归：132 passed。
- Trace 与新增页面测试：34 passed。
- Trace 不改变报告与工具结果的测试，在固定 Mock 新闻发布时间后通过。

完整保留此前失败、修复及验证记录。

## 2. 恢复已有工作

首先检查实际仓库：
```lua
cd /Users/luyanran/Downloads/StockMind-AaLu
git status --short
git log -5 --oneline
git diff --stat
git diff --check
```

根据原有会话记录及本地临时目录，找到此前 P4-B3 工作副本、同步补丁及文档草稿。



确认：

- 工作副本的实际路径。
- 基线 commit。
- 已修改及新增文件。
- 已完成的实现。
- 已完成的测试。
- 尚未完成的工作。
- 实际仓库是否出现新的用户修改。

不得假定临时目录名称。



不得重新创建整个 P4-B3 实现。



不得覆盖用户修改。



不得使用 git reset --hard、git clean 或其他破坏性操作。



如果临时工作副本不存在，先报告具体情况，不得直接重新开发。

## 3. 核对已有实现

继续遵循原始 P4-B3 Prompt 的全部要求。



重点检查：

- Trace 事件来自真实执行边界。
- 实际工具调用与 Observation 的可靠关联。
- 工具调用次数与 Provider 请求次数明确区分。
- Run status 与 Report status 独立。
- 历史计算输入 provenance 来自实际取得的数据。
- Fingerprint scope 明确。
- Report Evidence 不通过数值相等或工具名称猜测关联。
- 不增加 Provider 请求。
- 不改变金融公式、工具窗口或报告语义。
- Trace failure 安全降级。
- 超时、取消及迟到结果隔离。
- 凭据脱敏及 payload 限制。
- 不记录隐藏 Chain-of-Thought。
- Demo Scripted Model 不被描述为自主 LLM。
- Session State 不发生跨 Run 或跨用户污染。
- 原有 CLI、Evaluation、Gradio 与 Streamlit 兼容。

如发现真实缺陷，进行最小必要修复并补充回归测试。



不扩大开发范围。

## 4. 同步实际仓库

将已完成的有效修改安全同步至：



`/Users/luyanran/Downloads/StockMind-AaLu`



同步前核对基线和实际仓库差异。



同步后逐文件核对，确认新增文件、修改文件和文档均已进入实际仓库。



所有最终测试必须在实际仓库执行，而非仅在临时工作副本执行。

## 5. 最终验证

使用实际仓库的 `.venv`。



执行：

1. Trace 定向测试。
2. Input Provenance 定向测试。
3. Agent、Workflow、Tool、Provider 回归。
4. Evidence 与 Reporting 回归。
5. Streamlit AppTest。
6. 完整 pytest。
7. P2 Benchmark。
8. compileall。
9. git diff --check。
10. Streamlit 本地启动及 HTTP 健康检查。

主要命令：
```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider

PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py \
  --suite benchmark \
  --output-dir /tmp/stockmind-p4b3-benchmark

PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b3-pycache \
  .venv/bin/python -m compileall -q app tests web

git diff --check
```

原有完整测试基线为 654 passed。



Benchmark 基线：

- P2-A Task Completion：12/12。
- Grounding：12/12。
- Macro Precision / Recall / F1：1.0。
- P2-B：11 pass、0 fail、1 unsupported。
- Safe Termination：10/10。
- Recovery：7/8。
- Safety Violations：0。

如果出现间歇超时，保留首次失败记录，进行有限定向复查及必要的基线对照。



特别检查新增 Trace 采集是否引入额外超时风险。



不得调整 timeout budget、Evaluation 评分或弱化断言。



不得无限重跑以获得全绿结果。

## 6. 实际 AAPL Demo 验收

在实际仓库重新执行完整离线 AAPL Demo。



输出真实：

- Run ID。
- Agent Status。
- Report Status。
- Tool Attempts。
- Tool Success / Failure / Unavailable。
- Observation Count。
- Trace Event Count。
- Measured Run Duration。
- Termination Reason。
- 实际工具执行顺序。
- 实际 Evidence references。
- MA、RSI、MACD、Volatility、Drawdown 的输入 provenance。
- 报告与图表的 1y / 6mo 计算口径。

不得直接复制此前 15 tools、15 observations、74 events 作为本次结果。



缺失信息保持 unavailable。



不调用真实金融 API 或付费 LLM。

## 7. 文档最终同步

必须完成以下五份文档：

- README.md
- README.zh-CN.md
- docs/engineering-notes.md
- docs/engineering-notes.zh-CN.md
- docs/codex-log.md

优先复用此前已完成的文档草稿。



中英文文档保持一致。



docs/codex-log.md 必须完整保留历史，并追加：

- 完整原始 P4-B3 Prompt。
- 本次恢复 Prompt。
- 中断前实际开发过程。
- 恢复过程。
- 实际修改文件。
- 架构与设计决策。
- 测试命令及结果。
- 全部实际失败和修复记录。
- 最终 Demo Trace 结果。
- 已知限制。

如果原始 Prompt 已完整记录，不重复追加。



不得删除、覆盖或压缩历史日志。



不得虚构测试结果或人工验收结果。

## 8. 人工验收准备

提供实际 Streamlit 启动命令。



检查：

- Agent Execution 第七分区。
- Run Summary。
- Actual Execution Timeline。
- Tool Call Inspector。
- Evidence Chain。
- Financial Input Provenance。
- Partial Report 与 Agent Finished 状态区分。
- 旧图表及 Trace 清理。
- 无 Key Real Mode 阻断。
- 原有金融图表和报告功能。

如果没有真实浏览器能力，明确标记浏览器人工验收尚未完成。



HTTP 200 与 AppTest 不等同于视觉验收。

## 9. 最终交付

按照原始 P4-B3 Prompt 的 A–Q 结构完整输出最终报告。



特别说明：

- 中断前修改是否完整保留。
- 实际仓库同步是否完成。
- 最终完整 pytest 结果。
- Benchmark 结果。
- 实际 Demo Trace 结果。
- 新增 Trace 的安全与性能限制。
- 五份文档同步状态。
- 尚未完成的人工验收。

最后执行：
```lua
git status --short
git diff --stat
git diff --check
git log -1 --oneline
```

不自动暂存、commit、push、tag 或 release。



不进入 P4-C、P5 或真实 LLM E2E。



完成后等待用户人工 Review。


### 恢复过程与最小修复

开始时实际仓库仍为 `main / e9c8574396cd687c0bac052d789daa89be4c3634`，
`git status --short`、`git diff --stat`、`git diff --check` 均无输出。未发现新的用户修改。
`/tmp/stockmind-p4b3-work` 只剩 `.venv` 符号链接；原补丁、基线清单、文档草稿及测试
日志已不在原路径。没有据此推测删除原因，也没有重新设计或重新编写 P4-B3。

已先向用户说明现场缺失。只读检查临时目录、实际仓库、常见本地副本位置、Git stash
和 worktree 后，找到本会话 2026-12-03 的公开工具调用记录。提取 25 条原工具输入，
逐项检查其中 30 个文件写入/修改块，基于同一 HEAD 的 113 个文件恢复既有实现。
没有重放历史测试或服务启动；历史结果仍明确作为历史记录。恢复补丁为 173,523 字节，
与中断前记录一致，涉及同样 26 个文件。`git apply --check` 通过后同步实际仓库，
逐文件比较与恢复副本相同，未涉及的基线文件哈希未变。原 Codex 日志 280,401 字节
前缀完整保留；原始 P4-B3 Prompt 已恢复至上一条记录，本条只追加恢复 Prompt。

实际仓库首轮定向回归 543 passed（27.30 秒）。复核发现两项局限于新 Trace/展示的缺陷：

1. 工具执行器已记录失败，结果收集分支又错误新增 `tool_rejected`；该分支使用了
   请求循环结束后的 request_id，可能关联最后一个请求。新增混合成功/失败回归先
   得到 1 failed（0.48 秒）：两次实际调用产生三条 Inspector 记录。仅移除重复事件，
   保留执行器失败记录、原错误处理和真正的请求拒绝事件；加强既有六类错误测试的
   记录数量/分类断言。修复后定向 544 passed（20.62 秒），完整 709 passed（39.69 秒）。
2. 补充工具字段（例如未进入报告 Schema 的 MA）中的 NaN 被安全序列化为 null，
   但证据行仍可能标为 linked。用现有离线路径确认后，新增 NaN、Inf、布尔、非数值
   四种回归：修复前 4 failed / 31 deselected（0.61 秒）。在 Trace Adapter 复用
   `finite_number()`，非有限或非数值保持 null / unconfirmed，真实 observation 引用
   仍保留供审计。正常缺失值保持 unavailable。没有修改计算公式、报告内容或验证标准。

最终新增测试集合 59 passed（6.60 秒）；最终完整 pytest 713 passed（41.03 秒），
0 failed、0 skipped。以上执行均在实际仓库使用现有 `.venv`；没有删除、跳过或弱化
旧测试。下面继续记录实际 Benchmark、AAPL Demo、健康检查及最终文件核对。

### 实际修改文件

- `README.md`（修改）
- `README.zh-CN.md`（修改）
- `app/agents/react_agent.py`（修改）
- `app/graph/workflow.py`（修改）
- `app/observability/safety.py`（新增）
- `app/observability/tracing.py`（修改）
- `app/reporting/assembler.py`（修改）
- `app/tools/base.py`（修改）
- `app/tools/provenance.py`（新增）
- `app/tools/technical.py`（修改）
- `app/ui/adapter.py`（修改）
- `app/ui/chart_data.py`（修改）
- `app/ui/chart_ui.py`（修改）
- `app/ui/consistency.py`（修改）
- `app/ui/streamlit_app.py`（修改）
- `app/ui/trace_adapter.py`（新增）
- `app/ui/trace_ui.py`（新增）
- `docs/codex-log.md`（修改）
- `docs/engineering-notes.md`（修改）
- `docs/engineering-notes.zh-CN.md`（修改）
- `tests/test_chart_consistency.py`（修改）
- `tests/test_input_provenance.py`（新增）
- `tests/test_observability.py`（新增）
- `tests/test_streamlit_charts.py`（修改）
- `tests/test_streamlit_trace.py`（新增）
- `tests/test_streamlit_ui.py`（修改）

共 26 个文件（19 个已有文件、7 个新增文件），不含本地临时验收产物。
README 两种语言介绍第七分区及边界；Engineering Notes 两种语言记录事件、引用、
指纹范围、安全和验证；本日志保留此前历史及本阶段两个完整 Prompt。

### 实际命令与结果

下面均在 `/Users/luyanran/Downloads/StockMind-AaLu` 执行，工作区源码与恢复副本核对。
复用已有 Python 3.12.8 / pytest 9.2.0 / Streamlit 1.67.0 / Plotly 6.9.0，未安装依赖。

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py tests/test_input_provenance.py tests/test_streamlit_trace.py tests/test_workflow.py tests/test_finalize.py tests/test_phase3.py tests/test_reliability_hardening.py tests/test_tools.py tests/test_phase2_tools.py tests/test_provider_compatibility.py tests/test_akshare_provider.py tests/test_analysis.py tests/test_valuation_integrity.py tests/test_report_schema.py tests/test_ui_adapter.py tests/test_streamlit_ui.py tests/test_streamlit_charts.py tests/test_chart_consistency.py tests/test_chart_data.py tests/test_charts.py tests/test_ui_presentation.py -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py::test_failed_execution_is_not_duplicated_as_another_request_rejection -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py -k invalid_supplementary -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py tests/test_input_provenance.py tests/test_streamlit_trace.py -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest -v -p no:cacheprovider
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python examples/evaluate.py --suite benchmark --output-dir /tmp/stockmind-p4b3-benchmark
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python /tmp/stockmind-p4b3-run-demo.py
PYTHONPYCACHEPREFIX=/tmp/stockmind-p4b3-pycache .venv/bin/python -m compileall -q app tests web
git diff --check
```

对应 pytest 的失败/修复/最终结果已在上方按真实时间顺序记录。最终 Trace 35、
Input Provenance 18、Trace AppTest 6，共 59 个新增测试通过；完整集 713 passed，
0 failed、0 skipped。完整两轮分别保留于 `/tmp/stockmind-p4b3-final-pytest.log` 和
`/tmp/stockmind-p4b3-final-pytest-fixed.log`；两次修复前失败分别保留于
`/tmp/stockmind-p4b3-recovery-regression-red.log` 与
`/tmp/stockmind-p4b3-evidence-regression-red.log`。临时记录可能被系统或用户清理，
本日志中的执行摘要不依赖这些文件长期存在。

Benchmark 首次且仅一次执行：`completed_with_unsupported`。P2-A 完成 12/12、
grounding 12/12、macro precision/recall/F1 均 1.0；P2-B 为 11 pass、0 fail、
1 unsupported，安全终止 10/10=100%、恢复 7/8=87.5%、Safety Violations 0。
Unsupported END checkpoint 恢复继续计入恢复率分母，本次没有意外间歇失败，不进行
额外重跑，也不宣称此前根因已解决。详细采集仅 UI 启用，Evaluation 保留旧事件模式；
因此本次 Benchmark 不能当作详细 Trace 的负载性能保证。JSON 与 Markdown：
`/tmp/stockmind-p4b3-benchmark/evaluation-results.json`、
`/tmp/stockmind-p4b3-benchmark/evaluation-report.md`，不提交 Git。

compileall 退出码 0；git diff --check 无空白错误。健康检查命令：

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m streamlit run app/ui/streamlit_app.py --server.address 127.0.0.1 --server.port 8511 --server.headless true --browser.gatherUsageStats false
curl --fail --silent --show-error --output /tmp/stockmind-p4b3-health.txt --write-out 'health_http=%{http_code}\n' http://127.0.0.1:8511/_stcore/health --next --fail --silent --show-error --output /tmp/stockmind-p4b3-index.html --write-out 'index_http=%{http_code}\n' http://127.0.0.1:8511/
```

第一次启动因沙箱端口绑定权限 `PermissionError` 退出；按权限机制获准后，同一命令
成功启动。健康检查 200 / `ok`，首页 200。只停止本次创建的服务，没有关闭用户已有
服务。没有浏览器交互工具，HTTP 与 AppTest 不代表视觉、窄屏或人工交互验收完成。

### 本次实际 AAPL Demo

在实际仓库运行原 UI Adapter + Scripted Model + Mock Provider + LangGraph；临时验收
脚本禁用真实模型/Provider 工厂与 socket 连接，并将 Trace 引用与真实 State 对照。
以下是本次新运行，不复制中断前数据；结果文件位于 `/tmp/stockmind-p4b3-demo/`：
`trace.json`、`summary.json`、`report.json`、`report.md`。临时产物未提交。

```json
{
  "run_id": "9f7e5ed483a3",
  "agent_status": "finished",
  "report_status": "partial",
  "duration_ms": 37.34883316792548,
  "termination_reason": "finished",
  "counts": {
    "tool_attempts": 15,
    "successful_tools": 15,
    "failed_tools": 0,
    "timed_out_tools": 0,
    "rejected_requests": 0,
    "skipped_requests": 0,
    "unavailable_results": 1,
    "observation_count": 15,
    "selected_observations": 15,
    "rejected_observations": 0,
    "model_invocations": 5,
    "provider_requests": null,
    "trace_events": 74
  },
  "incomplete": false,
  "evidence_checks": {
    "report_schema": true,
    "ticker_matches_request": true,
    "finite_numbers": true,
    "metrics_match_observations": true,
    "content_matches_assembler": true
  }
}
```

实际工具请求开始顺序（并发完成顺序另在 Trace 中记录）：

1. `get_historical_prices`
2. `search_company_news`
3. `get_stock_price`
4. `get_income_statement`
5. `get_cash_flow`
6. `get_balance_sheet`
7. `calculate_pe`
8. `calculate_ev_ebitda`
9. `calculate_fcf_yield`
10. `calculate_dcf`
11. `calculate_ma`
12. `calculate_rsi`
13. `calculate_macd`
14. `calculate_volatility`
15. `calculate_drawdown`

五个历史计算工具实际输入 provenance（Mock 合成数据，不是实际市场行情）：

```json
{
  "calculate_ma": {
    "status": "recorded",
    "ticker": "AAPL",
    "source": "mock",
    "requested_period": "3mo",
    "observed_period": "3mo",
    "requested_frequency": "1d",
    "frequency": "1d",
    "observed_start": "2026-09-20",
    "observed_end": "2026-12-18",
    "bar_count": 90,
    "currency": null,
    "adjustment_basis": null,
    "volume_unit": null,
    "retrieved_at": "2026-12-18T11:04:36.174502+00:00",
    "fingerprint_algorithm": "stockmind-history-v1",
    "snapshot_scope": "ordered-date-OHLCV",
    "snapshot_sha256": "decc03780238651f4885da826b17733d47f7645edc099dc079e43e8d23dd7e78",
    "history_close_scope": "ordered-date-close-full-history",
    "history_close_sha256": "b4abd6323f258e4166d2c306d6b6c50ff7ec70a132b6cbcd3fc89c59af827768",
    "input_scope": "ordered-date-close-calculation-input",
    "input_sha256": "247d2d9d50feb6516ed08ddb192577feadd24d93766d0a6d08947d14a57c6455",
    "input_start": "2026-11-29",
    "input_end": "2026-12-18",
    "input_count": 20,
    "input_fields": [
      "close"
    ],
    "calculation": "moving_average",
    "parameters": {
      "window": 20
    },
    "input_order": "provider order",
    "bars_retained": false
  },
  "calculate_rsi": {
    "status": "recorded",
    "ticker": "AAPL",
    "source": "mock",
    "requested_period": "6mo",
    "observed_period": "6mo",
    "requested_frequency": "1d",
    "frequency": "1d",
    "observed_start": "2026-06-22",
    "observed_end": "2026-12-18",
    "bar_count": 180,
    "currency": null,
    "adjustment_basis": null,
    "volume_unit": null,
    "retrieved_at": "2026-12-18T11:04:36.176068+00:00",
    "fingerprint_algorithm": "stockmind-history-v1",
    "snapshot_scope": "ordered-date-OHLCV",
    "snapshot_sha256": "1a66e80792fa8259fd5abb55a69fc34ec879d1a734f127acaec9cbb5c8e3dc9a",
    "history_close_scope": "ordered-date-close-full-history",
    "history_close_sha256": "4b274aedc1dc898706427bc2b9ccbb85e3eb5b1a82809b1c77d34d27b1d0d897",
    "input_scope": "ordered-date-close-calculation-input",
    "input_sha256": "4b274aedc1dc898706427bc2b9ccbb85e3eb5b1a82809b1c77d34d27b1d0d897",
    "input_start": "2026-06-22",
    "input_end": "2026-12-18",
    "input_count": 180,
    "input_fields": [
      "close"
    ],
    "calculation": "rsi",
    "parameters": {
      "window": 14,
      "smoothing": "Wilder"
    },
    "input_order": "provider order",
    "bars_retained": false
  },
  "calculate_macd": {
    "status": "recorded",
    "ticker": "AAPL",
    "source": "mock",
    "requested_period": "6mo",
    "observed_period": "6mo",
    "requested_frequency": "1d",
    "frequency": "1d",
    "observed_start": "2026-06-22",
    "observed_end": "2026-12-18",
    "bar_count": 180,
    "currency": null,
    "adjustment_basis": null,
    "volume_unit": null,
    "retrieved_at": "2026-12-18T11:04:36.178201+00:00",
    "fingerprint_algorithm": "stockmind-history-v1",
    "snapshot_scope": "ordered-date-OHLCV",
    "snapshot_sha256": "1a66e80792fa8259fd5abb55a69fc34ec879d1a734f127acaec9cbb5c8e3dc9a",
    "history_close_scope": "ordered-date-close-full-history",
    "history_close_sha256": "4b274aedc1dc898706427bc2b9ccbb85e3eb5b1a82809b1c77d34d27b1d0d897",
    "input_scope": "ordered-date-close-calculation-input",
    "input_sha256": "4b274aedc1dc898706427bc2b9ccbb85e3eb5b1a82809b1c77d34d27b1d0d897",
    "input_start": "2026-06-22",
    "input_end": "2026-12-18",
    "input_count": 180,
    "input_fields": [
      "close"
    ],
    "calculation": "macd",
    "parameters": {
      "fast": 12,
      "slow": 26,
      "signal": 9,
      "initialization": "first-price EMA"
    },
    "input_order": "provider order",
    "bars_retained": false
  },
  "calculate_volatility": {
    "status": "recorded",
    "ticker": "AAPL",
    "source": "mock",
    "requested_period": "1y",
    "observed_period": "1y",
    "requested_frequency": "1d",
    "frequency": "1d",
    "observed_start": "2025-12-19",
    "observed_end": "2026-12-18",
    "bar_count": 365,
    "currency": null,
    "adjustment_basis": null,
    "volume_unit": null,
    "retrieved_at": "2026-12-18T11:04:36.180163+00:00",
    "fingerprint_algorithm": "stockmind-history-v1",
    "snapshot_scope": "ordered-date-OHLCV",
    "snapshot_sha256": "839329448685272bdeb2072311ad513130f7b13f0ba1fc6d1e3ba33aeab2119e",
    "history_close_scope": "ordered-date-close-full-history",
    "history_close_sha256": "209bc7084f26c5bece82e905c536be6c7ee2894d3c08635cddec9befd7dfc32c",
    "input_scope": "ordered-date-close-calculation-input",
    "input_sha256": "209bc7084f26c5bece82e905c536be6c7ee2894d3c08635cddec9befd7dfc32c",
    "input_start": "2025-12-19",
    "input_end": "2026-12-18",
    "input_count": 365,
    "input_fields": [
      "close"
    ],
    "calculation": "annualized_volatility",
    "parameters": {
      "annualization": 252,
      "returns": "simple",
      "ddof": 1
    },
    "input_order": "provider order",
    "bars_retained": false
  },
  "calculate_drawdown": {
    "status": "recorded",
    "ticker": "AAPL",
    "source": "mock",
    "requested_period": "1y",
    "observed_period": "1y",
    "requested_frequency": "1d",
    "frequency": "1d",
    "observed_start": "2025-12-19",
    "observed_end": "2026-12-18",
    "bar_count": 365,
    "currency": null,
    "adjustment_basis": null,
    "volume_unit": null,
    "retrieved_at": "2026-12-18T11:04:36.183209+00:00",
    "fingerprint_algorithm": "stockmind-history-v1",
    "snapshot_scope": "ordered-date-OHLCV",
    "snapshot_sha256": "839329448685272bdeb2072311ad513130f7b13f0ba1fc6d1e3ba33aeab2119e",
    "history_close_scope": "ordered-date-close-full-history",
    "history_close_sha256": "209bc7084f26c5bece82e905c536be6c7ee2894d3c08635cddec9befd7dfc32c",
    "input_scope": "ordered-date-close-calculation-input",
    "input_sha256": "209bc7084f26c5bece82e905c536be6c7ee2894d3c08635cddec9befd7dfc32c",
    "input_start": "2025-12-19",
    "input_end": "2026-12-18",
    "input_count": 365,
    "input_fields": [
      "close"
    ],
    "calculation": "drawdown",
    "parameters": {
      "peak": "running Close maximum"
    },
    "input_order": "provider order",
    "bars_retained": false
  }
}
```

| 报告/观测字段 | 实际 Observation reference | 实际 Execution ID | 状态 |
| --- | --- | --- | --- |
| `key_metrics.price` | `observations[2]:get_stock_price` | `9f7e5ed483a3:step:2:request:0:attempt:1` | linked |
| `key_metrics.change` | `observations[0]:get_historical_prices` | `9f7e5ed483a3:step:1:request:0:attempt:1` | linked |
| `key_metrics.revenue` | `observations[3]:get_income_statement` | `9f7e5ed483a3:step:2:request:1:attempt:1` | linked |
| `key_metrics.net_income` | `observations[3]:get_income_statement` | `9f7e5ed483a3:step:2:request:1:attempt:1` | linked |
| `key_metrics.ebitda` | `observations[3]:get_income_statement` | `9f7e5ed483a3:step:2:request:1:attempt:1` | linked |
| `key_metrics.eps` | `observations[3]:get_income_statement` | `9f7e5ed483a3:step:2:request:1:attempt:1` | linked |
| `key_metrics.free_cash_flow` | `observations[4]:get_cash_flow` | `9f7e5ed483a3:step:2:request:2:attempt:1` | linked |
| `key_metrics.total_debt` | `observations[5]:get_balance_sheet` | `9f7e5ed483a3:step:2:request:3:attempt:1` | linked |
| `key_metrics.cash` | `observations[5]:get_balance_sheet` | `9f7e5ed483a3:step:2:request:3:attempt:1` | linked |
| `key_metrics.pe` | `observations[6]:calculate_pe` | `9f7e5ed483a3:step:3:request:0:attempt:1` | linked |
| `key_metrics.ev_ebitda` | `observations[7]:calculate_ev_ebitda` | `9f7e5ed483a3:step:3:request:1:attempt:1` | linked |
| `key_metrics.fcf_yield` | `observations[8]:calculate_fcf_yield` | `9f7e5ed483a3:step:3:request:2:attempt:1` | linked |
| `key_metrics.rsi` | `observations[11]:calculate_rsi` | `9f7e5ed483a3:step:4:request:1:attempt:1` | linked |
| `key_metrics.annualized_volatility` | `observations[13]:calculate_volatility` | `9f7e5ed483a3:step:4:request:3:attempt:1` | linked |
| `key_metrics.max_drawdown` | `observations[14]:calculate_drawdown` | `9f7e5ed483a3:step:4:request:4:attempt:1` | linked |
| `key_metrics.dcf_intrinsic_value` | `observations[9]:calculate_dcf` | `9f7e5ed483a3:step:3:request:3:attempt:1` | unavailable |
| `tool.calculate_ma.value` | `observations[10]:calculate_ma` | `9f7e5ed483a3:step:4:request:0:attempt:1` | linked |
| `tool.calculate_macd.value.macd` | `observations[12]:calculate_macd` | `9f7e5ed483a3:step:4:request:2:attempt:1` | linked |
| `tool.calculate_macd.value.signal` | `observations[12]:calculate_macd` | `9f7e5ed483a3:step:4:request:2:attempt:1` | linked |
| `tool.calculate_macd.value.histogram` | `observations[12]:calculate_macd` | `9f7e5ed483a3:step:4:request:2:attempt:1` | linked |
| `tool.calculate_drawdown.value.current_drawdown` | `observations[14]:calculate_drawdown` | `9f7e5ed483a3:step:4:request:4:attempt:1` | linked |

DCF unavailable；15 次“成功”指工具正常返回，并非 15 项金融结论全部可用。5 次模型
调用均为 scripted，不是自主 LLM 决策。Provider 请求总数保持 N/A；仅验收脚本额外
记录了六次 Mock history 获取，证据/图表对照没有额外取数。该测量不是性能 benchmark。
报告 1y 最大回撤 29.9275%，图表 6mo 回撤幅度 26.4423%，没有强行统一窗口或公式。
MA 最后 20 个 Close、RSI/MACD 的 180 个 Close 在本次 Demo 与图表输入匹配；价格与
历史收盘的同一时点仍 unconfirmed，货币/复权/成交量单位缺失仍为 unknown。

一条只读诊断命令初次遍历所有 input_provenance 时把财务期间元数据也当成历史元数据，
触发 `KeyError: requested_period`。限定五个历史工具后读保存 JSON 成功，没有更改
业务代码或再次执行研究；上述 Demo 运行本身成功。

### 兼容性、已知限制与后续人工检查

新增 Trace 字段为可选，详细事件由 UI 显式启用，旧 CLI/Gradio/Evaluation 入口保持
旧事件语义；公开工具 JSON 新增 input_provenance。严格拒绝额外字段的外部消费者
可能需要适配。未更改金融公式、Provider、报告 Schema、工具窗口、Evaluation 评分/
预算、依赖或真实 .env。旧可选原始 Trace 日志不在本次新 UI 脱敏模式保护范围内。

哈希与安全摘要有有界 CPU/内存开销，未评估真实 Provider/LLM、长任务或并发负载；
不能用一次离线成功声称历史 Benchmark 间歇超时已解决。没有底层 Provider 请求计数、
Token/费用、实时流式 Trace、持久化/历史运行 UI 或完整标量历史重放。异步取消不保证
已经运行的同步 Provider 请求被强制停止；记录与结果隔离已有测试。END timeout
checkpoint 恢复继续 unsupported。P3-E 与 A 股历史真实验收仍未完成。

人工启动：在实际仓库运行 `.venv/bin/python -m streamlit run app/ui/streamlit_app.py`。
检查 AAPL Demo、第七分区、真实计数/顺序/引用、工具展开与 Sources & Evidence、1y/6mo
口径、Agent finished / report partial、切换 ticker/mode/provider 清理旧图表与 Trace、
普通 rerun/图表范围不重复执行、无 Key Real 阻断及窄屏/深色可读性。
没有进行 commit、push、暂存、tag、release；未进入 P4-C、P5 或真实 LLM E2E。

### 中断前测试命令的恢复记录

以下命令来自 2026-12-03 的公开工具输入，结果见上一次阶段记录；本次没有重新执行这些历史命令来冒充原结果。

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_workflow.py tests/test_finalize.py tests/test_phase3.py tests/test_reliability_hardening.py tests/test_phase2_tools.py tests/test_chart_data.py -v -p no:cacheprovider > /tmp/stockmind-p4b3-core-first.log 2>&1
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_ui_adapter.py tests/test_streamlit_ui.py tests/test_streamlit_charts.py tests/test_chart_consistency.py -v -p no:cacheprovider > /tmp/stockmind-p4b3-ui-first.log 2>&1
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py -v -p no:cacheprovider > /tmp/stockmind-p4b3-trace-first.log 2>&1
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_input_provenance.py tests/test_chart_consistency.py tests/test_ui_adapter.py tests/test_streamlit_ui.py tests/test_streamlit_charts.py -v -p no:cacheprovider > /tmp/stockmind-p4b3-ui-provenance.log 2>&1
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py tests/test_streamlit_trace.py -v -p no:cacheprovider > /tmp/stockmind-p4b3-trace-ui.log 2>&1
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py tests/test_input_provenance.py tests/test_streamlit_trace.py tests/test_ui_adapter.py tests/test_streamlit_ui.py tests/test_streamlit_charts.py tests/test_chart_consistency.py -v -p no:cacheprovider > /tmp/stockmind-p4b3-targeted-final-stage.log 2>&1
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py::test_detail_mode_preserves_report_and_tool_behavior -v -p no:cacheprovider > /tmp/stockmind-p4b3-clock-fix.log 2>&1
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest tests/test_observability.py tests/test_phase3.py -v -p no:cacheprovider > /tmp/stockmind-p4b3-pre-sync.log 2>&1
```
