# Implementation Decision Note — I-20261202T130058Z-A

- issue_id: I-20261202T130058Z-A

## Implementation Decision Note

- decision: 新增独立 `github_credential.py` 模块，按 env → credentials.env → keyring 顺序探测凭据候选，对每个候选先 GraphQL、权限/超时失败自动降级 REST；GitHubHandler 的 issue/PR 写方法统一委托该模块。
- why_this: 凭据位置与能力无关，`gh` 按自身优先级选单个 token 会让弱令牌静默遮蔽强令牌；单一钉 token（093053Z）无法覆盖用户把强令牌放在 env 或 keyring 的场景。按「候选 × 通道」遍历、首个成功即返回，才能做到调用方无感。
- alternatives_considered: 只钉 GITHUB_ACCESS_TOKEN（否决：单来源，仍不满足自动探测）；让调用方捕获 403 后手工重试（否决：非无感）；把 REST 降级内联进每个写方法（否决：重复语义、易漂移）。
- boundary_non_goals: 不改 Gitee 语义；不改凭据获取来源本身；不改 CI_CORE 名单与断言；诊断只含来源标签不含 token 值。
- residual_risk: REST 无对应端点的操作（issue/comment 删除）保持原路径；弱令牌仍会被先尝试一次，但失败不产生副作用；REST 成功时回执解析依赖 GitHub 返回 JSON，已按 status 区分处理。
- verification: 回归测试 7/7（弱令牌 403 后由配置令牌经 REST 成功）；真实平台探针回执 `credential_source=credentials.env:GITHUB_ACCESS_TOKEN, strategy=graphql`；AT-001 详见 verification/pre-tests.md。
