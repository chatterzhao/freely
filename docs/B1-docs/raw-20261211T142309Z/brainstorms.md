---
b1_id: B1-20261211T142309Z
phase_state: completed
source_raw: raw-20261211T142309Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL28N3
produced_candidate: C-20261211T142309Z-A
created_at: 2026-12-11
---

# Brainstorms — raw-20261211T142309Z

## 0. 设计意图审计（先于方案）

Decision: 继续，单一 candidate C-20261211T142309Z-A，修复两处平台硬编码。

证据：https://gitee.com/zhaoquan/freely/issues/IL28N3 ；对照 `pr-merge-guarded` Local↔Remote sync 段与 `raw_closeout_gate._open_pr_to_develop`（原仅 `gh pr list`，gitee open PR 不可见）。

B0 广搜命中：`docs/system/workspace/scripts/runtime/platform-roles.sh`（已有 `freely_platform_primary` / `freely_platform_code_remotes`）；`platform-adapter.py` 已有 `pr_open_check` 平台中立入口（`pr-open-check` action）。结论：能力已存在，未被两处 gate 消费，属实现未完成。

证伪：若两处 gate 本就平台中立，则本 issue 无效；实测 gitee-primary + github intake 配置下受控合并三次被阻断，证伪不成立。
