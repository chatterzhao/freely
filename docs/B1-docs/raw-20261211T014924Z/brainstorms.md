---
schema_version: '1'
local_id: raw-20261211T014924Z
kind: b1
phase_state: completed
source_issue: docs/B1-docs/raw-20261211T014924Z/issue.md
produced_candidate: C-20261211T014924Z-A
created_at: 2026-12-11
---

# Brainstorms — raw-20261211T014924Z

## 0. 设计意图审计（先于方案）

### 关键词广搜与分层

| 关键词族 | 命中文件 | 判断 |
|---|---|---|
| `pr-merge-push-race run` | `bin/pr-merge-push-race`、`docs/system/workspace/skills/freely-test-GREEN-execution/SKILL.md`、`docs/system/workspace/skills/freely-workflow-guarded-execution/SKILL.md` | 当前生效实现与权威流程 |
| `-- <cmd...>` / `$*` | `bin/pr-merge-push-race:77` | argv 扁平化点，偏差所在 |
| machine evidence | `docs/system/workspace/scripts/quality/test-evidence.py`、`freely pr-merge-push-race record` | 签名契约不可改 |
| 相关 raw | `raw-20261211T014924Z`、平台 #5371 | 唯一 owner |

分层：当前实现 `bin/pr-merge-push-race`；权威流程 `freely-test-GREEN-execution`；签名契约 `test-evidence.py`。无过期第二份实现。

### 外部锚点（原文）

- CLI 帮助：`bin/pr-merge-push-race` 的 `Usage: freely pr-merge-push-race run --worktree <test worktree> --command <shell cmd> | -- <cmd...>`。
- 流程真源：`freely-test-GREEN-execution`「逐条执行 test_command，收集输出到 evidence_file」。
- 门禁源码：`test-evidence.py` 绑定 `TEST_COMMAND / TEST_EXIT_CODE / EVIDENCE_SHA256 / EVIDENCE_HEAD`，任何绕过都不可信。
- raw issue：#5371「`--` 后命令应保留 argv 边界，或至少 fail-fast 提示改用 --command」。

### 二元决策

**二元决策：继续**（单一 candidate C-20261211T014924Z-A）。证据：https://github.com/chatterzhao/freely/issues/5371 原文「`--` 后的命令应保留 argv 边界，或至少 fail-fast 提示改用 --command」；可证伪断言「`cmd_run` 用 `$*` 扁平化 argv」经 `bin/pr-merge-push-race:77` 逐行比对成立（证伪结论：断言为真）。

### 判定

**bug**：帮助声明的 `-- <cmd...>` 形式在 `cmd_run` 用 `command="$*"` 拼接，丢失引用边界，导致 `bash -c 'cmd1 && cmd2'` 变成 `bash -c cmd1 && cmd2`，`python3` 读 stdin 挂起。设计正确，实现偏差。

### 冲突与影响面

无既有断言冲突。影响面仅限 `bin/pr-merge-push-race` 的 argv 拼接；不改 machine-evidence 签名契约。

### 0.1 四问

- Q1 类别：流程能力（CLI argv 保真）。
- Q2 职责边界：与 `--command` 共享「传入待测命令」职责；最终判定归 `cmd_run` 的拼接逻辑。
- Q3 结构性冲突：无；保留 argv 边界不引入第二套语义。
- Q4 门禁失配：现有 evidence gate 测签名真实性，本轮补 argv 保真维度，互补而非放宽。

## Input

raw-20261211T014924Z，GitHub #5371，severity P2。复现：`freely pr-merge-push-race run --worktree <wt> -- bash -c 'python3 ... && bash ...'` 挂起直到 timeout；改用 `--command '...'` 正常。

## Problem

`cmd_run()` 的 `--` 分支 `command="$*"` 把位置参数按空格重拼，丢失调用方引用，破坏复合命令与含空格参数。

## Brainstorm

- Option A（采用）：用 `printf '%q '` 逐参数转义重建可执行字符串，保留 argv 边界；保持 `--command` 优先。
- Option B（否决）：只 fail-fast 提示改用 `--command`。零风险但违背帮助声明，能力降级。
- Option C（否决）：把 `--` 后参数 JSON 化交给 Python 执行。引入新解析层，与现有 bash 风格不符。

## Decision: Option A

理由：满足公开帮助，不降级能力；`%q` 是 bash 内建，跨平台契约已覆盖；machine-evidence 契约不变。

## Candidate

- candidate_id: C-20261211T014924Z-A
- status: promoted
- milestone: M-20261211T014924Z-A
