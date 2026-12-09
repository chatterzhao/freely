---
local_id: raw-20261208T160811Z
kind: raw
phase_state: absorbed
platform_ids:
  gitee:
    issue_id: IL03NO
    url: https://gitee.com/zhaoquan/freely/issues/IL03NO
    synced_at: ''
  github:
    issue_id: '5145'
    url: https://github.com/chatterzhao/freely/issues/5145
    synced_at: '2026-12-08T16:09:13Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/runtime/init-runtime-sync/raw-20261208T160811Z/issues/I-20261208T160811Z-A.md
last_synced_comment_at:
  github: '2026-12-08T16:10:15Z'
hash: ''
created_at: '2026-12-03T16:19:35+08:00'
updated_at: '2026-12-08T16:10:15Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
---

# fix: [新项目 bootstrap] freely init 未同步 bin/ 与 docs/system/workspace/scripts/，项目

**问题场景（重点）**：在**任意新项目** `freely init` 之后，在**项目根目录**执行 `freely doctor` 或 `freely ensure-manager`（不是 worktree，是项目根）。

**现象**：
- `[ERROR] unable to resolve agent identity for <project>: agent_working has no entry`
- `[ERROR] AGENT_AI_TOOL not set. Configure .freely/agent-table.toml`
→ 无法 bootstrap manager，doctor 必失败（而 README 让你 init 完就 `doctor`）。

**根因**：`freely init` 没有把 `bin/` 与 `docs/system/workspace/scripts/`（尤其 `scripts/runtime/agent_working.py`、`owner_lane.py`、`bin/agent-table-query`）同步进目标项目。实测 demo 项目 `docs/system/workspace/` 下只有一个 `install-lifecycle-allowlist.txt`，**没有 scripts/runtime，也没有 bin**。而 `_resolve_current_agent_id` 是从 `${project}/docs/system/workspace/scripts/runtime/agent_working.py` 导入模块来解析身份的——文件不在 → 整段解析被跳过 → fail-closed。

**验证证据**：
- 手动往 agent_working 表种 `__manager__` 行**无效**（因为模块文件本身就不在项目里，解析代码根本没执行）。
- 把 `bin/`、`docs/system/workspace/scripts/`、`docs/system/workspace/agents/` 软链进项目后，doctor 越过该错误，并出现 `agent-table: manager_01 AGENT_AI_TOOL=opencode-apikey-modelscope`。

**期望**：init 把运行必需的工具（bin/ + scripts/ + agents/）完整同步进项目；或身份解析在项目缺少本地脚本时回退到 SELF_ROOT/FREELY_HOME 的 runtime。

**环境**：linux/arm64，python 3.11，`freely init`（独立 demo 项目）。

### comment-platform-1
- source: platform
- event: mirrored

收养为 raw-20261208T160811Z，已进入 B1 生命周期：docs/B1-docs/raw-20261208T160811Z/issue.md


#### resolution-20261208T162500Z
- status: adopted
- reason: 平台收养镜像评论，仅记录 raw-key 铸造与 B1 归属；无待决内容。
- resolved_by: codebuddy
