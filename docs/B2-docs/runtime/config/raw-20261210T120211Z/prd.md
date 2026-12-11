# PRD: I-20261210T120211Z-A

## 一句话

迁移后的项目不再因 config.toml 里失效的 PROJECT_ROOT 而让所有读配置命令硬失败。

## 用户场景

作为使用 Freely 管理项目的开发者，当我把项目目录整体迁移（mv / cp / 跨 codespace 恢复）后，执行 `freely doctor` / `freely live-status` 应该可用，而不是只能用手工改配置来解锁。

## 功能需求

- FR1：`load_config` 在 PROJECT_ROOT 目录不存在时，调用受控修复 helper。
- FR2：helper 用 `--project` 解析出的真实目录修正 config.toml（走 `freely_config.py upsert`）。
- FR3：每次修复写一条审计记录（from/to/reason/timestamp）。
- FR4：健康配置零写入；修复失败保留原失败行为。
- FR5：错误提示包含正确路径。

## 非功能需求

- 跨平台：不使用 bash/UTF-8/lock 相关反模式（见 CROSS_PLATFORM_CONTRACT）。
- 可测：helper 三分支可单测；端到端用真实迁移项目验证。
- 文件规模：新增 helper ≤ 200 行。`load_config` 仅加钩子，不膨胀。

## 验收映射

见 `verification/pre-tests.md` AT-001..AT-003。
