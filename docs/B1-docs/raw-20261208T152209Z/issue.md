---
local_id: raw-20261208T152209Z
kind: raw
phase_state: absorbed
platform_ids:
  gitee:
    issue_id: IL037O
    url: https://gitee.com/zhaoquan/freely/issues/IL037O
    synced_at: ''
  github:
    issue_id: '5118'
    url: https://github.com/chatterzhao/freely/issues/5118
    synced_at: '2026-12-08T15:23:05Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/python-deps/raw-20261208T152209Z/issues/I-20261208T152209Z-A.md
last_synced_comment_at:
  github: '2026-12-08T15:26:03Z'
  gitee: '2026-12-08T15:25:10Z'
hash: ''
created_at: '2026-12-03T15:58:05+08:00'
updated_at: '2026-12-08T15:26:03Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
---

# fix: [干净 linux 机器] 仓库未声明 Python 运行时依赖，init 后 A2A server 起不来

**问题场景（重点）**：在 **干净 linux 机器（未预装依赖）** 对 **任意项目**（freely 自身或其他项目均适用）执行 `freely init`。

**现象**：init 末尾 `starting A2A server ...` → `A2A server process died during startup` / `start timed out after 15s`。`.freely/run/a2a-server.log`：`ModuleNotFoundError: No module named 'a2a'`；装上 a2a-sdk 之后又 `ImportError: Packages starlette and sse-starlette are required ... a2a-sdk[http-server]`。

**根因**：仓库没有 requirements.txt / pyproject.toml，隐含依赖全部未声明：`a2a-sdk[http-server]`（含 starlette、uvicorn、protobuf、sse-starlette）+ `PyYAML`。经实测：依次补 `a2a-sdk[http-server]` + `PyYAML` 后 A2A 可正常起在 unix socket。

**附带缺陷**：init 把 A2A 启动失败只当 WARN，仍打印 `init complete`，掩盖了运行时不健康——A2A 起不来应视为 init 失败或醒目告警。

**复现**：干净环境执行 init，查看 `.freely/run/a2a-server.log`。

**期望**：提供依赖清单与一键安装入口；init/doctor 在启动 A2A 前检测缺失依赖并明确报错；A2A 起不来不应算 `init complete`。

**环境**：linux/arm64，python 3.11，无预装 python 包；另缺 bun/cargo（仅影响 Tauri GUI 构建，不影响 CLI/运行时）。

### comment-platform-1
- source: platform
- event: mirrored

收养为 raw-20261208T152209Z，已进入 B1 生命周期：docs/B1-docs/raw-20261208T152209Z/issue.md


### comment-platform-2
- source: platform
- event: mirrored

收养为 raw-20261208T152209Z，已进入 B1 生命周期：docs/B1-docs/raw-20261208T152209Z/issue.md

#### resolution-20261208T153000Z
- status: adopted
- reason: 平台收养镜像评论，仅记录 raw-key 铸造与 B1 归属；无待决内容。
- resolved_by: codebuddy

#### resolution-20261208T153100Z
- status: adopted
- reason: 第二个平台镜像评论同样仅记录收养事件，无待决内容。
- resolved_by: codebuddy
