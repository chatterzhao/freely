# PRD — I-20261201T072440Z-A

## Goal

消除 `docs/B1-docs/ISSUES.md`（issue-index 生成缓存）导致的 `pr-merge-guarded` 收尾 clean 检查误判阻断，同时不放宽真实未提交文件的拦截。

## 实现方案

1. `.gitignore` 的「Caches and temp dirs」段，紧跟 `docs/B1-docs/.scan-state` 增加 `docs/B1-docs/ISSUES.md`。
2. 新增回归测试 `docs/system/workspace/scripts/tests/test-generated-cache-ignored.sh`，含 at-001/at-002/at-003 三个 case。
3. 不修改 `docs/system/workspace/scripts/worktree/pr-merge-guarded` 的判定逻辑（其 `--exclude-standard` 天然尊重 .gitignore）。

## Dev-Loop Handoff

- 改动文件：
  - `.gitignore`
  - `docs/system/workspace/scripts/tests/test-generated-cache-ignored.sh`（新增）
- RED：先运行测试脚本，at-001/at-002 应为 FAIL（未忽略），at-003 应 PASS（安全断言）。
- GREEN：加 .gitignore 后三断言全 PASS。
- 验收见 `verification/pre-tests.md`。
