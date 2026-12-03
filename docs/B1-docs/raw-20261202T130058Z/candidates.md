# Candidates — raw-20261202T130058Z

## C-20261202T130058Z-A

- source: docs/B1-docs/raw-20261202T130058Z/brainstorms.md
- promoted_issue_path: docs/B2-docs/platform/github-credential/raw-20261202T130058Z/issues/I-20261202T130058Z-A.md
- decision: accept
- design_verdict: 凭据发现机制缺失（弱令牌遮蔽强令牌，GraphQL 403 未自动降级）
- anchor_refs:
  - `docs/system/workspace/scripts/runtime/freely_user_env.py:28-45`
  - 平台 issue #4812 / IKZW6E 正文与用户评论
- acceptance_criteria:
  1. GH_TOKEN=弱令牌且 credentials.env 有强令牌时，单写操作成功，回执含实际 credential_source 与 strategy。
  2. GraphQL 权限失败自动尝试 REST；REST 成功即整体成功，不再向调用方抛 403。
  3. 全部候选失败时返回 partial/失败并逐候选逐通道列诊断，区分 permission 与 missing；诊断不含 token 值。
  4. CI_CORE 69 成员与断言不变。
