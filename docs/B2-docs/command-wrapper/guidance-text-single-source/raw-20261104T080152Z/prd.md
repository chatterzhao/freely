# PRD: 生成 AGENTS 合并链与 LAWS 对齐 + 一致性守卫

## Goal

让 `freely init` 生成/追加的项目 `AGENTS.md` 引导文本不再把 `test-pre-merge-*` 当 develop 的 merge source，正确反映 guarded 合并链，并加回归守卫防未来漂移。

## 实现方案

1. `docs/system/workspace/scripts/runtime/freely` — `ensure_project_agents_md` 内联 heredoc：
   - 将 `- 合并链: \`fix/feature → test-pre-merge-* → develop\``
     改为 `- 合并链: \`pr-create-guarded → pr-review-guarded → pr-merge-guarded\`（fix/feature → develop）`
   - 将 test-pre-merge 行改为「仅提供测试证据，不作为 develop 的 merge source，用完即删」。
2. 新增 `docs/system/workspace/scripts/tests/test-agents-md-merge-chain.py`：
   - 提取 `ensure_project_agents_md` 函数体 + 读取 `AGENTS.md.example`；
   - 断言无 `test-pre-merge ... → develop` 错链；无 retired skill 名 / `--skill`；
   - 断言含 `pr-create-guarded` / `pr-review-guarded` / `pr-merge-guarded`；
   - 断言模板引用（以 `-execution`/`-management`/`-orchestrator` 结尾）的 skill 名存在于 `docs/system/workspace/skills/`。
3. `bin/test-all` 的 `CORE` 与 `CI_CORE` 数组登记该测试。

## Dev-Loop Handoff

- RED：先落测试，在未修改 runtime 上运行应 FAIL（现文案含错链）。
- dev：修 runtime 两行模板文本。
- GREEN：新测试通过；`test-guidance-text-single-source.py` 与 `test-example-runtime-parity.py` 回归不破。
