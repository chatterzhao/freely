# PRD: acp-bridge 入口缺失回退

## Goal
让 `acp-bridge.py` 在「ACP SDK 可导入但 `acp_bridge_v2.py` 不存在」这一受支持状态下回退到同文件 legacy 桥，而不是静默 SystemExit。

## 实现方案
1. `acp-bridge.py`：v2 缺失时 `_record_acp_impl("legacy", "sdk_v2_entry_missing", fallback_to="legacy", unavailable=True)`，输出 stderr 诊断（含 `FREELY_ACP_LEGACY_FALLBACK` 提示），随后继续进入 legacy 分支。
2. 保留 `ACP_SDK_V2_MISSING` 作为 error_code 供观测，不再作为静默终止原因。
3. 新增 RED/GREEN 回归测试。

## Dev-Loop Handoff
- 入口点选路逻辑为本 raw 唯一代码改动面。
- pre-tests 定义 RED（修复前 SystemExit）与 GREEN（回退 + 诊断）。
