---
schema_version: '1'
local_id: raw-20261201T093053Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T093053Z-A
platform_ids:
  github:
    issue_id: '4801'
    url: https://github.com/chatterzhao/freely/issues/4801
    synced_at: ''
  gitee:
    issue_id: IKZFDW
    url: https://gitee.com/zhaoquan/freely/issues/IKZFDW
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/issues/I-20261201T093053Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-01T09:30:54Z'
updated_at: '2026-12-01T10:37:44Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261201T093053Z-A
source_candidate: ''
completed_at: '2026-12-02T14:00:00Z'
closeout_note: ''
severity: P1
---

# fix: 细粒度 PAT 下 gh issue create(GraphQL) 被拒，feedback 只能单平台建成

workflow_kind: fix

## fix: 细粒度 PAT 下 gh issue create(GraphQL) 被拒，feedback 只能单平台建成

| Field | Value |
|-------|-------|
| local_id | `raw-20261201T093053Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/issues/I-20261201T093053Z-A.md` |
| created | 2026-12-01T09:30:54Z |
| updated | 2026-12-01T09:30:54Z |

---

> **Freely 治理**：这是 raw issue `raw-20261201T093053Z`。实现前请用 `wt-create --raw-key 20261201T093053Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

`freely feedback` 在一个平台建成、另一个失败（退出 3 = PARTIAL）：

- gitee: created
- github: `GraphQL: Resource not accessible by personal access token (createIssue)`

同一个 token 走 REST `POST /repos/{owner}/{repo}/issues` 返回 201，正常创建。

## 根因

platform-adapter 的 GitHub create 走 `gh issue create`（GraphQL mutation `createIssue`）。GitHub 细粒度 PAT（`github_pat_...`）在 GraphQL createIssue 上被拒，而 REST issues API 不受同样限制（实测 201）。

## 影响

GitHub 当前推荐的认证方式正是细粒度 PAT；使用者每建一个 raw 都可能 PARTIAL，只能手工补建或换 classic token。2026-12-01 收尾 054157Z 时实际踩到：gitee IKZFC1 建成、github GraphQL 拒绝，改用 REST 才建成 #4800。

## 期望

- adapter 的 issue create 在 GraphQL 被权限拒绝时回退 REST `POST /issues`（或直接改用 REST）；
- 失败时 error 带 platform+action+HTTP status，便于定位；
- 保持单平台 PARTIAL（rc=3）语义不变。

## 验收

- 用无 GraphQL createIssue 权限的细粒度 PAT 跑 `freely feedback`，双平台均建成；
- 既有 adapter 测试（issue-write-one create 等）继续通过；
- 标签/正文契约不变。

## 方案：多候选自动回退（用户确认）

- adapter 为每个平台动作（create/update/comment/close/delete）维护有序候选链，例如 GitHub create：`gh issue create`（GraphQL）→ `gh api --method POST repos/{owner}/{repo}/issues`（REST）→ 直接 HTTP。首个成功即返回，并把 used-strategy 写进回显/日志。
- 权限类失败（401/403/GraphQL permission）继续下一个候选；网络/5xx 可重试一次后继续；全部失败才返回 PARTIAL（rc=3），错误信息列出每个候选的失败原因。
- 幂等约束：重试/回退前先做一次只读查重（标题+正文指纹或最近 N 条），避免"请求已生效但响应丢失"时重复建 issue。
- 验收补充：用一个无 GraphQL createIssue 权限的细粒度 PAT 跑 feedback，能看到 create 经 REST 成功且日志标注 used-strategy=rest；人为让 REST 也失败时，PARTIAL 的错误包含 graphql 与 rest 两条原因。

## 根因修正（GREEN 阶段实测，2026-12-01）

初版判断“GraphQL 不支持细粒度 PAT”不成立。实测：

- 弱令牌（配置里另一个细粒度 PAT，经 gh 的 GH_TOKEN / keyring 优先级被采用）在 GraphQL **和** REST 上都是 403；
- `credentials.env` 的 `GITHUB_ACCESS_TOKEN` 在 GraphQL 和 REST 上都能写（探针 #4803/#4804 以 `strategy=graphql` 建成）；
- 真正根因是 **gh 的凭据优先级（GH_TOKEN > GITHUB_TOKEN > keyring）**：一个权限不足的令牌静默压过 `GITHUB_ACCESS_TOKEN`，而 adapter 之前没有把配置里的权威令牌注入 gh。

修复因此由两部分组成：

1. **凭据单源**：adapter 的 GitHub 写路径把 `GITHUB_ACCESS_TOKEN` 显式作为 `GH_TOKEN` 注入 gh（删除/标签/comment/close/update/create 全覆盖）。
2. **候选链回退（纵深防御）**：GraphQL → REST，权限类失败自动切换；不确定失败先查重；全失败聚合 `graphql:`/`rest:`；`used-strategy` 可观测；delete 保持 GraphQL-only（REST 无删除端点）。

AC-9 相应调整为：真实 PAT 探针在**默认环境**下双平台 created 且 `strategy` 可观测（graphql 或 rest）；回退分支由 stub 用例固定。
