# Pre-Tests: ACP 工具配置 git-untracked 化（acp-tool-config.toml 分层覆盖）

- issue_id: I-20261205T071215Z-A

> 范围：PR1 = 运行时 `tool-registry-query.py` 分层读取用户配置。
> `freely init` 自动渲染 + `sync/reset/baseline/.bak` + 升级自动 sync 归 PR2（不碰已知有 bug 的 `freely init` #IL0376）。

## Acceptance Items

### acceptance-1

- id: AT-001
- requirement: `tool-registry-query.py` 按分层优先级把 `[tool]` 块**整块覆盖**：`<root>/.freely/acp-tool-config.toml`（项目，最高）> `~/.freely/acp-tool-config.toml`（home）> `~/.freely/tool-registry.toml`（legacy 兼容）> 系统 `tool-registry.toml`；坏 overlay 降级不崩；无 overlay 时结果与系统一致（不回归）；`tool-registry.toml.example` 存在且含全部内置；`.freely/` 被 gitignore（用户配置 git 不跟踪）；基线红
- acceptance_target: 用户可用 git-untracked `.freely/acp-tool-config.toml` 自助接自定义 ACP，运行时读合并结果，且不污染 tracked 文件
- surface_kind: end_to_end
- target_lane: premerge-integration
- promotion_gate: develop_merge
- testing_layer: end-to-end
- target_environment: 临时 HOME + 临时 FREELY_PROJECT（各可含 `.freely/acp-tool-config.toml`）+ `tool-registry-query.py` 真实子进程调用
- required_evidence: AT-001 GREEN `11 ok / 0 failed`；基线（develop 版 query.py）RED `6 failed`（核心 TC1–TC4b 全红）
- evidence_level: integration
- artifact_ref: docs/system/workspace/scripts/tests/test-acp-tool-config.py
- test_command: python3 docs/system/workspace/scripts/tests/test-acp-tool-config.py
- expected_output: SUMMARY: 11 ok, 0 failed
- expected_RED_output: SUMMARY: 5 ok, 6 failed（TC1/TC1b/TC2/TC3/TC4/TC4b 全红）
- actual_RED_output: SUMMARY: 5 ok, 6 failed（`FREELY_TRQ_PATH=develop 版 query.py`：分层覆盖能力缺失，项目/home overlay 未合并）
- actual_output: SUMMARY: 11 ok, 0 failed（分层优先级 / 整块覆盖 / legacy 兼容 / 坏文件降级 / 无覆盖不回归 / example / gitignore 全通过）
- evidence_file: docs/B2-docs/tooling/acp-tool-config/raw-20261205T071215Z/verification/test-evidence/AT-001-RED.log,AT-001-GREEN.log
- red-green-status: green
- status: passed
- blocker: ''
- task_refs: T1,T2,T3,T4
- case_design:
  - TC1/TC1b：项目 `.freely/acp-tool-config.toml` 新增 `[demo-acp]` → `--list` 含之、字段可取
  - TC2：项目整块覆盖系统同名 `[opencode]`
  - TC3：home `~/.freely/acp-tool-config.toml` 新增 `[home-acp]`
  - TC4：项目 > home（同名 `[shared]` 项目胜）；TC4b：home > 系统（项目静默时）
  - TC5：legacy `~/.freely/tool-registry.toml` 仍合并（兼容不回归）
  - TC6：坏 overlay（非法 TOML）被跳过、不崩、系统集完好
  - TC7：全无 overlay → 恰为系统集（不回归）
  - TC8：`tool-registry.toml.example` 存在且含 claude/codex/opencode/cline
  - TC9：`.gitignore` 覆盖 `.freely/`（用户配置 git 不跟踪）
  - 每个用例隔离独立 HOME + FREELY_PROJECT 临时目录，绝不读写真实 `~/.freely`
- red_how: feature RED — `git show develop:docs/system/workspace/scripts/runtime/tool-registry-query.py` 作 `FREELY_TRQ_PATH` 运行同一 AT。

## Unit

- acceptance_target: 分层合并顺序与整块覆盖语义
- testing_layer: unit
- target_environment: feature/raw-20261205T071215Z-custom-tool-registry
- required_evidence: AT-001 TC1–TC9
- blocker_taxonomy: execution_pending_or_failed
1. python3 docs/system/workspace/scripts/tests/test-acp-tool-config.py

## Integration

- acceptance_target: 既有调用方（start-lead-agent / tool-launchers / ensure-acp-binary 等经 tool-registry-query 读 registry）不退化
- testing_layer: integration
- target_environment: test-pre-merge 工位
- required_evidence: `bin/test-all --ci` 全绿（含本测试登记项）
- blocker_taxonomy: execution_pending_or_failed
1. bin/test-all --ci

## End-to-End

- acceptance_target: 用户在非开发环境自助接自定义 ACP
- testing_layer: end-to-end
- target_environment: 临时项目 `.freely/acp-tool-config.toml`
- required_evidence: 自定义 tool 经 `tool-registry-query.py` 可见；不改 tracked 文件
- blocker_taxonomy: execution_pending_or_failed
1. 临时项目内建 `.freely/acp-tool-config.toml` 后跑 `tool-registry-query.py ... --list`