---
b1_id: B1-20261210T111822Z
phase_state: completed
source_raw: raw-20261210T111822Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1YH8
produced_candidate: C-20261210T111822Z-A
created_at: 2026-12-10
---

# B1_IBM: task-source-scan 缺少 Python 依赖预检

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - `task-source-scan` / `cmd_task_source_scan` / `TASK_SOURCE_SCAN_SCRIPT` → 命中 `docs/system/workspace/scripts/runtime/freely`（cmd_task_source_scan，约 26194 行）、`.freely/run/task-source-scan/latest.json`、bin/freely dispatch
  - `PyYAML` / `check-python-deps` / `check_python_deps` → 命中 `requirements.txt`、`docs/system/workspace/scripts/commands/check_python_deps.py`、`bin/freely:52`、`docs/B1-docs/raw-20261208T152209Z/issue.md`
  - `ModuleNotFoundError` / `import yaml` / `task-lifecycle-scan.py` → 命中 `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:30`（`import yaml`，无保护）、`docs/B1-docs/raw-20261208T152209Z/issue.md`（.init 同类现象）
- 怀疑多份文档: 是——依赖预检已有一处实现（init/doctor 路径，raw-20261208T152209Z + check_python_deps.py），但 scan 入口文档/实现未同步；不能只读 init 的修复记录就断定 scan 也已覆盖。
- 三类分层表:
  - 当前生效实现（权重：现状）: `docs/system/workspace/scripts/runtime/freely` 的 `cmd_task_source_scan`（直接执行扫描脚本，无依赖预检）；`docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:30`（裸 `import yaml`）
  - 历史局部文档（权重：仅背景）: `docs/B1-docs/raw-20261208T152209Z/issue.md`（依赖声明与 init 预检立项，已 absorbed/closed）——说明同类问题曾治理过，但只覆盖 init/doctor
  - 当前权威恢复点（权重：判据）: `requirements.txt`（声明 `a2a-sdk[http-server]`、`PyYAML`）；`docs/system/workspace/scripts/commands/check_python_deps.py`（唯一可复用预检实现，`check()` 返回 structured missing 列表）；AGENTS.md 门禁速查「gate 报错就修文档/补测试，不得绕过」
- 矛盾清单:
  1. `requirements.txt` 已声明 PyYAML，但 `cmd_task_source_scan` 不校验就执行，导致干净机器暴露原始 traceback——「已声明」与「入口可用」不一致。
  2. raw-20261208T152209Z 的验收覆盖 init/doctor 启动前预检，但 scan 是后续新增入口，未纳入同一预检契约——同类治理覆盖面不全。
  3. `check_python_deps.py` 已提供结构化输出（JSON + missing），但没有任何 runtime 命令消费它——能力存在但未接入。

### B0 前置扩展：平台 open issue 广搜

- 平台 open issue 广搜表: `python3 docs/system/workspace/scripts/sync/platform-adapter.py search-all task-source-scan PyYAML check-python-deps` 抛 `AttributeError: 'str' object has no attribute 'get'`（`search_all_platform_open_issue` 把 handler 返回的 `{"matches": [...]}` 当 list 迭代），GitHub/Gitee 均记为 **unknown**，不得当作「无命中」。改用 `platform-adapter.py search PyYAML` 返回 `{"github":{"matches":[]},"gitee":{"matches":[]}}`；本 raw 由 feedback 创建（Gitee IL1YH8 / GitHub #5300），是唯一 owner。
- issue 即 claim: 本 raw 的 claim「scan 入口缺少依赖预检」已由本会话端到端复现（干净 Python 3.11 环境、未装 PyYAML 时 `./bin/freely task-source-scan` 抛出原始 `ModuleNotFoundError` traceback）验证为**支持**。
- 多 issue 治理表: 与 raw-20261208T152209Z 为「部分覆盖」关系——前者治理 init/doctor 预检与依赖声明，本 raw 治理 scan 入口复用同一预检；两者范围不同，保留各自 issue，不重复造轮子。无完全重复 issue。
- 治理动作: **继续**（在 scan 入口复用已有预检），不 absorbed / 不 dropped。
- 二元决策: 继续——证据 https://gitee.com/zhaoquan/freely/issues/IL1YH8 / https://github.com/chatterzhao/freely/issues/5300 与上文复现记录。

### 外部锚点（引用原文，至少两类）

1. 依赖真源 `requirements.txt`：「a2a-sdk[http-server]」「PyYAML」——运行时依赖的权威声明。
2. 既有同类实现 `docs/system/workspace/scripts/commands/check_python_deps.py`：`check()` 返回 `{"declared":..., "missing": [{"package","module"}], "ok": ...}`——唯一可复用的预检能力。
3. 门禁源码/现状 `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py:30`：`import yaml`（裸导入，无保护）——异常泄漏点。
4. 历史治理记录 `docs/B1-docs/raw-20261208T152209Z/issue.md`：「init/doctor 在启动 A2A 前检测缺失依赖并明确报错」——同类要求已在一处落地，scan 入口应复用而非另造。

### 判定（五选一）

**实现未完成**（设计正确：依赖预检的契约与工具都已存在；缺的是 scan 入口接入这一步）。证据：requirements.txt 已声明、check_python_deps.py 已实现、init/doctor 已消费同类检查，唯独 `cmd_task_source_scan` 未接入。

### 与既有断言的冲突

无。「缺失依赖必须给出可执行提示而非原始 traceback」与既有 init/doctor 断言同向；补充 scan 入口不会弱化任何「必须拒绝/必须阻止」断言。

### 影响面

- 契约/门禁：不改门禁判据；仅让 scan 入口在启动前 fail-fast，输出结构化错误。
- 实现：`docs/system/workspace/scripts/runtime/freely`（cmd_task_source_scan）；新增对应 RED/GREEN 测试。
- 文档：无需改能力真源；本 B1/B2 文档记录治理过程。

## 0.1 全局适配反思

- Q1 类别: 流程能力（任务发现入口的健壮性），复用既有依赖预检能力。
- Q2 职责边界: 依赖声明真源为 requirements.txt；预检实现真源为 check_python_deps.py；scan 入口只负责在启动子脚本前调用预检。不新增第二套依赖清单或第二套检查逻辑。
- Q3 结构性冲突: 无——不要求「每个命令一个工位」「每次 scan 都走 IBM」，只在单一入口加一行预检调用。
- Q4 门禁失配: 无——现有门禁测文档/测试存在性与路径，本轮变更维度是「入口 fail-fast + JSON 错误结构」，由新增 RED/GREEN 测试覆盖，不绕过任何门禁。

## 1. 研究

- 根因：`cmd_task_source_scan` 直接 `python3 "$TASK_SOURCE_SCAN_SCRIPT"`，而脚本在模块顶层 `import yaml`；干净环境缺 PyYAML 时 Python 默认打印 traceback，用户看不到安装指引。
- 发散：
  - Option A（采用）：在 `cmd_task_source_scan` 启动扫描前调用 `check_python_deps` 的结构化输出；缺失时打印安装命令并以非零码退出，`--json` 模式输出 JSON 错误。
  - Option B：在 `task-lifecycle-scan.py` 内部 try/except ImportError。否决——只治一个脚本，且把依赖检查逻辑复制进扫描器，违反单一真源。
  - Option C：依赖 `freely doctor` 让用户先跑。否决——scan 是独立入口，不能假设用户先 doctor；不符合 fail-fast。
- 收敛：选 A，复用唯一预检能力，保持 `--json` 机器可读性。

## 2. 决策

- continue → candidate C-20261210T111822Z-A（promoted）→ B2 物化 I-20261210T111822Z-A。
