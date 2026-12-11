# PRD: wt-adopt-pr 以 PR 为真源（raw-20261211T055438Z）

- issue_id: I-20261211T055438Z-A
- milestone: M-20261211T055438Z-A

## 目标

让「接手他人 PR / 自己中断后接手」成为合规、可用、语义正确的路径：复现 PR head 分支原名作为 dev 工位，从 pr-review 接续，不新建第二个 PR，不重跑 pr-create。

## 需求

1. 平台 PR 读取（state/head repo/ref/sha/base/labels/body）只经 `platform-adapter`，不直接 `gh`/`curl`，不硬编码仓库与 remote 名。
2. 本地分支名 == PR head ref；fork PR 从 head repo 的 clone_url 拉取，自有 PR 从 adapter 解析的真实 remote 拉取。
3. base 必须是 develop/main；非 open PR 拒绝；同 raw 已有其它 open/merged PR 拒绝。
4. 本地已有 PR head 分支/工位时走 resume；本地有未推送提交时 fail-closed，绝不 `reset --hard` 丢弃。
5. companion test-pre-merge 工位按 wt-create 同源逻辑 seed + 初始化 test-gate.env。
6. `--take-over --reason` 必须真实转移 claim（本地 + 平台 + 审计），旧的无授权 release 空操作移除。
7. 接续步骤为 pr-review-guarded → pr-merge-guarded → wt-close。
8. 契约测试断言行为（branch name、无第二 PR、resume、fork、claim 审计、divergence fail-closed），契约置 audited。

## 非目标

- 不改 pr-create-guarded / pr-merge-guarded / ensure_pr 的门禁。
- 不在本轮做真实跨设备端到端合并（记为 debt，由真实平台 PR 后续验证）。
