# PRD: ACP binary 发现链路修复

- issue_id: I-20261210T082727Z-A
- source_raw: raw-20261210T082727Z

## 目标
让 `ensure-acp-binary` 使用与 `freely` 主程序一致的路径真源（`paths.sh` accessor），让失败可见，并覆盖 Windows 平台，从而让 manager/worker/reviewer 的 ACP 配置能在各平台走通。

## 非目标
- 不新增第二份 tool-registry.toml 副本（#4154 明确禁止）。
- 不改变 ACP binary 的下载协议与缓存布局。
- 不在本 issue 内实装 hwcloud/opencode 的 ACP 接入（属 dogfood 验证范围）。

## 用户故事
作为 Freely 运行时，我需要 ACP binary 发现链路使用唯一路径真源并报告真实错误，这样 ACP 工具初始化不会被静默跳过，Windows 上也能正确下载。

## 验收标准
1. `ensure-acp-binary` 不再出现字面 `SCRIPT_DIR/tool-registry.toml`，改为 source `paths.sh` 并调用 accessor。
2. `freely` 调用 ensure-acp-binary 时不再用 `2>/dev/null` 丢弃 stderr，失败信息进入日志。
3. `uname -s` 为 MINGW/MSYS/CYGWIN 时 TRIPLET 不为 `unknown`。
4. 单元测试在基线为 RED、修复后为 GREEN，输出 `SUMMARY: N ok, 0 failed`。

## 风险
- 跨平台门禁（check-cross-platform）可能对 shell case 模式有新规则，需先跑门禁。
