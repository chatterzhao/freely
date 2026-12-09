# PRD — acp.args 多元素分隔符统一

## Goal

让 `acp-tool-config.toml` 契约声明的多元素 `acp.args` 真正生效：查询层输出与运行时空白拆分协议一致，需要两个以上启动参数的 ACP 工具可纯配置接入。

## 实现方案

1. `docs/system/workspace/scripts/runtime/tool-registry-query.py`：list 字段输出由 `",".join(str(v) for v in value)` 改为 `" ".join(str(v) for v in value)`。
2. `docs/system/workspace/scripts/tests/test-acp-tool-config.py`：新增 TC 验证多元素 `acp.args` 输出为空白分隔；保留原有单元素用例作回归。

## Dev-Loop Handoff

- owner issue: `I-20261209T080618Z-A`
- pre-tests: `docs/B2-docs/config/tool-registry/raw-20261209T080618Z/verification/pre-tests.md`
- RED：`python3 docs/system/workspace/scripts/tests/test-acp-tool-config.py` 必须先失败（多元素用例输出逗号串）
- GREEN：同命令必须全绿；再在 test-pre-merge 工位跑 `bin/test-all` 相关子集
- 边界：不在 `freely` / `acp-bridge.py` 写任何改动
