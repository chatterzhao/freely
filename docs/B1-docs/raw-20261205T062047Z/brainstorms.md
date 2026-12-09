---
b1_id: B1-20261205T062047Z
phase_state: completed
source_raw: raw-20261205T062047Z
produced_candidate: C-20261205T062047Z-A
created_at: 2026-12-07
---

# B1_IBM: raw issue 终态处置引导不完整

## 0. 设计意图审计

### B0 前置：关键词广搜 + 多文档交叉
| 族 | 关键词 | 命中 |
|---|---|---|
| 字段名 | `phase_state` / `absorbed_into` / `closeout_note` / `completed_at` | LAWS.md:193-201；raw_metadata_contract.py |
| 机制名 | `promote-finalize` / `wt-close --platform-only` / `FREELY_SKIP_IBM_GATE` | issue-sync；B1 SKILL §0；AGENTS.md |
| raw key | `raw-20261201T063244Z` / `raw-20261205T062047Z` | 本 issue.md 备注 |
| 真源 | `docs/LAWS.md §2C` / `CONSTITUTION §11` / `PROJECT_INTENT` | 职责边界 |

三类分层：LAWS §2C 是当前权威真源；B1 SKILL §0 是执行引导；`raw_metadata_contract.py` 是实现细节。矛盾：§2C 列了 raw 三态语义但 prose 只定义 candidate 的 absorbed/dropped；B1 §0 只有二元决策，导致「评审后不做」时可能误用 doc-only 或直接关平台。

二元决策：继续——只补 LAWS §2C 的 raw 终态语义与 B1 §0 的三态引导，不改 CONSTITUTION/PROJECT_INTENT（§11.1/§11.2 已明确职责边界；PROJECT_INTENT 已委托 LAWS）。

### 外部锚点
- docs/CONSTITUTION.md §11.1「宪法仅定义循环边界与必须闭环，不定义产物模板、验收门细则或执行步骤」。
- docs/LAWS.md:193「raw issue `phase_state`: `proposed | absorbed | dropped`」；:201 candidate absorbed 定义。
- docs/system/workspace/skills/freely-doc-B1_IBM-execution/SKILL.md §0「二元决策：继续 / dropped」。
- docs/system/workspace/scripts/lifecycle/raw_metadata_contract.py 的终态字段要求。

判定：设计不完整（职责范围有，但 prose 未定义全）。影响面：LAWS §2C、B1 SKILL §0、部署后的 skill。

## 0.1 四问
Q1 治理元数据修复；Q2 与 raw_metadata_contract / issue-sync 共享职责，LAWS 拥有语义判定；Q3 无反设计；Q4 文档引导维度与门禁字段维度需一致，通过契约测试钉住。

## Decision: Option A（补 prose，不改宪法/意图）
## Candidate
- candidate_id: C-20261205T062047Z-A
- status: promoted
- milestone: M-20261205T062047Z-A
