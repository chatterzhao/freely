---
schema_version: '1'
local_id: raw-20261208T083630Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T083630Z-A
platform_ids:
  github:
    issue_id: '5020'
    url: https://github.com/chatterzhao/freely/issues/5020
    synced_at: ''
  gitee:
    issue_id: IL1COM
    url: https://gitee.com/zhaoquan/freely/issues/IL1COM
    synced_at: '2026-12-08T10:04:42Z'
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/develop-dirty-guard/raw-20261208T083630Z/issues/I-20261208T083630Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-08T08:36:30Z'
updated_at: '2026-12-08T10:09:47Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T083630Z-A
source_candidate: docs/B1-docs/raw-20261208T083630Z/candidates.md#C-20261208T083630Z-A
completed_at: '2026-12-08T10:10:00Z'
closeout_note: ''
severity: P1
---

# fix: develop 脏状态守卫 + merge 冲突/抢占封装命令引导

## 现象
多设备 / 多 agent 并发时，develop 主仓反复出现 129 个 staged 未提交变更（+92/-4226）：删除 7 个已关闭 raw 的 B1/B2 文档 + 精简 pr-create/pr-merge 脚本 + 大量测试调整。无活跃 git/freely 进程（孤儿 staged），但它会**阻塞所有后续 pr-merge**（merge gate 报「工位有未提交的文件」）。

同时，merge 冲突 / PR 被抢 / develop 脏时，freely 的报错**只给底层 git 命令与错误堆栈，不引导用户用 freely 封装命令**。用户无法判断该走 `pr-create-guarded`（重新对齐）、`doing-status`（查持有者）、`wt-close --discard-unmerged`（丢弃作废分支）、`develop-push attempt`（同步 develop）哪一条。

## 根因
1. **无 develop 写前脏守卫**：pr-merge / develop-push / closeout 在 develop 主仓上直接 `git add` 大量文件，但未先断言 worktree clean。
2. **commit 非原子**：closeout/cleanup `git add` 后 commit 若被 credential-storage-lock 噪声（Read-only fs fatal）或门禁中断，遗留孤儿 staged，无 rollback。
3. **错误路径无封装引导**：merge 失败分支只 echo 底层 `git` 命令，不映射到 freely 封装命令（违反 AGENTS 速查表「禁止原始 git/gh，用封装命令」）。

## 期望
1. **develop 脏守卫**：pr-merge / develop-push / 任何会在 develop 上 add/commit 的命令，先只读断言 develop worktree clean（porcelain 非空即拒），不 clean 时报出「是哪条命令遗留 + 引导用封装命令」，不得继续 add 污染。
2. **原子 commit + rollback**：closeout/cleanup 的 add+commit 必须 tmp/rename 或失败即 reset 回滚，不留孤儿 staged。
3. **错误路径封装引导表**：pr-merge 失败分支按场景给出唯一正确封装命令：develop 脏→`git status`+`freely wt-close`/`develop-push`；PR 落后→`freely pr-create-guarded` 重新对齐；PR 被抢/同 issue 已做→`freely doing-status <key>` 查持有者后 `wt-close --discard-unmerged`；本地未推→`pr-create-guarded` 重推。
4. 与 raw-20261208T080623Z（doing 标签丢失）/ raw-20261204T134806Z（issue 认领）/ raw-20261128T135604Z（dry-run 对账）显式不重叠。

## 验收
1. 构造 develop 有孤儿 staged 的场景，pr-merge 应拒绝并提示「develop 脏」+ 引导正确封装命令，而非继续 merge。
2. closeout/cleanup commit 被 credential-lock 打断时，develop 不留孤儿 staged（rollback）。
3. pr-merge 的 develop 脏 / PR 落后 / PR 被抢三场景报错均含正确 freely 封装命令。

## 证据
- 本次实测：develop 主仓 129 staged（+92/-4226），`git status --porcelain` 非空，无活跃 git 进程，reflog HEAD 停在 1eba1e1f3。
- pr-merge-guarded 失败输出仅列底层文件清单 + 未跟踪清单，无 freely 封装命令引导。

> **Freely 治理**：这是 raw issue `raw-20261208T083630Z`。实现前请用 `wt-create --raw-key 20261208T083630Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
