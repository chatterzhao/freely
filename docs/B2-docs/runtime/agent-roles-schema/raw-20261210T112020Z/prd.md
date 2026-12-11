# PRD — 注册 hwdevspace ACP adapter

## Goal

使 freely 在本机能用现成的 `hwdevspace-account-default` ACP 账号与本地 `hwdevspace` 模型 provider 自举：manager/worker/reviewer 三角色在 `freely harness-status --json` 中 `known=true`、`satisfied=true`、`missing=[]`。

## 实现方案

1. 在 `docs/system/workspace/tools/tool-registry.toml` 新增顶层 `[hwdevspace]` 条目（字符串严格为 `hwdevspace`，与 slot 前缀 `hwdevspace-account-default` 一致）：
   - `[hwdevspace]`：`display_name="hwdevspace ACP"`、`binary_resolution="path"`、`aliases=[]`。
   - `[hwdevspace.acp]`：`binary="opencode"`、`args=["acp"]`、`install_method="npm"`、`download_url="npm:opencode-ai"`、`bridge_socket_suffix="opencode"`。
   - `[hwdevspace.permission]`：`mechanism="env_var"`、`config_field="permission"`、`env_var="OPENCODE_CONFIG"`。
   - `[hwdevspace.slot]`：`discovery="alias_env_var"`、`alias_key="OPENCODE_CONFIG"`、`config_file="settings.json"`、`is_dir=false`、`bridge_config_env="OPENCODE_CONFIG"`。
   - `[hwdevspace.config_schema]`：file_format=json、file_name=settings.json；fields.permission_bypass.path=permission。
   - `[hwdevspace.session]`：supports_fork=true、supports_resume=true、id_format=ses_xxx、directory_template 与 extract_regex 对齐 opencode。
   - `[hwdevspace.adapters]`：supported=["direct","acp"]、default="acp"。
   - `[hwdevspace.adapters.launch_kinds]`：acp="fresh,resume,fork,fresh_with_handoff,prompt"；direct="fresh,resume,fresh_with_handoff"。
   - `[hwdevspace.launch.direct]` / `[hwdevspace.launch.acp]` / error_patterns / auto_recovery / boundary / process_match / skill：对齐 opencode 既有定义。

2. 新增测试 `docs/system/workspace/scripts/tests/test-hwdevspace-acp-adapter.py`：
   - 断言 registry 中 hwdevspace 条目存在，ACP binary=opencode、args=["acp"]，launch kinds 含 fresh/resume/fork。
   - 断言 `harness_config._tool("hwdevspace-account-default", registry) == "hwdevspace"`。
   - 断言 `_capabilities("hwdevspace", registry)` 中 session_new/resume/tools/skills 均满足。
   - 断言 `_health(project, "hwdevspace", registry)` 的 ok=true（opencode 在 PATH）。

3. 验证：RED（改动前测试失败）→ GREEN（改动后测试通过）→ `freely harness-status --json` 三角色 satisfied。

## 边界 / 非目标

- 不改 `harness_config.py` 判定逻辑；不改既有四个 tool 注册。
- 不迁移用户 slot settings.json 的 Claude 格式字段（permissionMode→permission）；本 issue 只注册 adapter，harness 判定不启动会话。
- 不安装新二进制（复用已安装的 opencode）。

## Dev-Loop Handoff

- 实现文件：`docs/system/workspace/tools/tool-registry.toml`（新增 hwdevspace 条目）。
- 测试文件：`docs/system/workspace/scripts/tests/test-hwdevspace-acp-adapter.py`（新增）。
- 验收：`python3 docs/system/workspace/scripts/tests/test-hwdevspace-acp-adapter.py -v` 全绿；`freely harness-status --project <wt> --json` 三角色 known=true/satisfied=true/missing=[]。
