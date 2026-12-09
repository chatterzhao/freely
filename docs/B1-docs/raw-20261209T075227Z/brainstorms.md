---
b1_id: B1-20261209T075227Z
phase_state: completed
source_raw: raw-20261209T075227Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1MWB
produced_candidate: C-20261209T075227Z-A
created_at: 2026-12-09
---

# B1_IBM: docs-migrate.py 缺 bin/ CLI 入口

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表：功能名 `docs-migrate` → `scripts/quality/docs-migrate.py`、`tests/unit/test-docs-migrate.py`；命令名 `bin/docs` / `freely docs` → `bin/` 无命中、`runtime/freely` 无派发；字段名 `migrate/scan` → docs-migrate.py:138/146；raw key `20261209T075227Z` → 本 issue 与 Gitee IL1MWB。
- 怀疑多份文档：是——`raw-20261104T080305Z` 的双 lane 中 Gitee PR #287 只合入 Python 实现，bash `bin/docs` + runtime 派发未合入；不能只读实现文件下结论。
- 三类分层表：当前生效实现 `scripts/quality/docs-migrate.py`（现状）；历史局部 `raw-20261104T080305Z` 双 lane 记录（背景）；权威恢复点 本 raw issue + `bin/docs-validate`（薄封装范式）。
- 矛盾清单：`I-20261104T080305Z-A` 已 completed 且宣称能力交付，但 CLI 不可达——交付声明与可达性冲突。
- 二元决策：继续（补 CLI 入口），不 dropped——无其他 owner issue 承接 CLI 缺口。
### B0 外部锚点
- 实现文档：`scripts/quality/docs-migrate.py` argparse 暴露 `migrate`/`scan` 两个 subcommand。
- 既有同类实现：`bin/docs-validate`「exec python3 .../docs_validate.py "$@"」——薄封装范式。
- 测试断言：`tests/unit/test-docs-migrate.py` AT-001..004 覆盖实现脚本，不覆盖 CLI。
- 判定：**实现不完整**——能力实现已落盘但入口缺失。
- 与既有断言冲突：有——"能力交付"断言与 CLI 不可达冲突；补入口而非改实现。
- 影响面：`bin/docs`、`runtime/freely` 派发；不改 docs-migrate.py 语义、不改门禁。

## 0.1 全局适配反思（四问）
- Q1 类别：流程能力（CLI 可达性）。
- Q2 职责边界：与 `bin/docs-validate` 共享薄封装职责；派发归 runtime，不新增 bash 迁移逻辑。
- Q3 结构性冲突：若重写 bash 迁移会产生第二套实现——改问题定义为"只接入口"。
- Q4 门禁失配：现有测试测脚本存在性，本轮改可达性 → pre-tests 必须断言 `bin/docs` 与 `freely docs` 实际可执行。

## Input
`docs/B1-docs/raw-20261209T075227Z/issue.md`（Gitee IL1MWB，P2）；wt-create 新建工位。

## Problem
实现与单测已存在，但 `bin/` 无封装、`freely` 无派发，能力不可从命令行调用。

## Brainstorm
### Option A: 重写 bash 迁移实现
否决——第二套实现，违反 issue 边界。
### Option B: 新增 bin/docs 薄封装 + freely docs 派发
采纳——只转发参数，零重写，与 docs-validate 同构。

## Decision: Option B
理由：最小改动恢复可达性，保留 Python 实现为唯一真源。

## Candidate
- candidate_id: C-20261209T075227Z-A
- status: promoted
- milestone: M-20261209T075227Z-A
- promoted_issue_id: I-20261209T075227Z-A
