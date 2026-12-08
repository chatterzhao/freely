---
schema_version: 1
local_id: raw-20261208T152157Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261208T152157Z-A
platform_ids:
  github:
    issue_id: '5117'
    url: https://github.com/chatterzhao/freely/issues/5117
    synced_at: ''
  gitee:
    issue_id: IL1FQI
    url: https://gitee.com/zhaoquan/freely/issues/IL1FQI
    synced_at: '2026-12-08T15:45:06Z'
primary_platform: github
canonical_issue_path: null
last_synced_comment_at: {}
hash: null
created_at: '2026-12-08T15:21:57Z'
updated_at: '2026-12-08T15:45:06Z'
intake_id: null
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261208T152157Z-A
source_candidate: null
completed_at: '2026-12-08T15:45:00Z'
closeout_note: null
---


# feat: Freely 循环支持停在 pr-create，委派专职 pr-merge agent，PR doing 认领与超时接管

## 背景
Freely 自举时自己跑完整流程（B1→B2→RED→dev→GREEN→pr-create→pr-merge→wt-close）。pr-merge 前若上游 develop 变化，需要合并上游并重跑测试/门禁，耗时很长；由于流程自己全包，经常出现「刚合并完，别人又合并了，又进测试」，一直在测试循环中，无法继续推进下一个任务。

## 期望
1. `.freely/config.toml` 增加循环模式配置（例如 `[workflow] stop_after = "pr_create"` 或等价键）：worker 完成 pr-create 后即回到任务源取下一个任务，不再自行 pr-merge；可配置为 full / pr_create_only 两态，默认保持现有行为。
2. 支持专门委派一个 agent 负责 pr-merge：只挑 open、指向 develop、非自己产出的 PR 做合并；已有 `freely wt-adopt-pr <pr-ref> [--take-over]` 可作为接手入口，但要补「专职 merge lane」的发现与调度。
3. PR 认领用 `doing` 标签：发现目标 PR 已带 doing → 其他 agent 跳过，避免多开发者各自派 merge agent 抢同一个 PR。
4. doing 超时接管：doing 标签存在超过 1 小时（阈值可配置）且仍未合并 → 其他 agent 可以 take-over（复用 wt-adopt-pr --take-over 的理由机制，留审计）。
5. 最后一个 doing 的抢做规则：若某开发者抢到 doing 但实际没空做，允许其他 agent 在说明原因后接管，避免死等。

## 边界
- 不放宽任何 pr-merge / promotion / protected branch 门禁；只是改变「谁在什么时候做」的调度。
- 不删除历史 merge commit；不改变 PR 的 CI/approval 要求。
- 不重复实现已有 `wt-adopt-pr` 能力，优先在其上扩展。

## 已有能力核对
- `freely wt-adopt-pr <pr-ref> [--take-over --reason]` 已能把他人 PR 接成合规工位并同步 test 工位（raw-20261208T124327Z 已合入 develop）。
- 当前 config.toml 无 loop/stop_after 类参数；Gitee/GitHub open issue 中无同类诉求。

> **Freely 治理**：这是 raw issue `raw-20261208T152157Z`。实现前请用 `wt-create --raw-key 20261208T152157Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
