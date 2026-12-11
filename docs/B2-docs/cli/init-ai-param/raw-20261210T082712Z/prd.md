# PRD: init --help 与缺参提示修复

- issue_id: I-20261210T082712Z-A
- source_raw: raw-20261210T082712Z

## 目标
让 `init help` 使用与 `freely` 主程序一致的路径真源（`init 参数解析` accessor），让失败可见，并覆盖 全局 usage 平台，从而让 manager/worker/reviewer 的 ACP 配置能在各平台走通。

## 非目标
- 不新增第二份 tool-help 文本.toml 副本（#4154 明确禁止）。
- 不改变 init CLI help 的下载协议与缓存布局。
- 不在本 issue 内实装 hwcloud/opencode 的 ACP 接入（属 dogfood 验证范围）。

## 用户故事
作为 Freely 运行时，我需要 init CLI help 发现链路使用唯一路径真源并报告真实错误，这样 ACP 工具初始化不会被静默跳过，全局 usage 上也能正确下载。

## 验收标准
1. `init help` 不再出现字面 `SCRIPT_DIR/tool-help 文本.toml`，改为 source `init 参数解析` 并调用 accessor。
2. `freely` 调用 init help 时不再用 `2>/dev/null` 丢弃 stderr，失败信息进入日志。
3. `uname -s` 为 缺参/MSYS/CYGWIN 时 TRIPLET 不为 `unknown`。
4. 单元测试在基线为 RED、修复后为 GREEN，输出 `SUMMARY: N ok, 0 failed`。

## 风险
- 跨平台门禁（check-cross-platform）可能对 shell case 模式有新规则，需先跑门禁。
