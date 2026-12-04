# PRD — I-20261202T130058Z-A

## Goal
GitHub 写操作在弱令牌遮蔽强令牌、GraphQL 拒绝细粒度 PAT 时仍能无感成功。

## Scope
- 新增 `docs/system/workspace/scripts/sync/github_credential.py`：候选发现 + GraphQL→REST 降级 + 回执/诊断。
- `platform-adapter.py` 的 GitHubHandler issue/PR 写方法改走该模块。
- 新增回归测试 `tests/test-github-credential-fallback.py`。

## Non-goals
- 不改 Gitee 语义；不改凭据获取来源本身；不改 CI_CORE 成员名单。

## Acceptance
见 `verification/pre-tests.md` AT-001。回执必须命名实际凭据来源与通道，且不得包含 token 值。
