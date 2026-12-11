---
candidate_id: C-20261210T080526Z-A
status: promoted
source_raw: raw-20261210T080526Z
created_at: 2026-12-11
milestone: M-20261210T080526Z-A
---

## C-20261210T080526Z-A: wt-adopt-pr 拆分工具根与项目根并补 E2E 测试

- candidate_format_version: v2
- title: 修复 wt-adopt-pr 默认 ROOT_DIR 层级与双根混淆，支持用户项目场景
- status: promoted
- design_verdict: bug（实现偏差）— ROOT_DIR 退级错误且双根未拆分（与 brainstorms.md §0 判定一致）
- anchor_refs:
  - docs/system/workspace/scripts/worktree/wt-adopt-pr:11（默认 `../../../..` 落到 docs/，且 ROOT_DIR 双语义）
  - bin/freely（wt-adopt-pr 分发未注入 FREELY_ROOT）
  - docs/system/workspace/scripts/worktree/wt-create:330（`ROOT_DIR="$(git rev-parse --show-toplevel)"` 正确项目根模式）
  - docs/system/workspace/scripts/runtime/freely:32（`SELF_ROOT` 5 级相对定位）
  - docs/system/workspace/scripts/tests/test-wt-adopt-pr.py:104（`FREELY_ROOT=str(self.project)` 盲区）
- decision_reason: 拆分工具根（SELF_ROOT/FREELY_ROOT）与项目根（cwd git 根），两处分别使用；补分离场景 E2E 测试；命名向 raw-20261210T102417Z 的 freely_root/dev_project_root 约定对齐但不做全仓重命名。
- next_action: 进入 B2 物化 I-* 与 pre-tests；dev 实现根拆分与 E2E 测试，RED→GREEN。
- revisit_trigger: 若全仓根命名统一（#5292）先行落地，需确认本命令的 SELF_ROOT/DEV_PROJECT_ROOT 与 freely_root/dev_project_root 对齐后再合并，避免二次分叉。
- acceptance_criteria:
  - 生产调用链（经 bin/freely）中工具文件从安装根解析，不再落到 `<root>/docs/bin/freely`。
  - 用户项目场景（工具根 ≠ 项目根）中 worktree 建在项目根旁，`.freely` 本地状态写项目根。
  - doing claim / duplicate PR / base lane / unpushed divergence 四类 gate 全部保留且测试通过。
  - 自举场景（工具根 == 项目根）继续通过。
  - 新增 E2E 测试在修复前 RED、修复后 GREEN。
- promotion_gate: B1 §0 判定为 bug 且有 5 处锚点；测试可锁定根解析与用户项目场景；与 #5292 依赖排序明确，不重叠全仓重命名。
- open_questions:
  - #5292（全局根命名统一）与本 raw 为依赖排序关系 → 治理动作：本 raw 先行并采用兼容命名；#5292 后续统一时不重复修本命令。
- acceptance_reviews:
  - reviewer: reviewer_01
  - mode: plan-subagent
  - summary: B0 判定「bug（实现偏差）」有脚本/调用方/正确模式/测试盲区四类锚点支撑；拆分双根与补 E2E 的方向能直接证伪根混淆；所有 gate 保留，不放宽。
  - verdict: pass
- promoted_issue_id: I-20261210T080526Z-A
- promoted_issue_path: docs/B2-docs/worktree-lifecycle/wt-adopt-pr/raw-20261210T080526Z/issues/I-20261210T080526Z-A.md
- milestone: M-20261210T080526Z-A
- session_refs: []
