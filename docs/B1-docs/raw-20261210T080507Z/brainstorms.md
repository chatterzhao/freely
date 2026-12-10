# Brainstorms — raw-20261210T080507Z

> 结论：**继续**，单一 candidate `C-20261210T080507Z-A`

## 0. 设计意图审计
- 关键词广搜：`existing_dedicated_for_branch` 命中 pre-commit.sh:450；`existing_for_branch` 命中 worktree-common.sh:126 与 post-checkout.sh:61；受保护提交 handshake 命中 pre-commit.sh:336-343、commit-msg.sh:137-165；宪法引用命中 CONSTITUTION §2/§5、LAWS 第 2/3 条。
- 三类分层：权威设计 = 宪法/法律（develop 只接受 merge）；正确实现样例 = post-checkout.sh（用 existing_for_branch 且排除 primary）；缺陷 = pre-commit.sh 调用未定义同源函数。
- 矛盾清单：同一语义两个函数名，定义缺失处触发 command not found 而非宪法指引；guarded merge 早退路径存在，故门禁强度未降级。
- 二元决策：**继续**。证据：gitee IL1W5Z（https://gitee.com/zhaoquan/freely/issues/IL1W5Z）、github #5254（https://github.com/chatterzhao/freely/issues/5254）为同一 claim；源码直读**证伪**「该函数已定义」。
- Q1 治理修复；Q2 与 post-checkout 共享职责，复用其函数并排除 primary；Q3 无反设计；Q4 门禁测「是否放行」，补测试钉住「拒绝信息质量」。
- 治理动作：继续，修 helper 定义并补测试。

## 1. 决策
方案 A（采用）：在 worktree-common.sh 定义 dedicated helper，内部调用 existing_for_branch 并排除 primary worktree（对齐 post-checkout 语义）。
方案 B（否决）：把 pre-commit 调用改成 existing_for_branch 但不排除 primary——会把 develop 自身误判为 dedicated worktree。
方案 C（否决）：改宪法放宽 develop——门禁设计正确，不动。
