# Implementation Decision Note — I-20261210T133005Z-A

- issue_id: I-20261210T133005Z-A
- decision: 在 config_schema.py 增加 DYNAMIC_ACP_BIN_KEY = re.compile(r"^FREELY_ACP_[A-Z0-9_]+_BIN$")；未知顶层键检查命中该模式时按 str 类型校验后跳过 unknown-key 判定，其余未知键维持 fail-closed。
- why_this: 运行时按任意工具名派生 FREELY_ACP_<TOOL>_BIN 键（runtime/freely:14755,21514），静态白名单天然无法穷举 overlay 自定义工具；模式校验是覆盖所有自定义工具的最小改动。
- alternatives_considered: (1) 在 schema.yaml 加 FREELY_ACP_HWCLOUD_BIN —— 只修一个工具且改动键数影响既有测试；(2) 关闭 schema 校验 —— 破坏 fail-closed。两者均否决。
- boundary_non_goals: 不改 schema.yaml 键声明；不改运行时键派生逻辑；不放宽非匹配未知键与类型错误；不处理 ACP token/会话额度问题。
- residual_risk: 模式允许任意而非已注册工具的 bin 键（与运行时动态派生一致）；该键仍强制 str 类型，无代码执行风险。
