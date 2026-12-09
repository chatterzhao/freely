# Implementation Decision Note — I-20261209T104345Z-A

- issue_id: I-20261209T104345Z-A
- issue_path: docs/B2-docs/ibm/scan-platform-adapter/raw-20261209T104345Z/issues/I-20261209T104345Z-A.md

## Implementation Decision Note

- decision: 平台读通道三处 record 构造统一补 `labels`（小写规范化），scan 新增纯函数按标签过滤；默认排除 doing，显式 `--label` 覆盖。
- why_this: doing 身份真源是 labels（platform-adapter doing_status）；读通道与写通道字段一致，过滤纯函数可单测，一次读取不增加 API 调用。
- alternatives_considered: (A) scan 侧对每个候选 fetch_issue 取 labels——放大 API 与限流，否；(B) 在 issue-sync 侧过滤——越界，候选选取不属于 issue-sync；(C) 硬编码只排除 doing 不做 --label——不满足 raw 验收显式标签要求。
- boundary_non_goals: 不改 Gitee API 语义/20 页上限；不改 platform_state 与副本门禁；默认过滤只影响 scan 候选。
- residual_risk: Gitee/GitHub label 载荷形态不同（字符串 vs 对象），已用规范化函数覆盖；未知形态退化为字符串。
