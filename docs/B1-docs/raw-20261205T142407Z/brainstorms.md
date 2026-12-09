---
b1_id: B1-20261205T142407Z
phase_state: completed
source_raw: raw-20261205T142407Z
source_url: https://github.com/chatterzhao/freely/issues/4853
produced_candidate: C-20261205T142407Z-A
created_at: 2026-12-05
---

# B1_IBM: guarded merge 失败关闭投影漂移

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

| 组 | 关键词 | 主要命中 |
|---|---|---|
| 投影契约 | `projection.lock`, `projections verify`, `projections record` | `docs/system/workspace/scripts/quality/projection_verify.py` |
| 合并门禁 | `pr-merge-guarded`, `--dry-run`, `git merge --no-commit` | `docs/system/workspace/scripts/worktree/pr-merge-guarded` |
| 历史决策 | raw-20261104T080259Z, hooks/skills/bin 投影漂移 | `docs/B1-docs/raw-20261104T080259Z/issue.md` |

**怀疑多份文档**：是。080259Z 建立了投影一致性检查，但没有把「合并最终树必须一致」写成 guarded merge 的硬门禁；084654Z 改真源未刷新锁，直接把漂移合入 develop。

**二元决策**：继续。修复当前漂移并把门禁补到 dry-run 与正式合并路径。

### 外部锚点

- `projection_verify.py`：`verify` 返回 1 表示漂移，2 表示锁缺失/不可用，语义是 fail-closed。
- `test-bin-projection.py`：已有断言 `verify exits 0 on a consistent tree`，本次不删弱。
- 现场证据：`freely projections verify` 在 develop 1e1510960 上报 `bin/wt-close`、`bin/wt-create` 两处 truth changed。

### 判定

- 五选一：**bug**。已有检测能力没有被合并门禁消费。
- 影响面：guarded merge、projection.lock、CI_CORE 注册。

## 0.1 全局适配反思

- Q1 类别：治理门禁与元数据一致性。
- Q2 职责边界：`projection_verify.py` 负责判定；merge gate 负责阻断；AI 不得手改锁绕过。
- Q3 结构性冲突：无第二套投影真源。
- Q4 门禁失配：缺少「合并结果树」这一校验点。

## Input

`raw-20261205T142407Z`（GH #4853 / Gitee IL0PLN）。084654Z 合并后 develop 全量 CI 出现 3 个投影断言失败。

## Problem

guarded merge 未校验最终树的投影一致性，导致真源变更可以不带 `projection.lock` 直接进入 protected branch。

## Brainstorm

- 方案 A：在 `pr-merge-guarded` dry-run 与 staged tree 上调用 canonical verifier，漂移即 fail-closed；刷新当前锁。
- 方案 B：只手工刷新 projection.lock——能救当前基线，但不能阻止复发，否决。
- 方案 C：去掉投影断言——降低门禁强度，否决。

## Decision

一个 candidate `C-20261205T142407Z-A`：刷新当前锁 + 合并门禁 fail-closed + 回归测试钉住两条调用点。
