# PRD: test-gate docs-only moving-target tolerance
- issue_id: I-20261211T171340Z-A
## Goal
并行 dogfood 下 docs-only 上游推进不再使 test-gate 证据过期、wt-close 不再永久阻塞，同时不放宽代码一致性门禁。
## 实现方案
1. bin/test-gate _assert_upstream_aligned：behind>0 时 git diff --name-only HEAD..remote/base，过滤 ^docs/；空则打印 docs-only 并 return 0。
2. 非空（代码 delta）仍走原 FAILED 分支。
3. 测试 test-test-gate-upstream-alignment 加 docs-only 用例；RED fail → GREEN 3 ok；fail-closed 33 ok 回归。
## Dev-Loop Handoff
- 改动：bin/test-gate + test-test-gate-upstream-alignment.py
- RED→GREEN：新增用例 RED fail（旧实现严格相等）；GREEN 3 ok
- 边界：不伪造 EVIDENCE_HEAD；代码 delta 仍对齐
