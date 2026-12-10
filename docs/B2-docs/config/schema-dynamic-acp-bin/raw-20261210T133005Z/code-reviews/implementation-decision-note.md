# Implementation Decision Note — I-20261210T133005Z-A

## 决策
在 `config_schema.py` 增加 `DYNAMIC_ACP_BIN_KEY = re.compile(r"^FREELY_ACP_[A-Z0-9_]+_BIN$")`。未知顶层键检查中命中该模式时，按 str 类型校验后跳过 `unknown key` 判定；其它键维持原 fail-closed 路径。

## 理由
- 运行时按任意工具名派生 `FREELY_ACP_<TOOL>_BIN`，静态白名单天然无法穷举 overlay 工具。
- 不改 schema.yaml：`test-config-schema-validation.py` S4 断言固定键数（基线已因增长失败），加键会扩大既有失败面。
- str 类型仍严格校验，不放宽类型安全。

## 未做
- 不改运行时键派生逻辑。
- 不处理 ACP token/会话额度问题。
