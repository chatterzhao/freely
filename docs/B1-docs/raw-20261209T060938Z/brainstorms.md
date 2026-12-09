---
b1_id: B1-20261209T060938Z
phase_state: completed
source_raw: raw-20261209T060938Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1L8T
produced_candidate: C-20261209T060938Z-A
created_at: 2026-12-09
---

# B1_IBM: doing 认领按 session 判归属，release-doing 补校验防抢

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - `release_doing` / `release-doing` / `claim_doing` / `wt_claim_decision` → 命中 `docs/system/workspace/scripts/sync/platform-adapter.py`（1486-1793）、`docs/system/workspace/scripts/worktree/wt-create`（414-470）、`wt-close`（142-160）、`bin/freely-doing`
  - `doing` 标签 / `DOING_LABEL` / `doing-status` / `doing-handoff` / `doing-abandon` → 命中 `platform-adapter.py`、`bin/freely-doing`、`docs/system/workspace/scripts/tests/test-doing-status-readonly.py`、`test-doing-label-consistency.py`
  - `session` / `CODEBUDDY_SESSION_ID` / `CLAUDE_SESSION_ID` / `归属` / `认领` → 命中 `platform-adapter.py`（write_local_ownership / wt_claim_decision）、`test-claim-lease-ttl.py`、`test-wt-create-doing-claim.py`
- 怀疑多份文档: 是——`release_doing`（无归属校验）与 `wt_claim_decision`（已按 session 判 resume/local_owned）语义不对称；本地记录 `device/harness/worktree` 字段与 issue 期望的「session-only」不一致。
- 三类分层表:
  - 当前生效实现（权重：现状）: `platform-adapter.py::release_doing`（1769，无条件摘牌）、`claim_doing`（1679）、`wt_claim_decision`（1726，已部分按 session）、`read_local_ownership`（1534）
  - 历史局部文档（权重：仅背景）: 无。
  - 当前权威恢复点（权重：判据）: `docs/CONSTITUTION.md` §5（禁止绕过门禁/安全边界）、`docs/LAWS.md`（doing 认领生命周期 owner `platform-adapter`）
- 矛盾清单: `release_doing` 无归属校验，任何人都能摘他人 doing（抢夺口子）；`wt_create` 引导文案把「跨设备占用」误导成「本机残留」，促使 agent 去 release 抢夺。

### B0 前置扩展：平台 open issue 广搜

- 平台 open issue 广搜表: `search-all` 调用此前抛 `AttributeError`（工具缺陷）→ GitHub/Gitee 均 **unknown**，不得当作「无命中」；同一 raw 经 `wt-claim-decision` 与平台清单确认无重复治理 issue（本 raw 即唯一 owner）。
- issue 即 claim（待证伪断言）: 本 raw 断言「release-doing 无归属校验 → 可误抢他人 doing」，已由源码审计（`release_doing` 无 `read_local_ownership`/`session` 判断）+ 实测（本会话曾用 `wt-claim-decision` 批量误写空 session 本地记录）验证。
- 多 issue 治理表: 与 raw-20261205T084654Z / raw-20261207T103836Z / raw-20261207T072749Z 是同一能力链路的延续（claim 设计 / 只读决策 / 角色能力），非重复 issue；本 raw 补齐「归属校验 + 人类授权接管」缺口。
- 治理动作: **继续**（fix，补 release-doing 归属校验 + takeover），不 absorbed / 不 dropped。
- 二元决策: 继续——修复缺失的「session 归属校验 + 人类授权接管」能力（证据 https://gitee.com/zhaoquan/freely/issues/IL1L8T）

### 外部锚点（引用原文，至少两类）

1. 设计文档 `platform-adapter.py:1769` `release_doing` 现状：「Remove the `doing` label from the authoritative claim set」——无参数、无归属校验，这就是抢夺口子。
2. 既有汽车测试 `test-wt-create-doing-claim.py::test_release_removes_doing`：断言 release 摘牌成功（旧契约）；本轮按新契约改为「先写 session 匹配的本地记录」。
3. 门禁源码 `platform-adapter.py:1726 wt_claim_decision`：「local_session == current_session → resume」——已有 session 判归属先例，release 应与之对称。
4. 既有同类实现 `platform-adapter.py:1611 handoff_local_ownership`：跨 session 交接用 `previous_session` + audit，本轮 takeover 复用该审计范式。

### 判定（五选一）

**实现不达标**（release-doing 缺少 session 归属校验，且无人授权接管入口）。附证据：`release_doing` 不读本地记录、不看 session；`wt_create` 的 platform_claimed 引导仅给「release-doing」一条出路，未区分「他人占用 vs 自残留 vs 人类授权接管」。

### 与既有断言的冲突

有且必须改：`test-wt-create-doing-claim.py::test_release_removes_doing` 默认「无本地记录也能 release」的旧契约，与新 accept（无本地记录 → block）冲突；本轮更新该测试为「先写 session 匹配记录再 release」。这是 issue 明示的行为变更，非为让本轮通过而削弱断言。

### 影响面

- 契约/门禁: `release-doing` 增参数 `--human-authorized/--reason/--authorized-by`；新增 takeover 判据；不触碰其他门禁。
- 文档: 仅 platform-adapter.py + 测试；`wt_create` 引导文案仅需提示 take over 入口（可后置）。

## 0.1 全局适配反思

- Q1 类别: 流程能力（认领/释放的归属判定）。
- Q2 职责边界: doiang 真源仍是 `platform-adapter` 的 `DOING_LABEL` + claim 生命周期；本 fix 只在其 release 路径补归属校验。
- Q3 结构性冲突: 无——不要求「每文档一工位」「每次同步走 IBM」。
- Q4 门禁失配: 无——归属校验属运行时语义，非文件存在性门禁；用显式测试钉住。

## 1. 研究

- 根因: `release_doing` 未读 `read_local_ownership`、不判 `session`，任何调用者都能摘牌；`doing-abandon` 先删本地记录再 release，与「release 需先判归属」的新契约冲突（需重排顺序）；无「人类授权接管」原子路径。
- 方案: release_doing 改为「session 判归属」——mine（local.session == current.session）放行摘牌；无记录/不同 session 阻塞并给引导；`--human-authorized --reason` 走原子 takeover（rewrite 记录 from→to + reason，保留平台 doing 标签，不删对方 branch/worktree/PR）；`doing-abandon` 先判归属再 abandon+release。

## 2. 决策

- continue → candidate C-20261209T060938Z-A（promoted）→ B2 物化 I-20261209T060938Z-A。