---
b1_id: B1-20261201T092635Z
phase_state: completed
source_raw: raw-20261201T092635Z
source_url: https://github.com/chatterzhao/freely/issues/4800
produced_candidate: C-20261201T092635Z-A
created_at: 2026-12-07
---

# B1_IBM: feat — test-all 逐用例耗时统计

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 计时字段 `start_ts` / `elapsed` → `bin/test-all:223,234`（现仅在失败时打印诊断尾巴，成功即删日志）。
  - 产物目录 `.freely/run/` → `bin/test-all`（LOG_DIR=test-all-logs，运行后删除）；无逐用例耗时产物。
  - SUMMARY 契约 `SUMMARY:` / `[test-all] verified subset` → `bin/test-all:266`（CI_CORE 断言依赖）。
  - 历史对比 `--timings-report` → 无。
- 怀疑多份文档: 是——「计时逻辑（bin/test-all）」与「产物契约（CI_CORE 断言 / 现有 SUMMARY 行）」。
- 三类分层表:
  - 当前生效实现: `bin/test-all` 主循环（计时仅失败可见）。
  - 历史局部文档: issue 正文的吃狗粮实测耗时（131s / 4-5 分钟 / 12 分钟，背景）。
  - 当前权威恢复点: `SUMMARY:` / `[test-all] verified subset` 行契约。
- 矛盾清单: 计时数据本可逐用例记录，却只在失败时暴露；成功用例耗时被删除，无法做耗时回归。
- 二元决策: 继续（方向：逐用例记录到 .freely/run/test-all-timings.json；SUMMARY 附近打印 Top-N 慢用例；可选 --timings-report 与上次对比；保持 SUMMARY/verified subset 行不变）。

### 外部锚点（引用原文，至少两类）:
- 缺陷源码: `bin/test-all:223`「start_ts=$(date +%s ...)」`bin/test-all:234`「elapsed=$(( ... ))」；成功分支 `bin/test-all:238-240`「[ok] $name ; rm -f "$log_file"」。
- 契约源码: `bin/test-all:266`「SUMMARY: $passed ok, $failed failed, known-broken=$known_broken」。
- 既有实现（计时）: `bin/test-all:241`「----- diagnostic tail ($log_file, ${elapsed}s) -----」。
- 判定（五选一）: **实现未完成**——计时已有，但未逐用例持久化、无可视化/对比。
- 与既有断言的冲突: 无。新增产物不动 SUMMARY 行格式。
- 影响面: `bin/test-all`（新增记录/Top-N/--timings-report）；`.freely/run/` 产物。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（测试基础设施可观测性）。
- Q2 职责边界: `bin/test-all` 拥有逐用例计时与产物写入判定；CI_CORE 只消费 SUMMARY/verified subset 行。
- Q3 结构性冲突: 无。仅新增观测产物，不改断言。
- Q4 门禁失配: 现有「成功即删日志」导致耗时不可见；新增持久化不触碰门禁判据。

## Input
- raw issue `raw-20261201T092635Z`（GitHub #4800），kind=feature。
- 现象：逐用例耗时只在失败时暴露，成功即删；无法发现慢点、无法做耗时回归。

## Problem
`bin/test-all` 逐用例计时数据未被持久化，成功用例如扫描型慢点无法被套件自身发现，只能靠外部 time/进程观察。

## Brainstorm
### Option A: 逐用例记录 `{name, rc, elapsed_s, mode, head}` 到 .freely/run/test-all-timings.json；SUMMARY 附近打印 Top-N；可选 --timings-report 对比上次
- 优点：最小、不改断言、成功/失败都记。
### Option B: 只打印慢用例不落盘
- 缺点：无法做历史对比，不满足验收「连续两次产出 timings 文件」。
### Option C: 引入新依赖（如 ts/统计模块）
- 缺点：超 scope，增加依赖。

## Decision: Option A
- 理由：满足三条验收；最小改动集中在 bin/test-all；保留 SUMMARY 契约。

## Candidate
- candidate_id: C-20261201T092635Z-A
- status: promoted
- milestone: M-20261201T092635Z-A
- design_verdict: 实现未完成