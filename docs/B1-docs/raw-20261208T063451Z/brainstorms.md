---
b1_id: B1-20261208T063451Z
phase_state: completed
source_raw: raw-20261208T063451Z
produced_candidate: C-20261208T063451Z-A
created_at: 2026-12-08
---
# B1_IBM: B0 平台 open issue 广搜与多 issue 治理
## 0. 设计意图审计（先于方案）
### B0 前置
- 关键词族：search-all / compile_search_intent → platform-adapter.py；B0 广搜 → freely-doc-B1_IBM-execution SKILL.md:71；平台搜索原语 → gitee-issue.py search；多 issue 治理 → candidate-recording.md。
- 三类分层：当前实现（本地广搜 + 按 raw-key 身份检索）/ 历史局部（人工 gh issue list）/ 权威恢复点（Gitee v5 搜索原语 raw-20261208T061941Z）。
- 矛盾清单：B0 只搜本地文档，平台 issue 靠人工罗列 → 漏掉已有 claim、重复立项；issue 描述被当事实而非待证伪断言。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL1AFO ；dry-run 实测两平台均 ok、17 命中、含自身 IL1AFO。
- 外部锚点：SKILL.md:71「关键词族表（≥3 组）」；gitee-issue.py search 契约（独立 repo/state 参数、裸 list、fail-closed）。
- 判定：设计不完整（缺平台维度与治理编排）。
## 0.1 四问
Q1 流程能力；Q2 与 search_raw_issue 共享平台读取，B0 拥有治理判定；Q3 无反设计（不新增强制字段门禁）；Q4 判据从「本地命中」扩展到「平台命中 + 三态治理」，不绕过门禁。
## 平台 open issue 广搜表（dry-run）
- 关键词 `B0 gitee`：gitee=ok，github=ok，17 命中；命中自身 IL1AFO（claim：B0 缺平台维度）；验证结果=支持。
- 多 issue 治理：IL03O7 / IL037W / IL067X / IL0H31 均为「平台配置/凭据」相邻 claim → 部分覆盖，保留各自 issue 并交叉引用；本 raw 不吸收它们。
## Decision: 实现平台无关检索意图编译 + 跨平台搜索原语，并把 B0 §0 扩展为平台广搜/claim/三态治理/治理动作追问。
## Candidate
- candidate_id: C-20261208T063451Z-A
- status: promoted
- milestone: M-20261208T063451Z-A
