---
b1_id: B1-20261202T060135Z
phase_state: completed
source_raw: raw-20261202T060135Z
produced_candidate: C-20261202T060135Z-A
created_at: 2026-12-02
---
# B1_IBM: feedback/raw-issue-pull 临时路径 safe-delete 拦截

## 0. 设计意图审计
关键词：`mktemp -t` / `${TMPDIR:-/tmp}` → CP-001 `cross-platform-gate.py:28`；`SAFE_DELETE_INVALID_PATH` → issue 正文。
锚点：raw 正文「TMPDIR=D://Temp 时 mktemp 生成带盘符路径，rm 被 safe-delete 拒绝」；CP-001「shell temp files must use a literal /tmp template, not mktemp -t or ${TMPDIR:-/tmp}」。
判定：实现不完整（三处生产 mktemp 仍用非字面 /tmp 模板）。
- 二元决策：继续（把三处 mktemp 固定为字面 /tmp 模板）。证据：平台原文 https://gitee.com/zhaoquan/freely/issues/IKZQPG 与 https://github.com/chatterzhao/freely/issues/4807；CP-001 规则注释原文。无其它 issue 覆盖此修复。
## 0.1 四问
Q1 与 CP-001 一致；Q2 不放宽门禁；Q3 无降级；Q4 无第二真源。
## Decision: 三处 mktemp 固定为字面 /tmp 模板
## Candidate
- candidate_id: C-20261202T060135Z-A
- status: promoted
- milestone: M-20261202T060135Z-A
