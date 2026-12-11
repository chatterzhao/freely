# Brainstorms — raw-20261210T102534Z

## 0. 设计意图审计（先于方案）
关键词：BODY_MAX_LINES、platform_body、截断、feedback edit。命中 `issue_create_contract.py:45/301`。三类分层：当前生效=静默 `lines += body_lines[:max_lines]`；历史局部=raw 初版；权威=raw 复盘「告警或取消上限」。矛盾：rc=0 但尾部丢失。二元决策：**继续（实现未完成）**，本轮加 stderr 告警，rc 不变。
### 0.1 全局适配四问
Q1 契约/数据完整性；Q2 正文真源是本地 issue.md；Q3 无；Q4 不放宽门禁，只加可观测性。

## discovery
长正文尾部（修复方向/复现/关联）被静默丢弃，操作者被 rc=0 误导。

## research
- 证据 1：`:45 BODY_MAX_LINES = 80`；`:301 lines += body_lines[:max_lines]`。
- 证据 2：实测 97 行 → 80 行，rc=0，无输出。
- 证据 3：feedback create/edit、issue-sync create/update 全走此路径。

## decision
判定实现未完成，design_verdict=实现未完成。修法：截断时 stderr WARNING 指出丢弃行数，rc 保持 0。证据 URL: https://gitee.com/zhaoquan/freely/issues/IL1WLT 。

Decision: 继续实现（已物化 I-20261210T102534Z-A 并完成）。
