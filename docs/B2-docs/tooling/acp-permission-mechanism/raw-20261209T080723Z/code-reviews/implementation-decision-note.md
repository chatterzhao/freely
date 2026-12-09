# Implementation Decision Note — I-20261209T080723Z-A

- issue_id: I-20261209T080723Z-A
- issue_path: docs/B2-docs/tooling/acp-permission-mechanism/raw-20261209T080723Z/issues/I-20261209T080723Z-A.md

## Implementation Decision Note
- decision: 运行时按 registry `permission.mechanism` 判定是否调用 `session/set_mode`：freely 启动时读取该字段并传 `--permission-mechanism`，acp-bridge 以 `should_set_mode(mechanism, acp_bin)` 分派，缺省回退旧 binary 名判定；同时删除死字段 `bridge_socket_suffix`（tool-registry.toml 与 .example 各 4 处）。
- why_this: 配置声明与消费端断裂是本 issue 根因；qoder 类 ACP 实测支持 session/set_mode 却因 binary 名硬编码被静默跳过。声明式 mechanism 让自定义工具零源码接入；bridge_socket_suffix 与 base_tool socket 命名重复，保留只会制造双源。
- alternatives_considered: (a) 移除全部死字段——丢 qoder 能力，否决；(b) 两字段都接线——socket 命名双源冲突且无用户诉求，否决；(c) bridge 自行读 registry——破坏单职责与路径依赖，否决。
- boundary_non_goals: 不改 tool-registry-query.py 的 overlay 合并语义；不改 ACP_PERMISSION_MODE 取值来源（仍由 env 决定，自定义 mode id 通过 CLAUDE_CODE_PERMISSION_MODE 传入）；不改 socket 命名；不放宽任何门禁。
- residual_risk: overlay 把 mechanism 配成未知值（如 typo）时按"不发 RPC"静默处理；未来可加 warn logging。mode id 的 registry 声明式映射留给后续能力扩展。
- test_gate_note: 4 条 AT 由 test-permission-mechanism-wiring.py 覆盖（RED 0 ok/4 failed → GREEN 4 ok/0 failed），test-pre-merge 工位 merge 后重跑全绿；check-cross-platform 通过。
