---
b1_id: B1-20261208T095542Z
phase_state: completed
source_raw: raw-20261208T095542Z
produced_candidate: C-20261208T095542Z-A
created_at: 2026-12-08
---
# B1_IBM: closeout gate unknown 语义 + test-evidence 路径误伤
## 0. 设计意图审计
### B0 前置
- 关键词族：unknown/debt → `raw_closeout_gate.py:90-111`；HARD_EXCLUDED → `quality/test-evidence.py:38/200`；sensitive paths → `:203`；issue-sync batch → `bin/issue-sync.d/cmd-batch.sh`。
- 三类分层：当前实现（bool 二态 + 子串匹配）/ 历史局部（raw-20261208T074051Z 引入 gate 时的简版）/ 权威恢复点（LAWS §79 stale 判定、findings missing/unknown 分层）。
- 矛盾清单：gate 注释「unreadable -> caller fails closed」把读取失败当 False，与 unknown/debt 契约冲突；HARD_EXCLUDED 子串 `runtime/` 命中 epic 目录名。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL1DX7 、https://github.com/chatterzhao/freely/issues/5027 ；证伪：受控实验 substring 命中 `docs/B2-docs/runtime/.../I-*.md`。
- 外部锚点：`test-evidence.py:200`「if any(x in path for x in HARD_EXCLUDED)」；`raw_closeout_gate.py:107`「unreadable -> caller fails closed」。
- 判定：bug（unknown 被降为事实 + 路径子串误伤）。
- 影响面：关单合法性判定、test-evidence stale 判定。
## 0.1 四问
Q1 治理元数据修复；Q2 与 issue-sync/test-evidence 共享，各自拥有最终判定；Q3 无反设计；Q4 判据从 bool 改三态、从子串改路径语义，不绕过门禁。
## Decision: 三态 PR 判定（None=unknown→debt 放行并告警）+ HARD_EXCLUDED 分段前缀 + sensitive glob 匹配。
## Candidate
- candidate_id: C-20261208T095542Z-A
- status: promoted
- milestone: M-20261208T095542Z-A
