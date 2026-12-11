---
b1_id: B1-20261211T080419Z
phase_state: completed
source_raw: raw-20261211T080419Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL25R2
produced_candidate: C-20261211T080419Z-A
created_at: 2026-12-11
---

# B1_IBM: feedback 把角色模式正确的 skipped 当作失败

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- raw `raw-20261211T080419Z` 报告：配置 primary=gitee/intake=github 后 feedback 只在 primary 创建（正确），但 exit 3。
- 外部锚点：`sync/platform-adapter.py:1495-1499` 原文 `Explicit skip (LAWS 4f: no silent omission). Intake is an issue entry point; migration creates its primary issue instead.`；`raw-20261210T123321Z` 的 B1/B2 已确立「仅 primary 创建新 issue」。
- 代码交叉：`runtime/freely:cmd_feedback` 汇总循环把非 created 状态计入 `_err_count`。

### 二元决策（五选一）

Decision: **新问题（fix，边界清晰）**——成功语义 bug，不是角色设计问题；证伪对照：若把 skipped 改回 created 则回到双平台分叉（已被 raw-20261210T123321Z 否决）。

### 影响面

仅 `cmd_feedback` create 汇总循环；不改 adapter、不改角色解析。

## 1. 根因与方案

- 根因：角色模式下 intake 按设计返回 `status=skipped`，调用方却把所有非 created 视为错误。
- 方案（采纳）：汇总循环显式识别 `skipped`，记录为角色跳过、不计入 `_err_count`；只有 `error` 才失败。legacy 逐字节不变。
- 被否决：让 adapter 对 intake 返回 created——破坏 primary 权威。

## 2. 验收映射

| raw 验收 | pre-tests |
|---|---|
| 角色模式 feedback rc=0 | AT-001 |
| skipped 不被标为 ERROR | AT-002 |
| 真实 error 仍失败 | AT-003 |
