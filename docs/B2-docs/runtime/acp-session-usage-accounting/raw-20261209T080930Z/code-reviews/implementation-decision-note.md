# Implementation Decision Note — I-20261209T080930Z-A

- issue_id: I-20261209T080930Z-A
- issue_path: docs/B2-docs/runtime/acp-session-usage-accounting/raw-20261209T080930Z/issues/I-20261209T080930Z-A.md

## Implementation Decision Note
- decision: 新增 `runtime/acp_usage.py` 作为 usage 键名的唯一真源；`acp-bridge._track_context_ratio` 与 `run-acp-prompt.send_prompt` 均改为经 `normalize_usage()` 读取，不再各自维护别名表。
- why_this: 两处读取点原本各写一套 snake_case/OpenAI 别名，camelCase 无路径；单一规范化器可一处穷举三族命名、两处复用，避免第二份别名表漂移；不引入 registry 配置面，规避 IL1N3V 已暴露的「声明了但运行时零读取」死配置风险。
- alternatives_considered: (a) registry `usage.field_map` 声明式读取——可表达任意新风格但新增第二套真源与验证责任，留作后续能力扩展；(b) 仅在两处各补 camelCase 候选（raw 最低方案）——改动最小但两份别名表必然漂移、无法单点穷举测试。
- boundary_non_goals: 不改 `runtime/freely` 的 jsonl token_count 读取；不引入 registry 配置面；不改 ratio 阈值/轮转判定语义；不放宽任何门禁。
- residual_risk: 未来出现第四种命名风格时需扩展 `USAGE_ALIASES`；`total_tokens` 由 input+output 推导是下界估计（真实 total 可能含缓存 token），但仅用于缺失时的兜底，不改变有显式 total 的行为。
- test_gate_note: core-runtime 改动由 `unit/t-acp-usage-field-names-01.sh` 覆盖（unit gate）；`test-acp-session-routing.py all` 19 ok 回归通过。基线 3 个 unit 失败（t-bin-projection-01 / t-comment-root-01 / t-runtime-unbound-locals-01）在 develop 上同样失败，非本分支引入。
