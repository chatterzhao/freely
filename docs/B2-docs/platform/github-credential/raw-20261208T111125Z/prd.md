# PRD: 平台凭据引导与探测统一（raw-20261208T111125Z）

## 目标
让用户在无 token 时得到清晰、可执行的 BLOCKING 提示；有 token 无 gh 时 GitHub 写通道可用。

## 改动面
- `templates/credentials.env.example`：双平台 token 申请 URL、权限、各 OS 路径/字段、chmod 600、指向交互脚本。
- `docs/system/workspace/scripts/runtime/credentials-setup.sh`：交互写入（隐藏输入、换行安全、权限）。
- `bin/freely`：`credentials-setup` thin dispatch。
- `docs/system/workspace/scripts/sync/platform-adapter.py`：`credentials_doctor()` + `GitHubHandler.detect_reason` 接受 token 候选；`GiteeHandler.detect_reason` 给出 BLOCKING 引导。
- 测试：`test-credentials-setup.py` + unit 入口。

## 不退化
- 不改凭据查找顺序（`freely_user_env.py` 为真源）。
- 不放宽任何门禁；不打印 token 值。
- 无凭据时仍 fail-closed（只是提示更明确）。
