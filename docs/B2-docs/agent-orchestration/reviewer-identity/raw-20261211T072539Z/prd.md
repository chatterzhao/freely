# PRD: 迁移后 pr-review 身份解析 fallback 到项目根

- issue_id: I-20261211T072539Z-A
- source_raw: raw-20261211T072539Z

## Goal

项目路径迁移后，`.freely/config.toml` 的 `FREELY_HOME` 仍指向旧绝对路径，且 `wt-create` 只 link 未 copy `agent-table.toml`（link 目标失效）。`pr-review-guarded` 的 reviewer/manager 身份解析因此 fail-closed，阻塞整个 guarded PR lifecycle。目标：解析侧在 FREELY_HOME 失效时 fallback 到 PROJECT_ROOT 的 agent-table.toml，不复制文件（保持 single-source-of-truth）。

## 实现方案

1. `docs/system/workspace/scripts/runtime/owner_lane.py::_home()`：
   - 读 FREELY_HOME 后，验证该路径下是否存在有效 `.freely/agent-table.toml`；
   - 若不存在（迁移后旧路径失效），返回 `project`（PROJECT_ROOT）作为 owner home；
   - FREELY_HOME 有效时行为不变。
2. `docs/system/workspace/scripts/worktree/pr-review-guarded` 的 owner fallback（约 line 380-392）：
   - 从 worktree 的 agent-table 查 manager 失败后，读 config.toml 的 FREELY_HOME；
   - 若 FREELY_HOME 路径下无有效 agent-table.toml，fallback 用 `PROJECT_ROOT` 查 manager；
   - 仍查不到才 fail-closed。
3. 不修改 `bootstrap_contract.py`（禁止 copy 的约束不变）、不修改 init 的 FREELY_HOME 写入语义（由 raw-20261210T083136Z 承接）。

## 边界（非目标）

- 不改 init 对 FREELY_HOME 的写入（IL1WM9）。
- 不改 wt-adopt-pr 的 ROOT_DIR 解析（IL1W66）。
- 不把 agent-table.toml 复制到 worktree（违反 single-source-of-truth）。

## Dev-Loop Handoff

- RED：单测构造「FREELY_HOME 指向临时不存在路径 + PROJECT_ROOT 有 agent-table」，`owner_lane._home()` 应返回 project；基线返回旧路径 → RED。`pr-review-guarded` E2E：临时改 config.toml FREELY_HOME 为失效路径后 pr-review 身份解析应仍成功。
- GREEN：修复后单测全绿，E2E 不再 fail-closed。
- 回归：FREELY_HOME 有效时仍从 owner home 解析；无 manager 配置时仍 fail-closed。
- 门禁：`freely check-cross-platform`、`bin/test-all` 通过。
