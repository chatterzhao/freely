---
local_id: raw-20261208T153138Z
kind: raw
phase_state: absorbed
platform_ids:
  gitee:
    issue_id: IL0380
    url: https://gitee.com/zhaoquan/freely/issues/IL0380
    synced_at: ''
  github:
    issue_id: '5125'
    url: https://github.com/chatterzhao/freely/issues/5125
    synced_at: '2026-12-08T15:32:51Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/doctor-ux/raw-20261208T153138Z/issues/I-20261208T153138Z-A.md
last_synced_comment_at:
  github: '2026-12-08T15:35:12Z'
hash: ''
created_at: '2026-12-03T15:58:40+08:00'
updated_at: '2026-12-08T15:35:12Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
---

# fix: [诊断/UX] doctor 未配置 AI slot 时报错不明确 + 子命令不支持 --help

**问题场景（重点）**：任意项目 init 后的“诊断与命令行可用性”。包含两个相关的小缺陷。

**问题 A｜doctor 报错不明确**：init 后尚未配置 AI CLI slot 时运行 `freely doctor`，报：
`[ERROR] unable to resolve agent identity ... agent_working has no entry` / `agent-table: unable to resolve agent identity (agent_working empty) — fail-closed`。
没有直白告诉用户下一步该做什么。
期望：明确提示“请在 .freely/agent-table.toml 配置 manager/worker/reviewer 的 AI slot，并在 ~/.ai-auth/<slot> 放凭据”，并给出下一步命令。

**问题 B｜子命令不支持 --help**：`freely init --help` / `freely doctor --help` 返回 `[ERROR] unknown arg: --help` 并 dump 全量 usage。
期望：子命令支持 `--help`，输出该命令的参数说明。

**环境**：linux/arm64。

### comment-platform-1
- source: platform
- event: mirrored

收养为 raw-20261208T153138Z，已进入 B1 生命周期：docs/B1-docs/raw-20261208T153138Z/issue.md


#### resolution-20261208T154500Z
- status: adopted
- reason: 平台收养镜像评论，仅记录 raw-key 铸造与 B1 归属；无待决内容。
- resolved_by: codebuddy
