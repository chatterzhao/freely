---
schema_version: '1'
local_id: raw-20261202T130058Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261202T130058Z-A
platform_ids:
  github:
    issue_id: '4812'
    url: https://github.com/chatterzhao/freely/issues/4812
    synced_at: ''
  gitee:
    issue_id: IKZW6E
    url: https://gitee.com/zhaoquan/freely/issues/IKZW6E
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/github-credential/raw-20261202T130058Z/issues/I-20261202T130058Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-02T13:01:04Z'
updated_at: '2026-12-03T07:51:40Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261202T130058Z-A
source_candidate: docs/B1-docs/raw-20261202T130058Z/candidates.md#C-20261202T130058Z-A
completed_at: '2026-12-03T07:05:00Z'
closeout_note: ''
severity: P1
---

# fix: feedback 写路径未无感降级——GitHub GraphQL 403 就 PARTIAL，需人工换工位补副本

workflow_kind: fix



## fix: feedback 写路径未无感降级——GitHub GraphQL 403 就 PARTIAL，需人工换工位补副本



| Field | Value |

|-------|-------|

| local_id | `raw-20261202T130058Z` |

| kind | `raw` |

| phase_state | `absorbed` |

| canonical | `docs/B2-docs/platform/github-credential/raw-20261202T130058Z/issues/I-20261202T130058Z-A.md` |

| created | 2026-12-02T13:01:04Z |

| updated | 2026-12-02T13:01:04Z |



---



> **Freely 治理**：这是 raw issue `raw-20261202T130058Z`。实现前请用 `wt-create --raw-key 20261202T130058Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。



## 现象

本轮连续三次 `freely feedback` 都在 GitHub createIssue 报 GraphQL 403 后返回 PARTIAL（Gitee 已建），调用方必须切到 093053Z 工位手工跑 `issue-write-one github create` 补副本（补建时 strategy=graphql 成功，证明是凭据/通道选择问题，不是权限缺失）。



## 根因

develop 的 platform-adapter.py 只在读路径保留 REST fallback（grep 仅 4 处），写路径 create/close/update/comment 的 GraphQL→REST 自动降级与 `_gh_env()` 钉 GITHUB_ACCESS_TOKEN 的修复停留在 093053Z 分支；该分支 AT-006 真实 PAT 探针未复验通过，所以一直未合并。



## 影响

真正的 fallback 应当无感；当前实现让用户在 PARTIAL 后手工跨平台补副本，既违背 dogfood 也不利于副本一致性。



## 修复方案

1) 在 093053Z 分支复验 AT-006（真实 PAT：钉 GITHUB_ACCESS_TOKEN 后 GraphQL/REST 双通道写均成功）；2) 把写路径 fallback 合入 develop；3) feedback 遇到单平台写失败时自动尝试 REST，成功则整体返回 success 并标注 strategy，不再要求人工补副本。验收：模拟 GraphQL 403 时 feedback 仍 rc=0 且双平台副本齐全、无 PARTIAL。

### comment-platform-1
- source: platform
- event: mirrored

#### resolution-20261203T073800Z
- status: adopted
- reason: 用户指出的「凭据发现机制才是根因」已作为实现主方案：github_credential 按 env→credentials.env→keyring 探测候选并在 GraphQL 失败时降级 REST；回执标注真实来源与通道。
- resolved_by: manually-reviewed-worker

## 补充根因（用户指正，2026-12-02）

我原先的根因写成"写路径 fallback 停留在 093053Z 分支未合并"，这太窄了。真正的根因是**凭据发现机制**：

- GitHub token 在不同用户/机器上的配置位置不同：`GH_TOKEN` 环境变量、`GITHUB_ACCESS_TOKEN`（credentials.env）、`gh auth login` 存进 keyring 的登录态。
- `gh` 会优先用 `GH_TOKEN` 或 keyring 登录态，于是**弱令牌静默压过有权限的令牌**；表现为 GraphQL `Resource not accessible by personal access token`，但其实另一处配置的令牌有写权限。
- 同一环境下，手工切到 093053Z 工位跑同一条 `issue-write-one github create` 却 `strategy=graphql` 成功——证明不是权限缺失，而是**选错了凭据**。

## 正确的修复方向

fallback 必须无感，不是让调用方换工位/换命令手工重试：

1. 凭据发现：按候选顺序（环境变量 → credentials.env → keyring）探测每个 token 的实际能力（读/写 scopes、GraphQL/REST 可用性），选第一个能完成目标写操作的，而不是按固定优先级盲选。
2. 通道降级：GraphQL 失败不是把错误抛给调用方，而是自动尝试 REST；REST 成功即整体成功，并在回执里标注实际 strategy/credential source 供审计。
3. 全部候选都失败才返回 PARTIAL，且诊断必须列出每个候选凭据+通道的失败原因，让"权限不足"与"凭据缺失"可区分。
4. 不得要求用户手工 `issue-sync create` 补副本——那说明 fallback 没有做到无感。

验收：模拟 `GH_TOKEN=弱令牌` 且 `GITHUB_ACCESS_TOKEN=有写权限令牌`，`freely feedback` 一次调用双平台副本齐全、rc=0、无 PARTIAL，回执显示实际使用的凭据来源与通道。

