# Implementation Decision Note — I-20261209T104351Z-A

- issue_id: I-20261209T104351Z-A

## Implementation Decision Note

- decision: 抽 `platform_issue_raw_key(title)` 纯函数，按标题前缀判身份；4 处 body 扫描调用统一替换。
- why_this: 身份应只来自稳定标题前缀（与 `is_identity_title` 一致）；body 里的 raw 引用是内容，误作身份会错绑 `[I-*]`。最小改动且可单测。
- alternatives_considered: (A) 只删 body 拼接但保留裸 `extract_raw_key`——无 `[I-*]` 显式语义，且 `[I-*]` 标题若含 raw 仍可能误判；(B) 大改 scan 索引结构——过度。选标题前缀显式判定。
- boundary_non_goals: 不回退扫 body；不改本地 docs raw/linked 识别；不改平台 API。
- residual_risk: 无前缀旧标题仍靠 raw-* 文本回退，极少数歧义标题可能命中，但保持既有兼容行为。
