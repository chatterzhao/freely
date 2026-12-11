# PRD: deploy-skills 读取 ACP overlay skill dir

- issue_id: I-20261210T130200Z-A
- milestone: M-20261210T130200Z-A

## Goal

让 `deploy-skills` 优先使用 ACP overlay 声明的 `[<tool>.skill] dir`，使 hwdevspace 等 ACP 工具无需硬编码即可加载 freely 工作流技能。

## 现状与根因

- `docs/system/workspace/scripts/skills/deploy-skills:107-127` `tool_dir()` 仅覆盖 claude*/codex*/oc-*/opencode*/cc*，其余返回空。
- `.freely/acp-tool-config.toml:72-73` 声明 `[hwdevspace.skill] dir="${HOME}/.hwcloud/skills"` 但未被读取。
- `:248` 因此输出 `WARNING: unsupported tools:hwdevspace`，技能未部署。

## 实现方案

Option A：`tool_dir()` 先用 python3 tomllib 读取 overlay 的 `[<tool>.skill].dir`，展开 `${HOME}` 后返回；未命中回退既有 case；仍无则返回空。

## Dev-Loop Handoff

- 先写 `docs/system/workspace/scripts/tests/test-deploy-skills-acp-dir.py` 并确认 RED（配置优先解析标记不存在）。
- 再在 deploy-skills 中加入带固定标记的配置解析函数，使测试 GREEN。
- 跑既有测试与 `freely check-cross-platform`。
- 证据写入 verification/test-evidence/；pre-tests 全部 green/pass。
