# Implementation Decision Note: I-20261211T100443Z-A

## Decision
采纳 B1 Option B：运行时 fail-closed + 声明层诚实化 + 交接可观测；不适配 opencode/hwcloud 真实协议。

## Changes
1. `acp-bridge.py` + `acp_failclosed.py`（新模块）
   - `acp-bridge.py` 新增 `ACP_HANDSHAKE_TIMEOUT_SECS`（`FREELY_ACP_HANDSHAKE_TIMEOUT`，默认 15s），替换 initialize 固定 30s 超时；`start_server()` 握手失败与 `cmd_start()` 异常路径均调用 `fail_closed()`。
   - 新模块 `acp_failclosed.py` 承载 `record_acp_impl` / `write_owner_lane_handoff` / `kill_descendants` / `fail_closed`（幂等）：停线程、杀子进程及后代、关 stdin/PTY、删 pid/socket、清 pending、输出 `ACP_HANDSHAKE_FAILED` 诊断、写 `to=owner_lane` 交接记录。
   - 拆分原因：`acp-bridge.py` 原为 1000 行（file-size gate 的 error 阈值），新逻辑必须移到同目录兄弟模块而非绕过门禁；`acp-bridge.py` 现 978 行。
2. `harness_status.py`（`freely harness-status` 权威路径）
   - `capabilities_for()` 尊重 `acp.handshake_supported=false`：session_new/resume/fork 标 `unsupported` 并加 `acp_handshake=false`；`role_requirements()` 据此报 satisfied=false。
   - `enrich_role()` 增加可诊断 warning。
3. `tool-registry.toml`
   - claude/codex: `handshake_supported=true`；opencode/hwdevspace: `false`（附原因注释）。
4. 新增 RED→GREEN 回归测试两个：握手假死 fail-closed、能力声明降级。

## Invariants preserved
- claude-agent-acp / codex-acp 握手路径字节不变（仅超时常量与失败清场）。
- `acp_impl=legacy` / `fallback_to=legacy`（SDK 缺失时）既有诊断不变；握手失败时 `fallback_to=owner_lane` 是新语义。
- `pr-review-guarded` 的 manual_required 行为不变；仅新增交接记录数据源。

## Known follow-up
- `harness_config._capabilities()` 是第二套能力模型（`harness_select validate` 使用），当前未读 handshake_supported，仍可能报 hwdevspace satisfied。按项目「第二套语义」治理原则，已用 `freely feedback` 提 raw issue 单独跟踪，不在本 fix 内扩大 scope。
