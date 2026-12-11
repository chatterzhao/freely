---
schema_version: '1'
local_id: raw-20261211T080723Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T080723Z-A
platform_ids:
  gitee:
    issue_id: IL25T0
    url: https://gitee.com/zhaoquan/freely/issues/IL25T0
    synced_at: ''
  github:
    issue_id: '5416'
    url: https://github.com/chatterzhao/freely/issues/5416
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T08:07:27Z'
updated_at: '2026-12-12T00:19:49+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261211T080723Z-A
source_candidate: docs/B1-docs/raw-20261211T080723Z/candidates.md#C-20261211T080723Z-A
completed_at: '2026-12-11T16:20:00Z'
closeout_note: '已物化为 I-20261211T080723Z-A 并完成实现'
severity: P1
---

# fix: adapter roles are env-only so intake still blocks lifecycle

<!-- workflow_kind: fix -->

## 现象
raw-20261207T072749Z 已经把模型定成「主仓权威 + 次仓只做 issue 入口（不推代码、不阻塞）+ CI 能力角色」，但**平台适配层（唯一平台读写真源）解析角色只看环境变量，而没有任何调用方导出角色变量**，导致角色模式在 issue 写、doing 认领、PR 创建/推送上整体退化为 legacy（全平台权威且全部必需）——GitHub 抖动依旧阻塞整条生命周期。

证据链：
1. `platform-adapter.py` 的四个角色消费点全部 `resolve_roles(configured, os.environ)`：`_claim_platforms()`（:1515-1517）、`_issue_write_targets()`（:1543-1544）、`guarded_pr_update()`（:2905-2907）、`pr_open_check()`（:2819-2820）；而同文件 `configured_platforms()`（:1428-1440）在 env 缺失时会回退读 `.freely/config.toml`。
2. 仓库内（排除 docs）grep `FREELY_PRIMARY_PLATFORM` / `FREELY_INTAKE_PLATFORMS` / `FREELY_CI_PLATFORM` 只命中 `contracts/config/schema.yaml` 与 `templates/config.toml.example`；`wt-create`、`pr-create-guarded`、`bin/issue-sync` **完全不加载 config**；`wt-close`、`pr-merge-guarded` 只 source `platform-roles.sh`（仅定义 shell 函数，不 export）；`runtime/freely` 的 `source_config()` 确实 `eval toml2env`（会 export），但 `cmd_feedback` 路径没有调用它。
3. 本机实测（config.toml 已配 `FREELY_PRIMARY_PLATFORM=gitee` / `FREELY_INTAKE_PLATFORMS=github`）：
   - `python3 -c` 探针：`roles(env)=legacy(primary=None)`、`_issue_write_targets({})=(['gitee','github'], ())`（两个平台都是 required）、`_claim_platforms()=['gitee','github']`。
   - 真实运行 `freely feedback`：同时在 gitee 与 github 都创建了 issue（角色模式下应只建主仓）。
4. shell 侧却已经按角色走：`pr-merge-guarded` 的 code push 用 `freely_platform_code_remotes`（只推 primary 真实 remote）+ `freely_ci_branch_push_best_effort`。于是出现**半角色**状态：合并阶段代码只推主仓，但 PR 创建/issue 写/认领仍打 intake → intake 上的 PR 会被创建却收不到后续代码推送，长期分叉。

## 期望
1. 角色解析单一真源：适配层与 shell 都从同一处解析（config.toml 为基线，env 显式覆盖，优先级写死并有测试），适配层不得只读 env。
2. 所有适配层入口按角色分级：primary 必需（不可用仍 fail-closed）；intake 读失败=unknown/debt、写失败=best-effort+debt，永不阻塞、永不冒充事实；intake 永不接收代码与 PR。
3. 端到端回归：primary=gitee / intake=github 且 github 不可达时，`feedback → wt-create → pr-create-guarded → pr-merge-guarded → wt-close` 全程可完成并留下 debt；intake 上不得出现 PR 或代码推送。
4. 角色未生效必须可见：命令 receipt 或 doctor 明确报「角色配置未生效」，不允许静默 legacy。

## 边界
- 不重新讨论角色语义（raw-20261207T072749Z 已定界）；不放宽任何门禁；primary 不可用仍 fail-closed。
- doing 认领集合不一致的细节见 raw-20261211T073832Z（本 raw 覆盖 issue 写 / PR 创建 / 整体入口）。

## 证据
- platform-adapter.py:1428-1440、1515-1517、1543-1544、2819-2820、2905-2907。
- docs/system/workspace/scripts/runtime/platform-roles.sh（只定义函数，不 export）。
- docs/system/workspace/scripts/runtime/freely:4489-4498 `source_config`（export）vs :25315 `cmd_feedback`（未调用）。
- 实测输出见上文第 3 点。

> **Freely 治理**：这是 raw issue `raw-20261211T080723Z`。实现前请用 `wt-create --raw-key 20261211T080723Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
