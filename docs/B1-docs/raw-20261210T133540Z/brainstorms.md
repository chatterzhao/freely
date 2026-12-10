# Brainstorms — raw-20261210T133540Z

> 结论：**继续**，单一 candidate `C-20261210T133540Z-A`

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜与多文档交叉

关键词族表（≥3 组，均实搜 `docs/`、`bin/`）：

| 关键词族 | 主要命中 |
|---|---|
| `wt-close platform_state` | `docs/system/workspace/scripts/worktree/wt-close:665,1090-1135` |
| `_local_id_open_replicas` | `wt-close:1096`（仅在本地 state=closed 分支用于对账） |
| `pr-merge-guarded platform_state` | `docs/system/workspace/scripts/worktree/pr-merge-guarded:770` |
| `issue-sync before merge` | `docs/milestones.md`、`wt-close:1090` 注释 |
| `2b_worktree_not_cleaned` | `docs/system/workspace/scripts/runtime/task-lifecycle-scan.py` |

怀疑多份文档：一个工位能否关掉，由「raw issue.md 的 platform_state 字段」「wt-close 的两条 gate 分支」「pr-merge-guarded 的 issue-sync 写入」「scan 的 station 判定」四处共同决定；只读一份必误判。

三类分层表：

| 分层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `wt-close:1082-1135`（读工位 issue.md，open 即拦） | 权威：现状契约 |
| 当前权威恢复点 | 平台 open issue 广搜结果（GitHub #5345 / Gitee IL1Z9I） | 权威：dogfood 一手证据 |
| 历史局部文档 | `raw-20261125T094413Z`（test-gate 证据沿袭，仅处理 commit 等价性） | 背景：不同维度，不覆盖本案 |

矛盾清单：`wt-close:1090` 注释声明「pr-merge-guarded writes platform_state: closed to the worktree before merge」，但本案两个已合并工位（20261209T060938Z / 20261209T080531Z）的 worktree 副本仍为 `platform_state: open`，而 develop 副本为 `closed`。设计声明与实现事实冲突；冲突根因在 adopt/absorb 合并路径未把 develop 侧的 frontmatter 写回工位。

平台 open issue 广搜：GitHub #5345 `https://github.com/chatterzhao/freely/issues/5345`、Gitee IL1Z9I `https://gitee.com/zhaoquan/freely/issues/IL1Z9I`，标题一致 `[RAW-20261210T133540Z] fix: 已合并工位的 worktree issue.md platform_state 停留在 open，wt-close 收口被误拦`，均为 OPEN。可证伪断言：「已合并工位无法 wt-close，尽管平台 issue 已 closed」——本地直读两份 issue.md + dry-run 输出**支持**该断言。无其它 open issue 覆盖此 claim；治理动作：继续。

### 0.1 四行实质结论

1. **外部锚点**：`wt-close:1090` 注释「pr-merge-guarded writes platform_state: closed to the worktree before merge」；`wt-close:1096` 已有 `_local_id_open_replicas` 平台对账能力；实测 dry-run 报「platform_state 未同步，请走正规化流程」；develop 与 worktree 的 `docs/B1-docs/raw-20261209T060938Z/issue.md:26` 分别为 `closed` / `open`。
2. **判定**：**实现未完成（设计正确）**——设计期望合并后工位本地状态与平台一致，但 adopt/absorb 路径没有兑现同步，gate 把「本地缓存滞后」当成「平台未同步」。
3. **与既有断言冲突**：无。CONSTITUTION/LAWS 未要求「本地 open 必须拦」；fail-closed 的对象应是平台真相，而非本地缓存。
4. **影响面**：`wt-close` 的 Phase 2 gate（仅 platform_state 分支）；不改变平台真实未关闭时的 fail-closed 行为；不改变 PR/merge 门禁。

### 0.2 全局适配四问

- **Q1 类别**：生命周期变更（收口路径），不是副本传播、不是治理元数据修复（数据本身在 develop 上是对的）。
- **Q2 职责边界**：与 `pr-merge-guarded`（写入方）共享「platform_state 真相」职责；平台副本状态（issue-sync/平台 API）拥有最终判定，本地 frontmatter 只是缓存。
- **Q3 结构性冲突**：按字面「让每个 worktree 都提交一次 platform_state=closed」会要求给已合并工位再开 PR，是反设计——问题应定为「wt-close 应信平台而非缓存」，不是「缓存没写」。
- **Q4 门禁失配**：现有 gate 测的维度是「本地 frontmatter 字段值」，本轮变更维度是「平台真相」；判据模型需对齐——用已有的 `_local_id_open_replicas` 对账结果决定是否放行，不就地放宽字段检查。

### 0.3 二元决策

**继续**。理由：平台已 closed 而本地缓存滞后是 dogfood 中可复现的真实收口阻塞；平台对账能力已存在，无需新增机制。修法：扩展 wt-close 的 platform_state gate——当本地 open 时先做平台对账，平台确已全 closed 则继续收口，平台仍有 OPEN 或不可读则保持 fail-closed。

## 1. 决策（发散 → 收敛）

- **方案 A（采用）**：在 `wt-close` 的 `WTPLATFORM_MISSING` 分支前插入平台对账：共用 `_local_id_open_replicas`；`rc=3`（平台仍有 OPEN）和 `rc=1`（平台不可读）保持原 fail-closed 文案，`rc=0`（平台全 closed）视为已同步、打印对账证据并继续收口。
- **方案 B（否决）**：要求 pr-merge-guarded 把 platform_state 写回所有工位并 commit——会给已合并工位带来额外提交与重测成本（参见 raw-20261125T094413Z 的元数据提交重测问题），且无法修复历史上已合并的工位。
- **方案 C（否决）**：让用户用 `--skip-platform --reason`——是绕过门禁，违反「禁止绕过门禁」铁律，且每次收口都要人工判断平台状态。

## 2. 验收方向

见 `candidates.md` 的 acceptance_criteria 与 B2 的 `verification/pre-tests.md`。
