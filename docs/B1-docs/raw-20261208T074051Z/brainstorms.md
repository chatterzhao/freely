---
b1_id: B1-20261208T074051Z
phase_state: completed
source_raw: raw-20261208T074051Z
produced_candidate: C-20261208T074051Z-A
created_at: 2026-12-08
---
# B1_IBM: raw 关闭缺少本地 B1 终态门禁
## 0. 设计意图审计
关键词广搜 + 多文档交叉：
- 关单路径：platform-adapter close_dropped/close_issue_by_raw_key/close_local_id、raw_lifecycle_effects close_platforms、cmd-promote-finalize、wt-close --force、close-orphans。
- 真源：CONSTITUTION §5（develop 受控）、B1 SKILL §0 二元决策、raw_metadata_contract（absorbed/dropped 字段）、raw-20261125T071429Z（平台真相 fail-closed）、raw-20261114T101138Z（fail-atomic）。
- 矛盾：既有 `issue-sync close → close-platforms` 有本地相位门禁，但平台适配器多条路径零校验；wt-close --force 先 transition 再 close-dropped 且不要求 B1 产物；平台评论被当作 durable audit trail 但不随仓库持久化。
- 实证：raw-20261208T060346Z 经 close_dropped 关闭，双平台有指向后继的评论，仓库内 grep/git log 无任何痕迹。
  - 后继/旁路证据：https://github.com/chatterzhao/freely/issues/5006（GH #5006）、https://gitee.com/zhaoquan/freely/issues/IL19W7（Gitee IL19W7），双平台评论指向 raw-20261208T061941Z（https://github.com/chatterzhao/freely/issues/5007）；本地仓库内无对应 brainstorms/closeout_note 记录（grep/git log 均零命中）。
## 0.1 四问
Q1 关单可复现性；Q2 与 raw_metadata_contract / 门禁共享，新闸门独立只读；Q3 与既有裁决无冲突（不改元数据约束、不改 reason 映射）；Q4 不把检查做成字段门禁（补空文本可绕过），读取失败 fail-closed。
## Decision: 新增 assert_legal_raw_close 只读闸门，接入 5 个关单点；close-orphans 显式 require_b1=False 并写明理由；B1 skill 加关单前置收益引导。
## Candidate
- candidate_id: C-20261208T074051Z-A
- status: promoted
- milestone: M-20261208T074051Z-A
