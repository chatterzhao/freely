# Implementation Decision Note — I-20261210T120250Z-A

- issue_id: I-20261210T120250Z-A
- issue_path: docs/B2-docs/runtime/harness-project-overlay/raw-20261210T120250Z/issues/I-20261210T120250Z-A.md

## decision

在共享 registry 解析层让显式 `project` 成为一等输入：`_find_project_root(registry_path, project=None)` 与 `_resolve_registry(registry_path, project=None)` 接受 project；`harness_status.py::load_registry` 与 `harness_config.py::_registry` 传入各自已接收的 project。优先级保持 `FREELY_PROJECT` > 显式 project > cwd。

## why_this

registry overlay 是 tool 真源；validator 与 runtime 必须解析同一份 registry。`--project` 是 CLI 显式契约，忽略它会导致同一项目在不同 cwd 得到相反结论。改动集中在解析层与入口透传，不触碰角色能力模型，向后兼容。

## alternatives_considered

- 调用方 cd 到 project：shell workaround，不修根因，库调用/CI 无效 → 否决。
- overlay 路径写死到 registry 同级目录：registry 位于 `docs/system/workspace/tools/`，同级不是项目根 → 否决。

## boundary_non_goals

- 不改 REQUIREMENTS 角色能力模型。
- 不改既有 tool 注册，不移除 FREELY_PROJECT 语义。
- 不启动真实 ACP 会话。

## residual_risk

- 若环境变量 FREELY_PROJECT 指向与 --project 不同的项目，env 仍优先（保持既有语义）；需要在文档中明确。
- 其他调用 `_resolve_registry` 的脚本若未传 project 仍走 cwd 行为；本 issue 同步 harness_status/harness_config 两个校验入口。

- verdict: pass
