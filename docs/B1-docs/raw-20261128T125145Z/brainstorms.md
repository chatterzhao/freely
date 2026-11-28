# Brainstorms — raw-20261128T125145Z

## 输入

- 来源：自举过程中实际卡死的一个工位 `fix/raw-20260717T121710Z-cluster-drop-verdict`。
- 该工位承载 7 条 raw 的 dropped 判定证据（`docs/B1-docs/raw-*/brainstorms.md` + `issue.md`），共 14 个文档、约 469 行。
- 现象：`freely pr-create-guarded` 在 Step 0b 直接退出，提示 `raw issue phase_state is 'dropped', not 'absorbed'`，没有任何封装命令能把这批文档送上平台。

## 复现与定位

| 层 | 位置 | 判据 |
|----|------|------|
| 上游（阻断点） | `docs/system/workspace/scripts/worktree/pr-create-guarded:55-103` | 分支 raw key 的 `phase_state` **必须**为 `absorbed`，否则 exit 1 |
| 下游（已认可） | `docs/system/workspace/scripts/quality/governance-merge-gate:1065-1084` | `dropped` 允许合并，只要代码文件为 0（`docs/B1-docs/`、`docs/B2-docs/`、`docs/milestones.md`、`AGENTS.md`、`docs/system/workspace/agents/` 白名单之外无改动） |

两层判据自相矛盾：合并门禁已经明确承认「dropped 的判定文档可以进 develop」，创建门禁却不给入口。上游缺失导致下游白名单成为死代码——没有任何 PR 能带着 `dropped` 状态到达它。

## 设计意图还原

`dropped` 的真正禁令是「不能夹带代码」（防止用 dropped 逃逸实现与吸收链），而不是「不能有任何 PR」。判定文档本身是治理产物：它记录某条 raw 为什么不再推进、被谁覆盖。把它永久锁在本地工位，等价于让 develop 的 B1 台账与平台状态长期分叉。

## 候选方案

### 方案 A：把 dropped 判定文档并入任意 absorbed 工位

- 优点：零门禁改动。
- 缺点：语义污染——absorbed 的工位变成「顺带搬运别人的判定文档」，B1 台账的因果链断裂；且每次判定都要借道一个不相关工位，不可持续。
- 结论：排除。

### 方案 B：直接在平台上手工关闭、文档留在本地

- 优点：零改动。
- 缺点：这正是当前状态（debt）。develop 没有判定证据，下一轮 triage 会重新把同一批 raw 当 open 讨论一遍；本会话已因此重复消耗。
- 结论：排除（当前 debt 的成因）。

### 方案 C（采纳）：Step 0b 增加「docs-only closeout」窄通道

- 判据：`phase_state == dropped` 且「相对 base 的变更路径全部落在治理文档白名单内」→ 放行；任一代码路径出现 → 仍然 fail-closed。
- 与 `governance-merge-gate` 的白名单保持同一份定义，避免两处漂移（用单元测试锁死一致性）。
- `absorbed` / `proposed` 行为不变；`absorbed` 仍走 replica 对账。
- 结论：采纳。改动集中在 Step 0b，不新增平台写通道，不放宽下游门禁。

## 边界

- 不接受 `FREELY_SKIP_IBM_GATE` 作为常规手段（那是违规绕过通道，需显式业务理由）。
- 不放宽 `dropped + 代码` 的组合，也不放宽 `proposed`。
- 本 issue 完成后立即用它解封 cluster-drop 工位的文档合并——闭环验证。

## 结论

`dropped` 的文档 PR 需要一条显式、窄、可审计的通道；把「是否夹带代码」作为唯一判据，而不是把「phase 名称」当唯一判据。
