---
b1_id: B1-20261129T083916Z
phase_state: completed
source_raw: raw-20261129T083916Z
source_url: https://github.com/chatterzhao/freely/issues/4774
produced_candidate: C-20261129T083916Z-A
created_at: '2026-11-29'
---

# B1_IBM: close dropped raw replicas left open on GitHub and Gitee

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表：
  - `platform_close` / `platform_state` / `dropped` / `RAW_TERMINAL_PHASES`：命中 `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py`、三条 raw 的 `issue.md`、`docs/LAWS.md` §2C。
  - `issue-sync close` / `close-platforms` / `close-orphans`：命中 `bin/issue-sync.d/cmd-close.sh`、`docs/system/workspace/scripts/lifecycle/raw_lifecycle_effects.py`、`.workbuddy/memory/MEMORY.md`。
  - `task-source-scan` / `platform_sync_batch` / `state_mismatch`：命中 `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py` 与本轮最新扫描 JSON。
- 怀疑多份文档：是。历史记忆可能描述旧平台事实，当前实现与新鲜平台扫描优先；不能用旧记忆覆盖实时副本状态。
- 三类分层表：
  - 当前生效实现：`task-lifecycle-scan.py` 发现终态/平台状态失配；`cmd-close.sh` 与 `raw_lifecycle_effects.py` 执行关闭，其真实契约是**全平台门禁认证**（partial → rc 3、本地 `platform_state` 不认证、可幂等重试），不是外部原子。
  - 历史局部文档：`.workbuddy/memory/2026-11-28.md` 关于三条副本“已关闭”的记录，与当前扫描冲突，只作背景。
  - 当前权威恢复点：本轮 `freely task-source-scan --json`、三条 raw 的 canonical `issue.md`、`docs/LAWS.md` §2C。
- 矛盾清单：
  - 旧记忆称平台已关闭，最新扫描称 GitHub/Gitee 仍 OPEN；以新鲜扫描和封装关闭命令的事后复核为准。
  - `cmd-close.sh` 的旧注释可能把关闭原因写成 completed，但 strict schema 路径委托 `close-platforms`；当前 adapter CLI 仍硬编码 completed，dropped 会丢失 `not planned` 语义。
  - 当前 effect 只在全部平台成功后写本地 closed，但平台关闭本身可能部分成功；准确契约是“全平台门禁认证 + partial 可重试”，不是外部原子。
- 二元决策：继续。方向是修复 strict raw close 的阶段感知原因与 partial 认证语义，再同步三条 dropped raw；不新增平台写通道。

### 外部锚点

- 设计文档：`docs/LAWS.md` §2C 规定 raw issue `phase_state` 为 `proposed | absorbed | dropped`，跨环迁移必须同步 canonical artifacts。
- 门禁源码：`bin/issue-sync.d/cmd-close.sh` 注释「Only a complete all-platform close may commit platform_state=closed locally」，且 strict raw closure 先校验本地 phase 再写平台。
- 当前实现缺陷：`raw_lifecycle_effects.py:101-108` 调 adapter 时未传阶段原因；`platform-adapter.py:1978-1984` 的 `close-local-id` 硬编码 `completed`。
- 既有同类实现：`platform-adapter.py:967-1019` 的 `close_dropped` 已用 `not planned`，证明 dropped 的平台语义已有正解。
- 独立评审：三轮 general-purpose acceptance review 均 verdict=fail（① phase-aware reason / partial-retry 测试 / 候选降级；② 清除残留「原子」表述、promotion_gate 编码 partial 门槛、补注入方式、钉死两条关闭路径；③ adapter 层注入需连读取路径一起 stub、kind 位漂移需一并纠正），本版逐条闭环，见 §0.2 / §0.3 / §0.3.1。
- 既有验收事实：本轮 scan 对三条 key 均给出 `terminal phase=dropped but platform_state=open — needs alignment`，并汇总 `close_platform=3`。
- 操作约束：`.workbuddy/memory/MEMORY.md` 要求平台写只走 feedback/issue-sync/wt-close/pr-* 等封装命令。

- 判定（五选一）：bug——strict raw close 丢失 dropped 的平台关闭原因；原 B1 还把全平台成功认证误称为外部原子。
- 与既有断言的冲突：有。`close_dropped` 的 `not planned` 正解与 strict close 的 `completed` 硬编码冲突；应修 strict 路径而不是放弃 dropped 语义。
- 影响面：strict raw close effect、adapter CLI 原因透传、三条 raw 的平台副本与 `platform_state` 缓存，以及对应 partial/retry 测试。

## 0.1 全局适配反思

- Q1 类别：治理元数据修复 + 副本传播 + strict close 语义 bug。
- Q2 职责边界：task-source-scan 负责发现，`freely issue-sync close` 负责封装关闭，raw lifecycle effect 负责本地终态校验与原因选择，adapter 负责平台执行和 0/3/1 分类。
- Q3 结构性冲突：三条 raw 是同一类终态失配，合用一个 closeout lane 不会产生“每个文档一个工位”的反设计；每条 raw 的判定证据保持独立。
- Q4 门禁失配：代码路径门禁无法证明平台关闭原因或 partial 事实，因此 pre-tests 必须直接验证 GitHub `not planned` 原因、单平台失败时本地不认证、重试成功、六份副本关闭与 fresh scan 清零。

## 0.2 partial / retry 的可执行测试注入设计（供 pre-tests 直接落成断言）

上一轮 review 指出「只列维度、没写如何注入单平台失败」，会使命中不了任何确定断言。单平台失败在两个可注入层各自成形，两层都要测：

| 层 | 注入方式（确定性、无网络依赖） | 断言 |
|----|-------------------------------|------|
| adapter 层 | 以 `importlib` 载入 `platform-adapter.py`（沿用 `test-wt-close-platform-truth.py` 的 importlib + check harness 风格），**同时 stub 读取路径与执行路径**：① `configured_platforms()` → `["github", "gitee"]`；② `find_open_replicas_by_local_id()` → 伪造 truth `{"ok": True, "replicas": {"github": [{"issue_id": "1"}], "gitee": [{"issue_id": "IK1"}]}}`；③ `_handler_for(platform)` → fake handler，其 `close_issue(issue_id, close_reason, comment)` 记录实参后返回 `{"status": "closed"}`，其中 gitee 的那只在「首次」调用时返回 `{"status": "error", "error": "boom"}`。只 stub `_handler_for` 是不够的：`close_local_id()` 先经 `find_open_replicas_by_local_id()` → `list_open_issue_records()` → `_handlers()`（`_probe_handler`），与 `_handler_for` 互不影响，不 stub 就会真触网（`platform-adapter.py:1339-1340`、`:1310`、`:1255`、`:239-244`） | ① `close_local_id("raw-…", {...}, "not planned", "raw")` 返回 github=`closed`、gitee=`error`，`_close_local_id_exit_code` 得 **3**（partial）；② 把 gitee fake handler 翻转为成功实现后重跑同一调用，两平台皆 `closed` 且退出码 **0**（幂等重试）；③ fake handler 记录的 `close_reason` 实参：dropped 场景为 `not planned`、absorbed 场景为 `completed`；④ 直接对 `_close_from_truth({"ok": False, ...})` 断言两平台均为 `error` 而非 `absent`（防「不可读被当成没副本」的假成功） |
| effect 层 | 以 `importlib` 载入 `raw_lifecycle_effects.py`（需先把 `docs/system/workspace/scripts/lifecycle` 插入 `sys.path`，否则其模块级 `from raw_metadata_contract import …` 会 import 失败），monkeypatch 其 `subprocess.run`：第一次返回 `rc=3` + payload `{github: closed, gitee: error}`，第二次返回 `rc=0` + 两平台 `closed`；对临时目录里的 dropped `issue.md` 调用 `close_platforms([file, root])` | ① 第一次返回 3，且 `issue.md` 的 `platform_state` 仍为 `open`、`phase_state`/`completed_at`/`closeout_note` 逐字未变；② 第二次返回 0，且 `platform_state` 写为 `closed`；③ effect 传给 adapter 的 argv 含阶段原因实参（dropped → `not planned`），可用 monkeypatch 捕获 argv 断言 |

约束：以上都用临时目录 + stub，不触网、不写平台；真实平台只由本 lane 收口时对三条 raw 执行一次封装关闭，并由 fresh scan 复核（不把「真实平台调用」当作测试用例的主要证据来源）。

## 0.3 修复层固定（两条关闭路径不得合并）

一句话钉死修复链：`raw_lifecycle_effects.close_platforms()` 按本地 `phase_state` 选原因（dropped→`not planned`，absorbed→`completed`）→ `platform-adapter.py` 的 `close-local-id` **新增原因位置参数**透传 → `close_local_id(close_reason=...)` → `handler.close_issue(issue_id, close_reason)`。

禁止改走 `close-dropped` 分支：它自带「先评论、再关闭」的阶段与 `_dropped` / 退出码 1 语义，与本路径「先本地校验、后写入、rc 3 可重试」的语义不同；合并会制造第二套关闭语义。`close-dropped` 与 `close-local-id` 保持两条独立路径，共享的只有 `close_local_id` / `handler.close_issue` 这层执行原语。

补充：`all_closed` 把 `absent` 计入成功，因此测试需覆盖「平台不可读 ≠ absent」——`_close_from_truth` 对不可读平台返回 `error` 而非 `absent`，该区分必须在适配层断言里钉住，避免假成功写 `closed`。

### 0.3.1 CLI argv 契约（避免位置参数漂移）

现状 `close-local-id` 读取 `a[2]=local_id`、`a[3]=platform_ids`、`a[4]=kind`（`platform-adapter.py:1978-1983`），而 `bin/issue-sync.d/cmd-close.sh:157` 已经按 `close-local-id "$local_id" "$platform_ids" "completed" "$kind"` 调用——把 `"completed"` 塞进了 **kind 位**、真正的 kind 落到被忽略的 `a[5]`。这是既有漂移，本 lane 必须一并纠正，否则新增原因参数会把错误固化成契约。

固定 argv 顺序（向后兼容，只追加不改含义）：

```
close-local-id <local_id> <platform_ids-json> [kind] [reason]
close-local-ids <ids-json> [kind] [reason]
```

- `kind` 默认 `raw`/`linked` 语义不变；`reason` 默认 `completed`（保持旧调用方行为）。
- 需同步的调用点：`raw_lifecycle_effects.py:102-108`（传 phase 推导出的 reason）、`raw_lifecycle_effects.py:219`（显式传 kind）、`bin/issue-sync.d/cmd-close.sh:157`（改为 `"$kind" "completed"`，同时修复 kind 位漂移）；`close-local-ids`（`cmd-close.sh:249` / `platform-adapter.py:1985-1990`）同样追加 `[reason]` 位，服务 linked 路径时默认 `completed` 行为不变。
- 边界声明：`close-orphans`（`cmd-close.sh:157`）固定传 `completed`，它不承担 dropped 语义；dropped 副本只能走 strict `freely issue-sync close`，在 B2 与 pre-tests 中显式写明。
- 断言：`close-local-id` 收到的 kind 必须等于调用方传入的 kind（不等于 `"completed"`），reason 必须等于 phase 推导值。

## 0.4 RED 阶段事实纠正（B0 结论被平台事实推翻）

### 纠正内容

原 B1 的 §0/Input 把问题描述为「双平台副本仍 OPEN」，依据是本地 `platform_state: open` 与 `task-source-scan` 的 `2a_state_mismatch`。RED 阶段用 adapter 读路径（`fetch`）核实平台事实，结论不同：

| key | GitHub | Gitee | 平台最后更新 |
|---|---|---|---|
| raw-20260725T072209Z | #4075 CLOSED | IK3YJ0 CLOSED | 2026-11-26T13:25:15Z / 21:25:17+08:00 |
| raw-20260807T120649Z | #4108 CLOSED | IK7894 CLOSED | 同上（同批关闭） |
| raw-20261103T063348Z | #4135 CLOSED | IKSKUZ CLOSED | 同上（同批关闭） |

即：**平台侧六份副本早在 2026-11-26 的批量关闭中已经 CLOSED**，本地 `platform_state: open` 是一个从未被认证回写的陈旧缓存。`task-lifecycle-scan` 比对的是本地 `platform_state` 字段（`task-lifecycle-scan.py:988`），因此它报的 `2a_state_mismatch` 语义是「缓存未认证」，**不是**「副本仍开放」。

### 对判定的影响

- 判定不变（仍是 bug），但根因重述为两条，而不是「副本开放 + 原因丢失」：
  1. **陈旧缓存无认证出口**：dropped raw 的平台状态只能由 strict close 回写；三条 raw 从未跑过 strict close，缓存停在 `open`，scan 持续重新排队。
  2. **关闭原因丢失**（原判定，仍成立）：`close_platforms()` 不传原因、`close-local-id` 硬编码 `completed`，会让**未来**的 dropped 关闭在平台留下 `completed`。
- 处置不变：仍走 `freely issue-sync close` 逐条认证。实测三条全部 rc=0、`platform_state` 写为 `closed`、`phase_state`/`completed_at`/`closeout_note` 保留、fresh scan 对三条 key 清零。
- 收窄：AT-004 不再断言「三条 raw 的 GitHub 原因变为 not planned」——历史已关闭副本的原因**不可回改**（实测 `gh issue close --reason` 对已关闭 issue 返回 0 但不改 `state_reason`，#4075 仍为 `COMPLETED`）。原因修复的正确验收面是「关闭 open 副本时传对原因」，由 AT-001/002/003 的 argv/handler 断言覆盖。

## 0.5 交付切分（跨 raw 状态同步不得混入本 lane）

实测三次 `freely issue-sync close` 后，三条 raw 的 `platform_state` 已被认证为 `closed`，但该改动落在 `docs/B1-docs/raw-<其它 key>/issue.md` 上。`pr-create-guarded` 的 GATE 1 按「一个工位一个 issue」判定这是另一 issue 的文件，并进一步把本 lane 的 4 个代码文件归到那两个 dropped raw 名下（dropped 不允许携带代码），形成结构性冲突。

处置：
- 本 lane 只交付**代码修复 + B1/B2 文档 + 验收证据**（`verification/test-evidence/acceptance-4.log` 记录三条关闭实测）。
- 三条 raw 的 `platform_state` 文档镜像**不在本 PR 提交**；还原为 develop 状态，由独立 governance-only lane（仅 `docs/B1-docs/` 路径）落地。
- 该同步无信息损失：`freely issue-sync close` 是幂等封装命令，任何时刻重跑即可重新认证，平台副本无需再写。
- 教训：跨 raw 的状态回写属于治理变更，不能依附实现 PR；否则要么触发 GATE 1，要么被迫用 `FREELY_SKIP_IBM_GATE` 把实现路径一起放行——后者明确被禁止。

### 教训（写进本轮 review 证据）

B0 的「fresh scan」只证明缓存与相位不一致，**不能**当作平台事实；平台副本的真假必须用 adapter 读路径（`fetch` / `verify-local-id`）核实。原 B1 把缓存当平台事实，属于同一条「缓存 vs 真相」错误，与本 lane 要修的 bug 同源。

## Input

- raw-20261129T083916Z / GitHub #4774 / Gitee IKYR4F。
- 目标 key：raw-20260725T072209Z、raw-20260807T120649Z、raw-20261103T063348Z。
- 三条目标 raw 已是 dropped，具备 `completed_at` 与 `closeout_note`，没有 promoted children。
- **平台事实（RED 阶段核实，见 §0.4）**：六份副本已于 2026-11-26 全部 CLOSED；本地 `platform_state: open` 为未认证缓存。

## Problem

三条 raw 的本地 `platform_state` 从未被 strict close 认证，停在 `open`，`task-lifecycle-scan` 每次扫到都把同一「缓存 vs 相位」失配重新排回 manager queue（`task-lifecycle-scan.py:988`）。同时 strict close 链路丢失阶段原因：`close_platforms()` 调 adapter 不传原因，`close-local-id` 把 `completed` 硬编码，未来任何 dropped 关闭都会在平台留下 `completed`，与 `close_dropped:1018` 的 `not planned` 正解冲突。

## Brainstorm

### Option A: 直接调用平台 API 或 gh 关闭

- 优点：表面最快。
- 缺点：绕过封装关闭的全部环节——阶段原因选择、all-platform 完成认证（partial→rc 3 且不认证本地状态）、审计留痕与本地回写，违反项目硬性命令边界；且手工逐平台调用会自行制造 partial 状态，无法幂等重试。
- 结论：排除。

### Option B: 把 dropped 改成 absorbed/completed 以绕过状态检查

- 优点：可能让旧扫描逻辑沉默。
- 缺点：伪造生命周期，抹掉已有判定证据，违反 `docs/LAWS.md` §2C。
- 结论：排除。

### Option C（采纳）：strict wrapped close 的阶段感知原因 + 全平台认证 + fresh scan

- 对三条 raw 分别执行 `freely issue-sync close`。
- strict effect 按本地 phase 选择平台原因：dropped → `not planned`，absorbed → `completed`；通过 adapter CLI 透传，不直接调用平台 API。
- 只有全部平台关闭后才写 `platform_state=closed`；partial 返回 3 并保持本地 open，可幂等重试。
- 用独立验证脚本检查本地元数据、adapter 原因透传、partial/retry 与 fresh scan，避免只信关闭命令 stdout。
- 本 lane 自身仍走 B1→B2→RED→GREEN→guarded PR/review/merge/wt-close。
- 结论：采纳。

## Decision

采用 Option C。修复对象是“终态已决定但副本未同步”加上 strict close 丢失 dropped 平台原因的 bug；不修改 dropped 决策，不把全平台认证误称为外部原子。

## Candidate

- candidate_id: C-20261129T083916Z-A
- status: blocked
- milestone: M-20261129T083916Z-A
- promoted_issue_id: I-20261129T083916Z-A（待重新评审通过后 materialize）
- promoted_issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/issues/I-20261129T083916Z-A.md
- execution_base: develop@3ac043da5
- integration_target: develop
- depends_on: []
- next_action: 独立 acceptance re-review；通过后恢复 promoted 与 B2 materialization。
- session_refs:
  - tool: qoder
    session_id: unavailable://qoder-session-not-exposed
    jsonl_path: unavailable://qoder-session-not-exposed
    role: manager
