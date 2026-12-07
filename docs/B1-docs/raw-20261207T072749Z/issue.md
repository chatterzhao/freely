---
schema_version: '1'
local_id: raw-20261207T072749Z
kind: raw
phase_state: proposed
absorbed_into: ''
platform_ids:
  github:
    issue_id: '4953'
    url: https://github.com/chatterzhao/freely/issues/4953
    synced_at: ''
  gitee:
    issue_id: IL10QM
    url: https://gitee.com/zhaoquan/freely/issues/IL10QM
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-07T07:27:49Z'
updated_at: '2026-12-07T08:59:45Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children: []
source_candidate: ''
completed_at: ''
closeout_note: ''
severity: P2
---

# feat: 主仓权威 + 次仓只做 issue 入口（不推代码）

## 背景

当前平台模型是「强一致多平台」：`FREELY_REPO_PLATFORMS` 里每个平台都必须可读、可写、副本一致，否则整条命令 fail-closed。国内访问 GitHub 抖动时，wt-create / pr-create / pr-merge / wt-close 被反复拦下。

**本 issue 于 2026-12-07 按评论重定界**：不再做「primary + 尽力同步镜像」，改为 **主仓权威 + 次仓只做 issue 入口（不推代码）**。原 §3–§8 的 mirror 副本、sync-debt 重放、strict 模式随之作废（见 §四）；`comment-platform-1` 的续写内容同时作废。

## 一、现状：平台耦合点（代码证据）

| # | 耦合点 | 证据 | 新模型处置 |
|---|---|---|---|
| 1.1 | 门禁默认 fail-closed | `worktree-common.sh:339` 不带 `--allow-degraded`；`raw_reconciliation.py:283-285` | 门禁只对主仓做事实判定 |
| 1.2 | 不确定性被当成事实 | `platform-adapter.py:1409-1415` 静默丢弃 handler 返回非 dict 的平台，`search <key>` 分不清「传输失败」与「无匹配」 | 入口仓读失败必须是 unknown，禁止退化为 missing |
| 1.3 | 部分写成功被当成失败 | `cmd-update.sh:52-59`；`pr-merge-guarded:621-634` 非零即 abort；`lib-platform.sh:82-86` 让 GitHub 写失败不可检测 | 生命周期不再写入口仓 |
| 1.4 | 任一远端推送失败即中止 | `pr-merge-guarded:406-420`、`:518-543` 遍历所有 remote；`platform-adapter.py:1723-1736` 对「远端存在但未配置」fail-closed | 直接消除：入口仓不推代码 |
| 1.5 | 不可读即不能证明关闭 | `wt-close:1075-1107` | 只证明主仓已关闭；入口仓由清扫脚本异步补 |
| 1.6 | 认领部分成功导致 labels 分叉 | `claim_doing`（`:1138-1186`） | 只在主仓认领 |
| 1.7 | 远端名硬编码 + 回退陷阱 | `pr-merge-guarded:739-788`、`wt-close:1718-1745`；`remote_name()`（`:117-133`）唯一远端回退 | 远端解析必须按角色 |

## 二、目标

1. **主仓权威**：主仓决定归属、生命周期状态、合并/关闭是否成立；主仓不可用 → fail-closed（硬约束不变）。
2. **次仓只做 issue 入口**：只读 + 尽力写（评论/关闭），不推代码、不建 PR、不做副本对账事实。
3. **搬运 + 清扫**：入口 issue 确定要做 → 搬到主仓，评论登记主仓 URL 后关闭；脚本定期扫 open issue 补评论 + 关闭。重试与超时有上限，不保证成功，绝不阻塞。
4. **不静默降级**：所有「尽力」必须留显式待办（`LAWS.md` 4f/4g）。单平台配置行为不变。

## 三、模型

### 3.1 角色配置（以配置文件为准）
- `FREELY_PRIMARY_PLATFORM`：主仓，必须可读写；缺省 = `FREELY_REPO_PLATFORMS` 首个
- `FREELY_INTAKE_PLATFORMS`：入口仓，只读 + 尽力写；缺省 = 其余
- `FREELY_CI_PLATFORM` + `FREELY_CI_REQUIRED`：CI 能力角色，见 §3.3
- 缺角色配置时由 `freely doctor` / `freely init` 在合适时机引导补齐，不静默猜测

### 3.2 角色语义
| 环节 | 主仓 | 入口仓 |
|---|---|---|
| 读 | 必须成功，否则 fail-closed | 失败 = unknown，记待办，不阻塞 |
| issue 创建/更新/关闭 | 必须成功 | 不参与生命周期 |
| 认领 doing | 必须成功 | 不打 doing |
| 副本对账 | 事实级（missing/diverged 阻塞） | 不参与事实判定 |
| git push / PR / merge | 必须成功 | 永不 |
| 搬运 | 建 issue | 评论主仓 URL + 关闭 |
| 清扫 | — | 已搬运仍 open → 补评论 + 关闭 |

### 3.3 CI 是能力角色，不是副本角色
只有 GitHub 有免费 Actions，而本仓在 Windows 开发，Actions 的 `verify` job（`bin/test-all --ci` + cross-platform gate 跑在 ubuntu-latest）是目前唯一的 Linux 证据。因此 CI 必须独立成角色：CI 平台按需接收**分支推送**触发流水线，与主仓推送解耦；`FREELY_CI_REQUIRED=0`（默认）只作证据/待办、不阻塞，`=1` 则等待 check run 成功后才允许合并。本机 dogfood：primary=gitee、intake=github、ci=github、required=0。

### 3.4 搬运与清扫（幂等）
- 触发：**只在 `wt-create` 时自动搬运**（入口 issue 被选中开工位即视为「确定要做」）
- `freely issue-migrate`：入口 issue → 主仓 issue；建之前按 `freely-raw-meta.local_id` 在主仓查重，命中则复用
- `freely issue-sweep [--platform] [--dry-run]`：扫入口仓 open issue，已带搬运标记的补评论（已评论则跳过）+ 关闭；超时/重试有上限；失败写 `.freely/state/sync-debt.json`（`sync-debt.py` 已有 record/list/clear）
- 周期宿主：仓库无 OS 级 cron/schtasks，复用 daemon 已有的 `while true; sleep N` watcher

## 四、相对原提案作废的部分

strict 全平台一致模式、mirror 副本对账与 content_diverged 判定、mirror 写失败的 debt 重放（含 `sync-debt retry`）、doing 双端最终一致、多 primary、mirror 长期不可用自动降级——入口仓不再持有副本，也不再接收代码，这些全部不需要。

## 五、验收标准

1. 入口仓不可读/不可写时，wt-create → pr-create → pr-merge → wt-close 只依赖主仓即可走完，不再 abort。
2. 入口仓收不到任何 git push / PR；`pr-merge-guarded` 的 all-remotes 循环与硬编码远端名移除。
3. 入口 issue 在 wt-create 时自动搬运到主仓；`issue-sweep` 能补评论 + 关闭，重复执行不产生重复 issue 与重复评论。
4. 主仓不可用 → 仍然 fail-closed；单平台配置回归不变；缺角色配置时给出可操作引导。
5. 状态面可见：未搬运/未关闭的入口 issue 清单，以及 CI 平台最近一次结果。

## 六、分阶段

- 阶段 1：角色配置 + 代码/推送/PR 只走主仓 + 门禁只对主仓做事实判定 + 认领只走主仓（解 1.1–1.7）
- 阶段 2：wt-create 自动搬运 + `issue-sweep`（幂等、超时、可重试、不阻塞）
- 阶段 3：CI 角色与等待策略 + 状态面 / doctor 体检 / 文档收敛

## 七、开放问题

1. 主仓是否允许中途切换？切换时已搬运的 `local_id` 如何对账？
2. `FREELY_CI_REQUIRED=1` 时的等待上限与失败降级策略？
3. `platform_state` 与 sync-debt 的关系：是否改为「主仓事实 + 待办清单」？

> **Freely 治理**：这是 raw issue `raw-20261207T072749Z`。实现前请用 `wt-create --raw-key 20261207T072749Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-platform-1
- source: platform
- event: mirrored

## 续：正文第 3.5 节之后（平台正文 80 行上限截断，此为完整补录）
### comment-platform-2
- source: platform
- event: mirrored

是否可以这样研究考虑，主仓外，只用来管理issue。不推代码？也是一样主平台 issue 为主，次要仓库尽力读和更新。次平台的issue 会确定要做则搬运到主平台，并在评论登记主平台 issue url，然后关闭次平台。也是尽量操作。写一个脚本对 open的用脚本定期扫了加主平台已经搬运的 issue 到评论，之后关闭，脚本进行。重试和超时即可，不保证成功，不阻塞其他。思考，如果是这样。那上面的那些方法应该思考怎么做，是否直接关闭这个 issue,重新建。
