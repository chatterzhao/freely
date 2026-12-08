---
schema_version: '1'
local_id: raw-20261130T114703Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261130T114703Z-A
platform_ids:
  gitee:
    issue_id: IKZ3GJ
    url: https://gitee.com/zhaoquan/freely/issues/IKZ3GJ
    synced_at: ''
  github:
    issue_id: '5092'
    url: https://github.com/chatterzhao/freely/issues/5092
    synced_at: '2026-12-08T14:05:13Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/worktree-lifecycle/wt-create-develop-sync/raw-20261130T114703Z/issues/I-20261130T114703Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-30T11:47:07Z'
updated_at: '2026-12-08T14:08:32Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261130T114703Z-A
source_candidate: ''
completed_at: '2026-12-08T14:10:00Z'
closeout_note: ''
severity: P1
---

# fix: wt-create develop sync dirties protected worktree

## fix: wt-create develop sync dirties protected worktree

| Field | Value |
|-------|-------|
| local_id | `raw-20261130T114703Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-11-30T11:47:07Z |
| updated | 2026-11-30T11:47:07Z |

---

> **Freely 治理**：这是 raw issue `raw-20261130T114703Z`。实现前请用 `wt-create --raw-key 20261130T114703Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 根因

wt-create 在同步 develop 时直接执行 git update-ref refs/heads/develop <remote-head>。当 develop 正在主工作树检出且远端已前进时，这个操作只移动分支 ref，不更新主工作树的 index 与 working tree，导致主工作树出现整段上游提交的反向 staged diff。

现场证据：本地 develop 原为 dece5e61f，远端前进到 c094c4a8c；wt-create 输出 develop updated to c094c4a8c 后，主工作树 git status 显示 29 个文件 staged 修改/删除，内容恰好是 c094c4a8c 合并的完整反向 diff。主工作树此前是干净的。

## 影响

- 受保护 develop 主工作树被无业务含义的 staged diff 污染。
- pre-commit hook 检测到异常状态并阻断正常 dev 提交。
- 用户可能误提交反向变更，或必须手工 reset 才能恢复。
- 违反 main/develop 只接受受控集成的边界。

## 复现

1. 主工作树检出 develop，工作区干净。
2. 远端 develop 前进到新提交。
3. 执行 freely wt-create 创建任意 fix/feature 工位。
4. 观察 wt-create 使用 update-ref 更新本地 develop。
5. git status 显示上游提交的反向 staged diff，工作树并未快进。

## 修复方案

- 禁止对 checked-out protected branch 使用 update-ref 做同步。
- 选择 canonical fast-forward sync（在 cleanliness preflight 后更新 ref+index+worktree），或直接从 remote ref 创建新工位而不移动本地 develop。
- 同步前验证主工作树干净；不干净时明确阻断并保留用户工作。
- 增加远端前进场景回归测试，断言 wt-create 后主工作树仍 CLEAN，且不需要 reset。

## 验收

- develop 干净且远端前进时，wt-create 后主工作树仍 CLEAN，HEAD/index/worktree 一致。
- develop 有未提交/staged 工作时，wt-create 明确阻断，不覆盖、不 reset。
- 新工位基于正确 remote/develop head。
- 现有 worktree 创建、保护分支和 hook 测试全部通过。
