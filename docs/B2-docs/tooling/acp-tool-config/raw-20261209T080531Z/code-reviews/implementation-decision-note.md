---
issue_id: I-20261209T080531Z-A
issue_path: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/issues/I-20261209T080531Z-A.md
phase_state: completed
---

# Implementation Decision Note

- issue_id: I-20261209T080531Z-A
- issue_path: docs/B2-docs/tooling/acp-tool-config/raw-20261209T080531Z/issues/I-20261209T080531Z-A.md
- verdict: pass

## Implementation Decision Note

- decision: 把 `harness_status.py::load_registry()` 与 `harness_config.py::_registry()` 这两个**唯一**的 registry 装配点，改为以 `importlib.util.spec_from_file_location` 加载 `tool-registry-query.py` 并调用 `_resolve_registry(str(REGISTRY_PATH))`；模块缺失或系统 registry 缺失/损坏时回落 `{}`。`tool-registry-query.py` 本身零改动。
- why_this: 运行时读取链（`ensure-acp-binary` / `ensure-codex-acp` / `freely` / `paths.sh` / `tool-launchers.sh` / `deploy-skills` / `start-lead-agent.sh`）**全部**经 `tool-registry-query.py`；两个校验器是唯一绕过它直读系统 registry 的消费者。改这两个装配点即可让全部下游判定（`_tool` / `infer_tool` / `capabilities` / `health.acp`）自动看到 overlay，且与运行时**逐字同源**（同一个 `_resolve_registry` + 同一个 `_find_project_root`），彻底消除「校验器≠运行时」。该 importlib 加载方式已被既有单测 `docs/system/workspace/scripts/tests/unit/t-acp-tool-config-overlay-01.sh` 验证可行。
- alternatives_considered:
  - subprocess 调 `tool-registry-query.py` —— 其 `main()` 只输出单字段 / `--list` / `--keys` / 单 tool JSON，拿不到整份 registry dict，需 N 次进程调用；慢且把 CLI 契约当 API 用；不采用。
  - 校验器各自复制一份 4 层 overlay 解析 —— 直接违反「registry 解析真源归 `tool-registry-query.py`，校验器不得另立解析实现」；两份优先级列表必然漂移；不采用。
  - 给 `_resolve_registry` 加可选 `project_root` 参数让 `--project` 作用域化 overlay —— 需改动运行时真源文件；且会引入「校验器按 `--project`、运行时按 `FREELY_PROJECT`/cwd」的新分歧，与本 issue「消除分歧」的目标相反；不采用（留作独立 issue，需同时改运行时与校验器）。
  - 校验器临时改写 `FREELY_PROJECT` 环境变量再调 `_resolve_registry` —— 全局副作用、异常路径需 try/finally 复原、且会覆盖调用方已设值；不采用。
- boundary_non_goals: 不改 `tool-registry-query.py`（合并语义 / 4 层优先级 / CLI 契约 / 参数签名全部零改动）；不改 tracked `docs/system/workspace/tools/tool-registry.toml`；不改 slot 命名正则、fork 能力硬编码、usage 字段名、`acp.args` 序列化；不做 `freely init` 的 overlay 发现与 `acp-tool sync|reset`；不给校验器新增「overlay 来源诊断」输出（保持输出契约不变，避免牵动既有 harness 测试）。
- residual_risk: 校验器从此会读到用户真实 `~/.freely/acp-tool-config.toml`——若用户 overlay 里写了与系统内置工具**同名**的 `[tool]` 块，校验结果会随之改变（这是运行时本就存在的行为，校验器现在与之一致，属预期而非回归）。此外 `--project` 指向的项目若与 `FREELY_PROJECT`/cwd 不同，校验器读到的项目层 overlay 仍按运行时规则解析（不按 `--project`），此分歧已显式记录、留待独立 issue。新增 AT 必须隔离 `HOME`/`USERPROFILE` 才能保持可复现（Windows 下 `os.path.expanduser` 读 `USERPROFILE`，只设 `HOME` 不生效）。
