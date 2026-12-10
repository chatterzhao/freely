# PRD: freely init 对宿主资产改为保留式写入

- issue_id: I-20261210T083332Z-A
- raw: raw-20261210T083332Z

## Goal

`freely init` 是在宿主项目上落地 Freely 能力的入口。当前实现对四类宿主资产做无告警破坏性写入，破坏用户既有配置。目标是把这些写入改为保留式：宿主已有的文件/配置/权限在 init 后仍然存在且未被静默改变。

## 用户场景

开发者在已有项目（dogfood 示例：活动扫码签到项目）上运行 `freely init` 接入 Freely。该项目已有自定义 `.gitignore`、已配置好的 `.freely/ai-auth/` slot、自定义 `core.hooksPath`、以及 `.githooks/` 下的说明文件。init 之后这些资产必须保持原样，同时 Freely 必需配置（缺失时）仍要落地。

## 实现方案

1. `ensure_repo_hooks_enabled_or_fail`：读取 `core.hooksPath`。为空 → 设置 `.githooks`；已是 `.githooks` → no-op；其他值 → 保留并 `log_warn` 提示手动迁移；非 git 目录 → 输出「先 git init / 指定正确项目路径」的可执行指引，返回明确失败而非裸 `exit 1`。
2. `sync_repo_hook_assets_from_source`：保留临时目录原子替换；chmod 循环改为只处理 hook 脚本（无扩展名且位于 `.githooks/` 根层的文件，或 manifest 显式声明的可执行 hook），其他文件保留原权限。
3. init 主流程 ai-auth 段：`[[ -d "$_ai_auth_dst" ]]` 时跳过并 `log_info`，只缺失时 `cp -r`。
4. init 主流程 `.gitignore` 段：`--force` 且文件已存在时，先备份到 `.gitignore.freely.bak.<UTC timestamp>`，再复用既有「追加缺失规则」逻辑，不整体重写。

## Dev-Loop Handoff

- 按 B2 `verification/pre-tests.md` 逐条执行 RED → 实现 → GREEN。
- 单元测试：`docs/system/workspace/scripts/tests/unit/test-init-nondestructive.py`。
- 端到端：在 test-pre-merge 工位对 dogfood-freely 的临时副本运行 init 并断言宿主资产保留。
- 实现提交信息须带 `raw-20261210T083332Z`。
