---
schema_version: '1'
local_id: raw-20261211T055438Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261211T055438Z-A
platform_ids:
  gitee:
    issue_id: IL23NV
    url: https://gitee.com/zhaoquan/freely/issues/IL23NV
    synced_at: ''
  github:
    issue_id: '5373'
    url: https://github.com/chatterzhao/freely/issues/5373
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-11T05:54:40Z'
updated_at: '2026-12-11T14:41:35+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261211T055438Z-A
source_candidate: ''
completed_at: '2026-12-11T07:10:00Z'
closeout_note: ''
severity: P1
---

# fix: wt-adopt-pr must pull the PR branch and resume after pr-create

<!-- workflow_kind: fix -->

## 现象

现有「接手他人 PR」的入口 `freely wt-adopt-pr`（raw-20261208T124327Z / I-20261208T124327Z-A，已合入 develop；`bin/wt-adopt-pr` → `docs/system/workspace/scripts/worktree/wt-adopt-pr`）设计错误，无法完成「接手 = 完整复现别人开发工位，并从 pr-create 成功之后继续」。

两个必须覆盖的场景：
1. `[workflow] stop_after = "pr_create"`（`docs/system/workspace/scripts/runtime/merge_lane.py`，raw-20261208T152157Z）：worker 提完 PR 就结束任务，由专职 merge agent 接手。
2. 自己提了 PR 后中断（平台刚创建成功就断；或 PR 创建后本地又有更新但没重新推到已创建的 PR）。

现状：这两类都没有合规、可用、语义正确的接手路径。

## 证据（现有实现）

1. 不是「拉 PR 分支」，而是「新建分支再硬重置」：
   - `wt-adopt-pr:172-179` 调 `wt-create --raw-key ... --slug "${SLUG}-adopt"` 建出**新分支**（如 `fix/raw-<key>-<slug>-adopt`），`wt-adopt-pr:183-186` 再 `git fetch <platform> <head_ref>` + `git reset --hard FETCH_HEAD`。
   - 本地分支名 ≠ PR head ref，后续必然产生**第二个 PR**、原 PR 永不更新：`platform-adapter.guarded_pr_update` push 的是本地分支名，`ensure_pr` 按 head ref == branch 匹配（`platform-adapter.py:876-906` GitHub / `1317-1332` Gitee，且 Gitee 还要求 head.user == owner，fork PR 永远匹配不上）。
   - `pr-merge-guarded:1019-1021` 用 `gh pr list --head "$source_branch"` 找 PR → 命中的是新 PR，原 PR 永远 open；`pr-merge-guarded:1115-1117` 还写死 `close-pr github`。
   - 脚本结尾却打印 `pr-create-guarded # pushes back to the ORIGINAL PR branch`（`wt-adopt-pr:206`），与实际行为不符。

2. 复用 wt-create 的「按 issue 新建」门禁，而接手场景恰好全部踩雷：
   - pr-create 要求 `phase_state=absorbed`（`pr-create-guarded` Step 0b + `worktree/phase_gate.py`），而 `wt-create:519-542` 对 `absorbed|completed|dropped` 直接拒绝，除非 `--reopen`；`--reopen` 又把 phase_state 写回 `proposed`，反而被 pr-create Step 0b 拒绝 → 死循环。
   - `wt-create:491-509` fuzzy-match：本地已有任何含 `raw-<key>` 的分支/工位即拒绝 → 同机中断恢复（场景 2）无路可走。
   - `--take-over` 是空操作：`wt-adopt-pr:157-160` 调 `release-doing <key>`（无 `--human-authorized` / `--reason`），而 `platform-adapter.release_doing:1821-1833` 在 `claim_ownership_decision` 非 self 时直接 `blocked`；本地 ownership 记录也没清（未走 `doing-abandon` / `doing-handoff`），随后 wt-create 的 `wt-claim-decision` 仍 rc=3 拒绝。理由只 echo 到 stderr，没有审计落盘。

3. 绕过 platform-adapter（唯一平台 API owner）并硬编码：
   - 直接 `gh api` 与 `curl https://gitee.com/api/v5/repos/zhaoquan/freely/...`，仓库写死 `chatterzhao/freely`、`zhaoquan/freely`；不读 `.freely/config.toml` 的 `FREELY_REPO_PLATFORMS / PRIMARY / INTAKE`。
   - 远端名写死 `REMOTE="$PLATFORM"`（`wt-adopt-pr:182`）：本仓 remote 只有 `github` 与 `origin`（origin=gitee），**没有 `gitee` remote** → 接手 Gitee PR（本仓 primary 就是 gitee）时 `git fetch gitee <head>` 直接失败。`platform-adapter` 已有 `remote_name()` 真源。
   - 重复 PR 检查只翻第一页（`per_page=100`，Gitee 无分页），且只看 merged，不看同 raw 的其它 open PR。

4. 没有接上 pr-create 之后的任何一步，反而要求重跑 pr-create：
   - pr-create 成功后仍有真实文档动作：`pr-review-guarded:439-460, 850-866` 写 `docs/B2-docs/{epic}/{story}/raw-<key>/code-reviews/pr-review-raw-<key>.md`、把 I-* `done_b2_ibm → completed`、commit + push；`pr-merge-guarded:706-751` 合并前 `merge_issue_sync.py --apply` 改 raw/linked issue 文档再 commit + push。
   - 这些产物是「本地 commit + push」，中断即丢；跨设备接手时平台 PR head 不含这些文档 → `pr-merge-guarded:926-957` 读不到 `pr-review-raw-<key>.md` 直接拒绝。
   - 反过来重跑 pr-create 也走不通：Step 2c2 阶段审查签名来自本机 `freely.db`（`agent_working._db_rpc`），Step 2d pretests 证据来自测试工位 `.freely/run/workcell-state.env` / `test-gate.env`，新设备都没有。

5. 中断 / 未推送残留完全没有处理：直接 `reset --hard` 到平台 head，既不检测 PR head 与本地是否分叉，也不提示「未推送提交不可恢复」；同机已有原工位时不会 resume，只会撞 fuzzy-match 拒绝。

6. 测试工位同步脆弱：`wt-adopt-pr:191-193` 的 `fetch ... || true` 吞掉失败后 `reset --hard "$HEAD_SHA"`（API 拿的 sha）；不更新 `test-gate.env` 的 `LAST_TESTED_COMMIT`；fork PR 的 head 分支不在本仓 remote，必然拉取失败——而「外部贡献者 PR」正是该命令的立项理由。

7. 其它：不校验 PR base（只判 `state=open`），`hotfix/*` 会被当成 fix lane；`contracts/commands/wt-adopt-pr.yaml` 仍是 scaffolded（`platform_writes` / `gates` 全空），而该命令实际有平台读 + 平台写 + 破坏性 `reset --hard`；`test-wt-adopt-pr.py` 9 个用例全是对脚本源码的字符串断言，pre-tests 的端到端项自述「端到端合并受平台 develop 分叉阻塞（记录为 debt）」，真实行为从未验证。

## 根因

把「接手」建模成「按 issue 新建工位 + 把内容硬重置成 PR head」，而不是「以平台 PR 为真源复现工位 + 从 pr-create 成功之后继续」。前者继承了 wt-create 的新建语义与门禁（raw 必须可认领、必须非终态、本地必须无同名工位），又用新分支名切断了与原 PR 的身份绑定，于是既过不了门禁，也接不上原 PR。

## 影响

- stop_after=pr_create 的专职 merge lane（`merge_lane.py` 明确要求接管走 `wt-adopt-pr --take-over --reason`）实际不可用。
- 中断后无人能合规接手，只能手工改名 / 绕过门禁，或重开一个重复 PR。
- 跨设备接手会静默丢弃「PR 创建后本地未推送」的提交与 pr-review / issue-sync 产生的文档状态。

## 修复方案（期望设计）

1. 入口形态像 wt-create，但**以 PR 为真源**：入参平台 PR id/ref → 经 platform-adapter 解析 PR（head repo/ref/sha、base、state、labels）→ 由 head 分支（或 PR 关联 issue）解析 raw key → 按 raw key 定位平台分支。
2. **拉分支而不是新建分支**：把平台 PR 的 head 分支**原名**拉到本地并挂成 dev 工位（本地分支名 == PR head ref），保证后续 push / ensure_pr / merge 命中的就是原 PR，绝不产生第二个 PR；显式处理 fork head（按 head repo 拉取）。
3. **内部按 wt-create 同源逻辑补建测试工位**：seed、`.freely` 状态、`test-gate.env`、`sync-tooling`、base = 被接手的 dev 分支，并保证 dev/test 一致性可被门禁判定。
4. **从 pr-create 成功之后接上**：接手后的下一步是 pr-review-guarded → pr-merge-guarded → wt-close，不得要求重跑 pr-create-guarded；必须补齐 / 复现 pr-create 之后的文档动作（review 文档、I-* phase_state、merge 前 issue-sync），并对「PR 已创建但本地未推送」做显式检测与 fail-closed 或告警（跨设备不可恢复的部分必须说清）。
5. 门禁不放宽，但按接手语义重定义：claim 转移（issue doing + PR doing + 本地 ownership）必须真正生效并留审计；raw 终态不得靠 `--reopen` 绕；本地已有同 raw 工位时走 resume 而不是拒绝。
6. 平台访问一律走 platform-adapter（配置的平台 / 角色 / 真实 remote 名），不再硬编码仓库与 remote 名。
7. 契约测试改为断言行为（本地分支名 == PR head、只更新原 PR 不新建 PR、claim 真正转移、fork 可拉取、接续步骤从 pr-review 开始），并真跑一次端到端接手 + 合并；`contracts/commands/wt-adopt-pr.yaml` 补齐 inputs / platform_writes / gates 并置 audited。

## 验收

- 给定 open PR（自有分支与 fork 分支各一），一条命令在本地复现 dev 工位 + test 工位，本地分支名与 PR head 一致，后续只更新原 PR、不新建 PR。
- 接手后不重跑 pr-create-guarded 即可进入 pr-review-guarded → pr-merge-guarded → wt-close 并合并成功。
- 中断残留与未推送分叉可被检测并 fail-closed / 明确告警；同机已有工位走 resume。
- claim 转移有平台与本地审计记录；契约测试断言行为而非源码字符串；端到端真实合并一次。

> **Freely 治理**：这是 raw issue `raw-20261211T055438Z`。实现前请用 `wt-create --raw-key 20261211T055438Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
