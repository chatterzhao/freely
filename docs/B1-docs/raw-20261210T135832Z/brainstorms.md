---
b1_id: B1-20261210T135832Z
phase_state: completed
source_raw: raw-20261210T135832Z
source_url: https://github.com/chatterzhao/freely/issues/5356
produced_candidate: C-20261210T135832Z-A
created_at: 2026-12-10
---

# B1_IBM: harness-status --json 输出污染

> 结论：**继续**，单一 candidate `C-20261210T135832Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - `freely [dev]` / banner → `bin/freely:39`
  - `--json` / `harness-status` → `runtime/freely:1125,27345`、`runtime/harness_status.py:344`
  - `stderr` / `>&2` → `bin/freely:39`、`utf8-env.sh`
  - raw key `raw-20261210T135832Z` → `docs/B1-docs/raw-20261210T135832Z/issue.md`
- 怀疑多份文档: 是——「wrapper banner 实现」「命令 --json 输出实现」「机器解析契约」三类，不可只读其一。
- 三类分层表:
  - 当前生效实现: `bin/freely:38-40` 无条件打印 dev banner；`harness_status.py:344` 仅输出 JSON（权重：现状）
  - 历史局部文档: raw issue 描述「stdout 第一行是 banner」（权重：报告，待证伪）
  - 当前权威恢复点: `bin/freely:39` 的 `>&2`（权重：真源——banner 在 stderr）
- 矛盾清单: raw 报告称 banner 在 stdout；源码直读证伪——`>&2` 自 2026-06-29 起一直在 stderr。`python3 subprocess` 分离两流后 stdout 为纯 JSON，证明「stdout 含 banner」前提不成立。
- 二元决策: **继续**。证据：dogfood harness 把 stderr 合并进 stdout（实测 `echo X >&2` 经同一 shell 进入 stdout 捕获文件），导致合并流消费者 `json.load` 失败；wrapper banner 无条件打印是机器消费场景的真实痛点。方向：在 `--json` 模式抑制 dev banner，使合并流也只含 JSON。
### 外部锚点（引用原文，至少两类）:
  - 门禁/实现源码: `bin/freely:39`「echo "  ▸ freely [dev]" >&2」——banner 走 stderr
  - 命令实现: `docs/system/workspace/scripts/runtime/harness_status.py:344`「print(json.dumps(data, ...) if args.json else ...)」——JSON 只在 stdout
  - 既有验收测试: `docs/B2-docs/command/feedback-edit/raw-20261210T100818Z/verification/pre-tests.md`——同型「机器消费 purity」验收
  - 实测证据: `python3 -c subprocess.run(...).stdout[:40] == b'{\n'` 且 stderr 为 banner
- 判定（五选一）: bug（机器消费场景下 wrapper banner 污染合并输出流）
- 与既有断言的冲突: 无——没有任何设计断言要求 `--json` 必须打印 dev banner。
- 影响面: `bin/freely` banner 打印条件；所有经 wrapper 的 `--json` 命令（harness-status / task-source-scan / commands 等）。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（CLI 机器可读性）+ 治理元数据修复（验收契约）
- Q2 职责边界: 与 harness_status.py 的 JSON 输出共享「stdout 纯净」职责；wrapper 拥有 banner 打印的最终判定。
- Q3 结构性冲突: 按字面「stdout 无 banner」已满足，若强行删 banner 会伤及人类 dev 提示 → 改为按 `--json` 参数条件抑制，而非全局删除。
- Q4 门禁失配: 现有门禁不检查 wrapper banner；补一条真实子进程测试作为可复现判据，不改门禁框架。

## Input
来源 raw-20261210T135832Z（github #5356 / gitee IL1ZCO，P1）。报告：dogfood 中 `freely harness-status --json` 无法被 `json.load` 解析。

## Problem
`bin/freely:38-40` 在 dev checkout 中无条件向 stderr 打印 `  ▸ freely [dev]`。`harness_status.py` 的 JSON 本身纯净，但 dogfood harness 合并 stderr→stdout，使机器消费者解析失败。根因是 wrapper 未对 `--json` 模式做输出流隔离。

## Brainstorm
### Option A（采用）: 在 `bin/freely` 中检测 `--json` 参数，`--json` 模式不打印 dev banner；非 `--json` 行为不变。补子进程行为测试（stdout 可解析 + stderr 无 banner + 非 json 回归）。
### Option B（否决）: 全局删除 dev banner——伤及人类开发时的版本提示，超出 scope。
### Option C（否决）: 只改 harness_status.py——banner 来自 wrapper，改下游无效，且其他 `--json` 命令仍受影响。

## Decision: Option A
- 理由：一处 wrapper 条件覆盖所有 `--json` 命令，最小改动闭合机器解析痛点，保留人类 dev 提示。
- 边界：`--json` 判定用参数精确匹配，避免误伤含空格的消息参数。

## Candidate
- candidate_id: C-20261210T135832Z-A
- status: promoted
- milestone: M-20261210T135832Z-A
