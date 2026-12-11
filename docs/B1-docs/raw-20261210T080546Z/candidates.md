---
candidate_id: C-20261210T080546Z-A
status: dropped
source_raw: raw-20261210T080546Z
created_at: 2026-12-11
milestone: M-20261210T080546Z-A
---

# Candidates

## C-20261210T080546Z-A: 研究 docs/system/workspace 源码布局成因与迁出可行性

- candidate_format_version: v2
- title: 研究 Freely 源码位于 docs/system/workspace 的成因与迁出可行性（含用户项目路径兼容）
- status: dropped
- design_verdict: 设计正确（但成本显性化）——原始设计解决「能力真源与安装落点分裂」，不是历史垃圾；物理搬迁属新 B1 重构评审，且根路径语义必须与目录一起决策（与 brainstorms.md §0 判定一致）
- anchor_refs:
  - `docs/pre-brainstorms/20260306-0248--issue-brainstorm-routing-guard/brainstorms.md:86-100`「docs/system/workspace/ 是 Freely 对外暴露工作能力的统一入口」
  - `projection.lock`（82 条投影，source 均为 docs 路径）+ `docs/system/workspace/package-allowlist.txt`
  - `docs/B1-docs/raw-20261210T102417Z/issue.md`（GH #5292）「收敛为 freely_root / dev_project_root」
  - 实测 `/root/.freely/versions/latest/` 仍含 `docs/system/workspace/scripts/runtime/freely`
- decision_reason: 本 raw 是纯研究/决策记录，明确「不实现」；研究结论已由 brainstorms.md 完整承载，后续决策 owner 是 raw-20261210T102417Z（GH #5292，OPEN/proposed，无 I-* owner）。符合 B1 dropped 的「诉求已被其它 issue 覆盖且无 I-* owner」条件，避免产生与 #5292 平行的第二套语义。
- next_action: 无需实现。研发/评审在 GH #5292 中引用本 raw 的 brainstorms 研究结论；本 raw 用 `freely comment` 把覆盖者证据镜像到双平台后关闭。
- revisit_trigger: 仅当 GH #5292 的决策明确否决「根路径与目录一起决策」且重新评估物理搬迁时，才重新立独立 B1；否则不再重启本 raw。
- acceptance_criteria:
  - brainstorms.md 含 §0 设计意图审计（≥3 组关键词族 + 三类分层 + 矛盾清单 + 二元决策）与 §0.1 四问
  - 覆盖者证据可逐字命中 GH #5292 URL 与本 raw「关联（复盘补充）」原文
  - 研究结论以双平台 comment 持久化，工位删除后仍可检索
- promotion_gate: 不适用（dropped，不进入 B2 materialization）
- open_questions: []
- acceptance_reviews:
  - reviewer: codebuddy-agent
  - mode: self-review
  - summary: 复核 B0 广搜、平台 open issue 治理表、覆盖者证据与 dropped 举证责任；确认本 raw 无 I-* owner 且诉求被 #5292 覆盖，dropped 合法；无门禁降级。
  - verdict: pass
- promoted_issue_id: N/A（dropped）
- promoted_issue_path: N/A（dropped）
- milestone: M-20261210T080546Z-A
- session_refs:
  - tool: codebuddy-cli
  - session_id: unavailable://session-not-exposed
  - jsonl_path: unavailable://session-not-exposed
  - role: worker
