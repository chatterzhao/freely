---
schema_version: '1'
local_id: raw-20261211T082103Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T082103Z-A
platform_ids:
  gitee:
    issue_id: IL2606
    url: https://gitee.com/zhaoquan/freely/issues/IL2606
    synced_at: ''
  github:
    issue_id: '5425'
    url: https://github.com/chatterzhao/freely/issues/5425
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/governance/pr-merge-gate/raw-20261211T082103Z/issues/I-20261211T082103Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T08:21:18Z'
updated_at: '2026-12-11T16:32:01Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261211T082103Z-A
source_candidate: ''
completed_at: '2026-12-11T16:25:00Z'
closeout_note: ''
severity: P1
---

# fix: pr-merge silently skips gates when local worktrees are absent

<!-- workflow_kind: fix -->

## 现象
`pr-merge-guarded` 的三道门禁被"本地是否存在工位"条件包住，工位不存在时**静默跳过、不报错、不留痕**：

1. dev↔test 一致性 + raw 副本对账：只在源工位存在时执行（pr-merge-guarded:1005-1019，`if [[ -n "$_src_wt" && -f "$_src_wt/.../worktree-common.sh" ]]` 内才调 `freely_wt_assert_dev_test_consistent` 与 `freely_wt_assert_raw_reconciled_readonly`；无 else、无告警）。源工位缺失时 `_wt_path` 回落为 `$PWD`（:730）。
2. 测试证据承接（`_attest_test_evidence_equivalent`，:646-653，fail-closed 设计）只在测试工位存在且 merge 成功时调用（:806-824，`if [[ -n "$_test_wt" && -d "$_test_wt" ]]` 内；无 else）。
3. 全文件再无第二处要求测试工位存在（`test-pre-merge` 只在 :249-295 做分支名白/黑名单）。

结果：任何"本机没有该 raw 的 dev/test 工位"的合并——换设备、接手他人 PR、工位已清理、或未来的专职 merge lane——都会在**没有任何测试证据、没有 dev↔test 一致性、没有 raw 对账**的情况下把代码合进 develop，且 receipt 看起来一切正常。这与门禁 fail-closed 的设计原则相反，也让"接手/委派合并"变成最弱的合并路径。

## 期望
1. 源工位或测试工位缺失时必须 fail-closed，并给出可执行恢复动作（接手重建工位 / 重跑 test-gate），不得静默跳过。
2. 若确实要支持"无本地工位"的合并路径，必须有显式且可审计的前置：例如已通过受控接手命令重建工位并重跑 test-gate 证据（证据需绑定当前 base 与 PR head），而不是靠"工位恰好不在"来绕过。
3. receipt 必须显式列出本次合并实际执行了哪些门禁、跳过了哪些；跳过必须需要显式理由，不允许默认跳过。
4. 回归：删除 dev/test 工位后重跑 pr-merge-guarded，必须被拦下而不是合入。

## 边界
- 不放宽任何门禁；不引入 --force / bypass 通道。
- 不实现"pr-create 后交接收工"模式本身（另见 stop_after 交接 raw）；本 raw 只堵门禁漏洞。

## 证据
- docs/system/workspace/scripts/worktree/pr-merge-guarded:1005-1019（一致性 + 对账被条件包住）。
- docs/system/workspace/scripts/worktree/pr-merge-guarded:806-824（测试证据承接被条件包住）。
- docs/system/workspace/scripts/worktree/pr-merge-guarded:646-653（`_attest_test_evidence_equivalent` 本身是 fail-closed，但只有被调用时才生效）。
- docs/system/workspace/scripts/worktree/pr-merge-guarded:730（`_wt_path="$PWD"` 回落）。

> **Freely 治理**：这是 raw issue `raw-20261211T082103Z`。实现前请用 `wt-create --raw-key 20261211T082103Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
