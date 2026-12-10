# PRD: raw issue 创建后支持重分类 severity/kind

## Goal
给 `freely feedback` 增加受支持的重分类路径，使一条 raw issue 的 severity/kind 在创建后能经 CLI 一步同步到双平台 label 与 body meta 快照，且复用既有 fail-closed 语义。

## 模块
1. `docs/system/workspace/scripts/runtime/freely`：新增 `feedback relabel` 薄 dispatch + 参数解析（`--raw-key` 必填，`--severity P0|P1|P2` 与 `--kind fix|feature` 至少一个）。
2. `docs/system/workspace/scripts/sync/relabel_raw.py`（新增，核心逻辑外抽）：读平台 replica → 校验新 severity/kind → 复用 `platform-adapter.py` label 写入 + `feedback_edit_discovery.py` body meta 更新。
3. `docs/system/workspace/scripts/tests/test-feedback-relabel.py`（新增）：覆盖 create → relabel → 双平台 label 与 meta 快照一致回归。
4. `bin/check-runtime-size`：实现后必须净减或持平，不新增 monolith 净行。

## 实现顺序
RED（先写 `test-feedback-relabel.py` 确认失败）→ 实现 `relabel_raw.py` + `feedback relabel` dispatch → GREEN → test-pre-merge 验证 → PR → merge → wt-close。

## Dev-Loop Handoff
- pre-tests：`verification/pre-tests.md`（AT-001~AT-003）
- tasks：`verification/tasks.md`
- IDN：`code-reviews/implementation-decision-note.md`
- 不做：不包裹 `platform-adapter.py pull`（独立 follow-up）；不改 `feedback edit` 既有 title/body 断言；不新增 lifecycle 状态自动推进；不修 `platform-adapter.py search-all` 的独立 bug。