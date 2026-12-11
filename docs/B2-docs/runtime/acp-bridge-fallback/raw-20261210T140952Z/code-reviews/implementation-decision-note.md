# Implementation Decision Note

- decision: v2 入口缺失时回退同文件 legacy 桥并输出可操作诊断，不再 SystemExit。
- why_this: v2 文件被 3a3eca930 刻意删除；SDK 可用但入口缺席是受支持状态；同文件已有可工作的 legacy 实现。
- alternatives: (1) 恢复历史 acp_bridge_v2.py —— 与重构意图相悖，否决；(2) 静默继续 —— 保留不可诊断性，否决。
- boundary: 仅改 acp-bridge.py 入口选路；不改 SDK 正常路径；不改显式 legacy 强制开关。
- residual_risk: legacy 桥为 JSON-RPC 手写实现，功能可能弱于 SDK v2；但至少恢复角色可用性且诊断可见。
