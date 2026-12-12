# PRD: GREEN 阶段 skill 命名对称化 (I-20261212T081731Z-A)

## Goal
GREEN 阶段 skill 与 RED 对称命名 `freely-test-GREEN-execution`，消除名实不一致的认知负担。

## 实现方案
1. `git mv` skills/freely-test-execution → skills/freely-test-GREEN-execution。
2. 全仓库 token 替换 `freely-test-execution` → `freely-test-GREEN-execution`（RED 名不受影响）。
3. 同步 skill-map.yaml（key + `"green"` 映射 + keep_separate）、AGENTS.md、agents/*、workflow 全链路、three-loop、runtime 脚本、worktree 脚本、templates、历史文档表述。
4. 保持 `bin/check-skill-frontmatter` 通过；历史 `.log` 证据不改。

## Dev-Loop Handoff
- 测试：verification/pre-tests.md（test-green-skill-rename.sh）。
- 边界：纯重命名，不改职责/loop/产物格式。
- 完成判据：test-green-skill-rename.sh 输出 ALL_PASS。
