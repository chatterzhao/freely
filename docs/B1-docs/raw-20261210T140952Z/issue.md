---
schema_version: '1'
local_id: raw-20261210T140952Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T140952Z-A
platform_ids:
  gitee:
    issue_id: IL1ZDN
    url: https://gitee.com/zhaoquan/freely/issues/IL1ZDN
    synced_at: ''
  github:
    issue_id: '5365'
    url: https://github.com/chatterzhao/freely/issues/5365
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T14:09:53Z'
updated_at: '2026-12-11T15:16:35+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T07:30:00Z'
closeout_note: ''
severity: P1
---

# fix: acp-bridge hard-requires missing acp_bridge_v2.py

## 现象
本机 `hwcloud` ACP 有可用 token（`hwcloud run` 实测返回 OK），manager/worker/reviewer 已按 hwcloud ACP 配置且 `harness-status --strict` 全绿，但 `freely pr-review-guarded` 始终打印「ACP 不可用 — no delegated worker session」并回退人工审查。直接执行 `python3 docs/system/workspace/scripts/runtime/acp-bridge.py --help` 得到 `ACP_SDK_V2_MISSING`。

## 根因
`acp-bridge.py:26-32` 在 `from acp import Agent` 成功时检查同目录 `acp_bridge_v2.py`；该文件在当前仓库 HEAD 的 git tree 中完全不存在（`git ls-tree -r HEAD --name-only | grep acp_bridge_v2` 无结果），但代码把缺失当硬失败并 `SystemExit("ACP_SDK_V2_MISSING")`。即：SDK 可用却因入口文件缺失使全部 ACP 角色启动失败，且失败被上层吞成「no delegated worker session」，无法从日志定位。

## 影响
配置了 ACP 且有 token 的项目，manager/worker/reviewer 的实际 ACP 会话永远起不来；review 退化为人工；错误信号 ACP_SDK_V2_MISSING 被降级成模糊提示。

## 修复建议
恢复/提交 `docs/system/workspace/scripts/runtime/acp_bridge_v2.py`（该路径曾在历史 commit 出现），或在缺失时按 `FREELY_ACP_LEGACY_FALLBACK=1` 明确回退 legacy 桥并输出可操作错误，而不是静默 SystemExit。补回归测试：SDK 可导入且 v2 入口缺失时，要么走 legacy 要么给出明确诊断，不得让角色会话静默不可用。

## 证据/评审
- `python3 -c 'from acp import Agent'` 成功；`acp-bridge.py --help` 报 ACP_SDK_V2_MISSING。
- `git ls-tree -r HEAD --name-only | grep acp_bridge_v2` 无匹配；`acp-bridge.py:27` 正引用该文件名。
- 平台广搜关键词 `ACP_SDK_V2_MISSING` / `acp_bridge_v2` 无重复 issue。

> **Freely 治理**：这是 raw issue `raw-20261210T140952Z`。实现前请用 `wt-create --raw-key 20261210T140952Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
