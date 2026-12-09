# PRD: registry permission.mechanism 运行时接线 + bridge_socket_suffix 移除

## Goal

让 `permission.mechanism` 成为真实运行时契约：自定义 ACP 工具在 overlay 声明 `session_set_mode` 后，bridge 在 `session/new` / `session/resume` 后确实发起 `session/set_mode`，无需改源码；同时清除零读取的 `bridge_socket_suffix`。

## 实现方案

1. `runtime/freely` bridge 启动：读取 `permission.mechanism`，非空追加 `--permission-mechanism`。
2. `runtime/acp-bridge.py`：新增 `permission_mechanism` 构造参数与 `_should_set_mode` 判定；两个 session 方法改判新属性；保留 binary 名回退。
3. `tool-registry.toml` / `.example`：删除 `bridge_socket_suffix` 4 处。

## Dev-Loop Handoff

- 测试先行：`docs/system/workspace/scripts/tests/test-permission-mechanism-wiring.py` 覆盖 4 条 AT，先证 RED。
- 实现仅改 4 个文件（freely / acp-bridge.py / tool-registry.toml / tool-registry.toml.example）。
- GREEN 后在 test-pre-merge 工位重跑同一组 pre-tests。
