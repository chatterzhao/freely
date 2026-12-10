# Candidates

## C-20261210T083332Z-A: init 对宿主资产改为保留式写入

- candidate_format_version: v2
- title: freely init 不再破坏宿主项目的 ai-auth / hooksPath / hook 文件权限 / .gitignore
- status: promoted
- design_verdict: 实现偏差（非破坏性 init 的设计意图已确立，四条写入路径未遵守）
- anchor_refs:
  - docs/system/workspace/scripts/runtime/freely:1234（ensure_repo_hooks_enabled_or_fail）
  - docs/system/workspace/scripts/runtime/freely:6209（sync_repo_hook_assets_from_source）
  - docs/system/workspace/scripts/runtime/freely:21654（ai-auth / .gitignore init 段）
  - docs/B1-docs/raw-20261208T155032Z/brainstorms.md（非破坏性 init 既有设计）
- decision_reason: 按资产类型做最小侵入的保留式写入，与既有原子 hook 复制设计同源；范围收窄到当前源码仍成立的四条路径，不重复实现已修复的 .gitignore 追加逻辑
- next_action: B2 物化 I-20261210T083332Z-A；pre-tests 覆盖 ai-auth 已存在保留、hooksPath 自定义值保留、非 hook 文件权限保留、--force 下 .gitignore 备份+追加；dev 修改 init 四个写入点并在 dogfood-freely 上实跑验证
- revisit_trigger: 若 gate 报字段缺失回 B1 补齐；若发现某条写入路径已在 develop 修复，收窄 scope 并重评；若 dogfood-freely 实测出现新的破坏面，回 B1 增补 anchor
- acceptance_criteria:
  - `.freely/ai-auth/` 已存在时 init 不删除、不覆盖其中任何文件
  - 宿主已有 `core.hooksPath` 非 `.githooks` 时不被静默覆盖，且有明确告警
  - 非 git 目录 init 给出可执行指引而非裸 `exit 1`
  - `.githooks/` 下非 hook 文件（如 `.gitignore`）保持原权限，hook 脚本仍可执行
  - `--force` 时既有 `.gitignore` 先备份再只追加缺失规则，原内容不丢失
  - 无 `--force` 且 `.gitignore` 已有 `.freely/` 时的既有追加/跳过行为不变
  - 在 dogfood-freely 实跑 `freely init`，上述资产均保留
  - 新增 RED 测试在修复前失败、修复后通过
- promotion_gate: B1 判定继续（无覆盖者）；scope 已按当前源码收窄；acceptance review verdict=pass
- open_questions: []
- acceptance_reviews:
  - reviewer: manager-self-review
  - mode: fresh-process
  - summary: 直读 runtime/freely 四处写入点，与 raw issue 基于旧 HEAD 的描述交叉核对，确认 .gitignore 追加已修复、其余三条仍成立；平台 search-all 显示命中 issue 均为部分覆盖而非重复
  - verdict: pass
- promoted_issue_id: I-20261210T083332Z-A
- promoted_issue_path: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/issues/I-20261210T083332Z-A.md
- milestone: M-20261210T083332Z-A
- session_refs: []
