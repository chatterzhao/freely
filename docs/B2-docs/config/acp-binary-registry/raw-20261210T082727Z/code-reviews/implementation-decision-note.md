---
issue_id: I-20261210T082727Z-A
issue_path: docs/B2-docs/config/acp-binary-registry/raw-20261210T082727Z/issues/I-20261210T082727Z-A.md
phase_state: completed
---

# Implementation Decision Note: I-20261210T082727Z-A

- issue_id: I-20261210T082727Z-A
- issue_path: docs/B2-docs/config/acp-binary-registry/raw-20261210T082727Z/issues/I-20261210T082727Z-A.md

## Implementation Decision Note

- decision: ensure-acp-binary source paths.sh 并用 freely_tool_registry_path / freely_tool_registry_query_path 解析 registry 与 query 路径；freely 调用方捕获 stderr 写入 WARN；case 增加 MINGW/MSYS/CYGWIN 的 windows-gnu triplet；download_version 缺失时不再被 set -e 中断。
- why_this: paths.sh 是 #4154 确立的唯一路径真源，主程序已对齐而本脚本漏改；吞掉 stderr 掩盖真实根因；Windows triplet 缺失导致下载 404。四者是同一条 ACP binary 发现链路的实现残留。
- alternatives_considered: 在 runtime 目录复制 tool-registry.toml（制造第二真源，#4154 禁止）；仅文档说明手工设置 FREELY_ACP_*_BIN（不修根因）。
- boundary_non_goals: 不改 ACP SDK 安装逻辑、缓存布局；不在本 issue 实装 hwcloud/opencode adapter。
- residual_risk: root 推导依赖脚本固定位于 <root>/docs/system/workspace/scripts/runtime/；测试已断言该路径关系并覆盖 dry-run 端到端。
