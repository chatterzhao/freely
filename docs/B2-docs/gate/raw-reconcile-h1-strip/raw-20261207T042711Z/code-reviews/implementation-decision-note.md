# Implementation Decision Note — I-20261207T042711Z-A

- issue_id: I-20261207T042711Z-A

## Implementation Decision Note

- decision: raw_reconciliation.py 内联 `_strip_local_h1`，`_body` 在 frontmatter 处理后调用。
- why_this: 与 platform_body 的 strip_local_h1 语义对齐，最小且保持 dependency-free，不 import issue_create_contract（避免 yaml import 链）。
- alternatives_considered: (1) import strip_local_h1——引入 yaml import 链，破坏纯函数定位；(2) feedback 不写 H1——改写路径且 H1 有意保留。
- boundary_non_goals: 不 import 新依赖；不改 platform_body；真 body 分歧检出不削弱。
- residual_risk: 若分母另有 strip_repeated_header 幂等需求，后续评估抽共享 helper。
- verdict: pass