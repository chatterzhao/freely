---
schema_version: '1'
local_id: raw-20261207T100345Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261207T100345Z-A
platform_ids:
  gitee:
    issue_id: IL13EB
    url: https://gitee.com/zhaoquan/freely/issues/IL13EB
    synced_at: ''
  github:
    issue_id: '4961'
    url: https://github.com/chatterzhao/freely/issues/4961
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/gate/cross-platform-contract-gate/raw-20261207T100345Z/issues/I-20261207T100345Z-A.md
last_synced_comment_at:
  github: '2026-12-08T04:56:54Z'
  gitee: '2026-12-08T04:56:54Z'
hash: ''
created_at: '2026-12-07T10:03:50Z'
updated_at: '2026-12-08T04:57:02Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261207T100345Z-A
source_candidate: docs/B1-docs/raw-20261207T100345Z/candidates.md#C-20261207T100345Z-A
completed_at: '2026-12-08T05:00:00Z'
closeout_note: ''
severity: P1
---

# feat: 跨平台兼容契约单一真源 + 门禁真正接线（Windows/macOS/Linux）

<!-- workflow_kind: feature -->

## 现象

用户问：freely 要在 Windows/macOS/Linux 都正常工作，但怎么保证后续每个实现都考虑跨系统？不同终端（bash 解析）、编码乱码（统一 UTF-8）这类问题曾经建过 raw，但后面还是会反复出。

今天实证：`raw-20261207T095011Z`（裸 bash 命中 WSL 启动器）就是又一个跨系统问题，而它几乎与已完成的 `raw-20261202T095732Z` 期望完全重合。

## 根因（已核实）

### 1. 有设计，但没接线（最核心）

`raw-20261202T095732Z`（ feat: 增加跨平台兼容门禁，absorbed/closed）已实现 `docs/system/workspace/scripts/quality/cross-platform-gate.py`，含 CP-001~006 六条规则（临时文件/PYTHONPATH/fcntl/MSYS pid/shell 执行/解码），单测通过。

但它：
- **不在 `bin/test-all`**（不在任何 CI_CORE）；
- **没有 `bin/cross-platform-gate` 命令**（没有 projection）；
- **不在 pr-create-guarded / pr-merge-guarded / pre-commit 任何实际门禁**；
- 唯一调用是它自己的工位单测 `test-cross-platform-gate.sh`，而那个测试也没进 CI_CORE。

现在直接跑它：`cross-platform-gate.py --project .` 能抓到 4 个现存违规（`bin/tauri-validate-probe-interactions`、`unit/run.sh`、`worktree-common.sh` 的 mktemp -t）——**说明门禁有效但从未阻止过任何合并**。

### 2. 规则本身有过时/错误假设

CP-005 的实现（146-158 行）把含 `"bash"` 的行**排除**在违规外——它假设裸 `subprocess.run(["bash", ...])` 是正确写法。但 Windows 上裸 bash 命中 `System32/WindowsApps\bash.exe`（WSL 启动器），正是今天的 bug。规则设计停在"用 bash 执行 .sh 就够了"，没覆盖"bash 本身必须走 windows_test_support.bash() 解析"。

### 3. 约束不在 AI 每次会读的地方

`AGENTS.md`、`docs/CONSTITUTION.md`、`docs/LAWS.md`、所有 `SKILL.md` 中，**没有任何跨平台条款**（grep 零命中）。而 AGENTS.md 明确要求 "MUST 强制在任何工作开始前遵守 freely-workflow-guarded-execution skill"。所以每个 AI/每次实现只能靠项目记忆或个人经验，约束无法稳定传递。

### 4. UTF-8 等约定是散落的，没有单一真源

- `runtime/utf8-env.sh`、`utf8_text_io.py`、`test-utf8-text-io.py`、`unit/t-utf8-text-io-01.sh`、`docs/B2-docs/platform/utf8-text-io` 各自存在；
- 跨平台 raw、CONSTITUTION/LAWS、AI 引导文档之间没有统一引用关系；
- 结果：知道的人按约定做，不知道的人重新踩坑。

## 为什么反复出问题（一句话）

**约束既没进入 AI 的必读上下文，也没接进会 fail-closed 的门禁，只存在于一份已归档 raw 和一个没人调用的脚本里。**

## 期望（系统性修复，不是再修一个 bash）

1. **单一真源**：建立一份机器可读 + 人可读的跨平台契约（OS 分支清单、bash/终端解析、路径转换、UTF-8、锁/进程/临时文件），放在 AI 必读入口（AGENTS.md 或 workflow skill 强制引用），所有其他文档引用它，不重复写。
2. **修好规则**：纠正 CP-005（裸 bash 为违规、wbs.bash() 为正确）、补 UTF-8 契约断言（文本 I/O 统一 utf-8 + errors=replace）、补 CP-007 类新规则（如原生 python 与 MSYS 路径边界）。
3. **真正接线（fail-closed）**：
   - `bin/test-all` 的 CI_CORE 加入 `test-cross-platform-gate.py`；
   - `pr-create-guarded` 增加 Step 2x：cross-platform gate（与 epics-map/governance 同层）；
   - 提供 `freely check-cross-platform` 命令供本地随手跑。
4. **存量债务**：门禁一旦接上会立刻抓到 4+ 现存违规；需分批清理（已确认是真实违规，不是误报），不能为了让 CI 绿而放宽规则。
5. **引导固化**：在 `freely-workflow-guarded-execution` skill 的"代码交付前"检查清单加一条：必须通过 cross-platform gate；AGENTS.md 速查表加一行。

## 验收标准

1. cross-platform gate 在 CI_CORE 与 pr-create 都实际执行，违规 diff 无法合并（RED→GREEN 证据）。
2. CP-005 纠正后，裸 bash 用法被检出，wbs.bash() 合规。
3. 单一真源文档存在且被 AGENTS.md / workflow skill 引用；AI 无需靠记忆。
4. 存量违规清零或 Explicit waivers 带 expiry + owner（fail-closed，不放宽规则）。
5. 用户在三个平台各跑一遍核心路径，确认不回退。

## 与已有关系

- `raw-20261202T095732Z`：本 raw 是其"完成但未接线"的后续闭环，不是重复实现——它交付了规则脚本，本 raw 交付"接线 + 修规则 + 单一真源 + 存量清理"。
- `raw-20261207T095011Z`（裸 bash）：本 raw 修机制，那条修具体测试；两者并行但独立验收。

> **Freely 治理**：这是 raw issue `raw-20261207T100345Z`。实现前请用 `wt-create --raw-key 20261207T100345Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261208T045654Z
- source: system
- event: promote_finalized
- children: ["I-20261207T100345Z-A"]

拆解为以下任务:
1. [I-20261207T100345Z-A](will-be-updated)
