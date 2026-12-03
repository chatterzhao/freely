# Implementation Decision Note — I-20261202T130058Z-A

- decision: 用独立 `github_credential` 模块承载候选探测与通道降级，GitHubHandler 写方法统一委托。
- why: 凭据位置多样且与能力无关；单一钉 token（093053Z）无法覆盖 env/keyring 强令牌场景。按「候选 × 通道」遍历、首个成功即返回，才能做到调用方无感。
- alternatives: 只钉 GITHUB_ACCESS_TOKEN（否决：单来源）；让调用方手工重试（否决：非无感）。
- boundary: 不改 Gitee；不改凭据来源本身；诊断只含来源标签不含 token 值；CI_CORE 不变。
- residual_risk: REST 降级在缺少对应 REST 端点的操作（如 issue/comment 删除）上不可用，该类操作保持原路径；弱令牌仍会被先尝试一次，但未成功不产生副作用。
