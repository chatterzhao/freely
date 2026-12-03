# Pre-Tests — I-20261202T130058Z-A
- issue_id: I-20261202T130058Z-A

## Acceptance Items

### acceptance-1
- id: AT-001
- requirement: 弱令牌遮蔽强令牌时，写操作自动探测到可用凭据并降级通道成功；回执含真实 credential_source/strategy 且不泄漏 token
- testing_layer: integration
- target_environment: test-pre-merge-20261202T130058Z-credential-discovery
- test_command: python3 docs/system/workspace/scripts/tests/test-github-credential-fallback.py
- expected_output: "SUMMARY: 7 ok, 0 failed"
- expected_RED_output: 实现前无 github_credential 模块，测试 import 失败 rc=1
- actual_RED_output: 060341Z 收口实证——keyring 细粒度 PAT 对 GraphQL createPullRequest 与 REST POST /pulls 均 403；pr-create-guarded rc=1
- actual_output: "test-pre-merge HEAD c015e995c：SUMMARY: 7 ok, 0 failed；test-gate TEST_STATUS=completed / TEST_EXIT_CODE=0（2026-12-03T07:14:18Z，EVIDENCE_SHA256=1720e4cc...）"
- red-green-status: green
- status: pass
- evidence_file: docs/B2-docs/platform/github-credential/raw-20261202T130058Z/verification/test-evidence/AT-001-credential-fallback.log
- promotion_gate: develop_merge
