# PRD: dropped docs-only closeout lane

- issue_id: I-20261129T064402Z-A
- raw: raw-20261129T064402Z

## Goal

让 `phase_state=dropped` 的判定证据能够沿正常生命周期走完 `pr-create → pr-review → pr-merge → wt-close`，且不放过任何真实漂移、不伪造任何测试证据。

## 现状与缺口

`phase_gate.py:55-78` 已实现正确判据，`pr-create-guarded:62-65` 已接入。缺口集中在六处（详见 `docs/B1-docs/raw-20261129T064402Z/brainstorms.md` §0.2.2）：

| # | 位置 | 现状 |
|---|---|---|
| 1 | `raw-reconciliation-gate.py:94-103` | local 无 H1 → `missing_local_title` → exit 1 |
| 2 | `raw_reconciliation.py:192-204` | local ≠ 平台 → `content_diverged` |
| 3 | `pr-create-guarded:233-288` | 五阶段 review 签名缺失 → exit 1 |
| 4 | `pr-create-guarded:314-357` | 无 `test-gate.env` → exit 1 |
| 5 | `pr-review-guarded:206-266` | 无 I-* issue / `verification_artifact_dir` → exit 1 |
| 6 | `wt-close:612,650-661` | 相位只认 completed/absorbed；无 test 工位 → exit 1 |

## 实现方案

### 1. 单一真源 `docs/system/workspace/scripts/lifecycle/dropped_lane.py`

```python
GOVERNANCE_DOC_PREFIXES = (
    "docs/B1-docs/", "docs/B2-docs/", "docs/milestones.md",
    "AGENTS.md", "docs/system/workspace/agents/",
)
LANE_ABSORBED, LANE_DROPPED_DOCS_ONLY, LANE_DENY = "absorbed", "dropped-docs-only", "deny"

def read_phase_state(issue_file: Path) -> str        # frontmatter 解析，零依赖
def classify(phase: str, changed_paths: list[str]) -> tuple[str, str]
```

`classify` 语义与 `phase_gate.py:55-78` 完全一致（含错误文案），保证既有测试与调用方零感知。

### 2. `phase_gate.py` 改为消费方

```python
from dropped_lane import GOVERNANCE_DOC_PREFIXES, classify, read_phase_state
```
并以模块级名字重新导出 `GOVERNANCE_DOC_PREFIXES`，使 `tests/unit/t-phase-gate-01.sh:19-44` 的 `mod.GOVERNANCE_DOC_PREFIXES` 提取继续成立。

### 3. 副本对账支持 lane

`raw-reconciliation-gate.py` 新增 `--dropped-docs-only`：

- 该开关下 `local=None` 传参 → 跳过 local↔baseline 比较；
- 跳过 `missing_local_title` 检查；
- 平台间 facts（`missing_replica`、`non_canonical_title`、平台间 `content_diverged`）**不变**；
- receipt 增加 `"lane": "dropped-docs-only"` 以便审计。

`worktree-common.sh` 新增 `freely_wt_raw_closeout_lane <raw_key> [project]`：读 `docs/B1-docs/raw-<key>/issue.md` 的 `phase_state`，为 `dropped` 时返回 0；`freely_wt_assert_raw_reconciled_readonly` 在其返回 0 时追加 `--dropped-docs-only`。由此 pr-merge:808 / pr-review:195 / wt-close:603 三处**无需改动**即生效。

> 判据只看相位、不看 `git diff`：对账的职责是副本一致性，不是"是否夹带代码"（后者归 phase_gate / merge gate）。合并后 `develop...HEAD` 为空，若用 diff 判据会导致收口时失效。

### 4. `pr-create-guarded`

- Step 2c2：`_phase == dropped` 时 skip，输出 `[REVIEW-GATE] dropped docs-only closeout: phase review chain not applicable`。
- Step 2d：同上 skip，但**保留** `:296-308` 的 `.freely/run/workcell-state.env` tracked 守卫。
- Step 0c：`_phase == dropped` 时 skip dev↔test。

### 5. `pr-review-guarded`

- `_search_roots` 之后检测相位，`dropped` 时：
  - 跳过 I-* 发现与 `verification_artifact_dir` 格式校验；
  - `_verification_dir="docs/B1-docs/raw-${_raw_key}/code-reviews"`，`review_file` 落在该目录；
  - 仍走 ACP/manual reviewer，仍要求 `- verdict: pass`（lane 不等于免检）。
- `_update_issue_phase_state` 在无 I-* 文件时本就静默返回，无需改。

### 6. `pr-merge-guarded`

`:733` 的查找改为同时搜 `docs/B2-docs` 与 `docs/B1-docs`；`:740` 的 remote 查找按文件名 grep，天然覆盖，无需改。

### 7. `wt-close`

- `:612` 相位白名单加 `dropped`；
- `:650` 测试工位检查在 `phase_state == dropped` 时跳过（输出明确原因）；
- `--force` 路径零改动。

## 判据边界

1. 只读门禁 write-free：不建工位、不写平台、不自愈。
2. lane ≠ 免检：review verdict 仍是硬要求。
3. 平台间 facts 不降级。
4. absorbed / proposed 零行为变化。
5. dropped + 白名单外文件仍被 `phase_gate` / merge gate 拒绝。

## Dev-Loop Handoff

- 先写测试（RED），再实现（GREEN）。
- 测试文件：`docs/system/workspace/scripts/tests/test-dropped-lane.py`（新增）、`docs/system/workspace/scripts/tests/unit/t-phase-gate-01.sh`（扩展）。
- 不改 `test-wt-close-dropped-closeout.py`（`--force` 路径的既有断言必须保留）。
- 端到端验证在 test-pre-merge 工位执行。
