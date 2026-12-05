---
b1_id: B1-20261205T084654Z
phase_state: completed
source_raw: raw-20261205T084654Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL0NEM
produced_candidate: C-20261205T084654Z-A
created_at: 2026-12-05
---

# B1_IBM: wt-create doing 标签认领（跨设备/跨会话抢先占坑）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组；搜 docs/ bin/ .freely/）:
  - 机制名: `wt-create` / `worktree` / `工位` → `docs/system/workspace/scripts/worktree/wt-create`
  - 收口名: `wt-close` / `closeout` / `收口` → `docs/system/workspace/scripts/worktree/wt-close`
  - 标签名: `label` / `labels` / `add_label` / `remove_label` → `docs/system/workspace/scripts/sync/platform-adapter.py`、`docs/system/workspace/scripts/runtime/gitee-issue.py`
  - 治理名: `develop 保护` / `raw 生命周期` / `phase_state` → `docs/CONSTITUTION.md`、`docs/system/workspace/scripts/lifecycle/`
- 怀疑多份文档: 是——`wt-create`（建工位路径）、`wt-close`（收口路径）、`platform-adapter.py`（跨平台标签能力）、`gitee-issue.py`（Gitee 底层 CLI）四处都触及"issue 状态/标签"，但**没有任何一处**有"开工前先占坑"的认领语义。
- 三类分层表:
  - 当前生效实现: `wt-create`（建工位前不检查他人是否在做）、`platform-adapter.py`（`create_issue` 带 label，但**无**对已存在 issue 的加/删标签能力）
  - 历史局部文档: 无独立认领文档
  - 当前权威恢复点: `docs/CONSTITUTION.md §2`（develop 不可直接改/提交）+ `platform-adapter.py`（唯一跨平台写入口）
- 矛盾清单: **多设备/多会话并行做同一 raw 会重复建工位、互相覆盖**——`wt-create` 目前"谁先跑谁建"，第二个照建不误。
- 二元决策: **继续**（内建 doing 标签认领机制）。

### 外部锚点（引用原文，≥2 类）
- 既有写入口 `platform-adapter.py`：唯一允许触碰平台的 wrapper（`create_issue` / `close_issue` / `update_issue` / `add_comment` 等），`create_issue` 已支持 `labels` 参数——证明"标签"是该文件既有语义，可扩展。
- 既有容错哲学 `wt-create`：`raw-reconciliation-gate` / `sync-debt`「不可读的平台是债，不是事实」——认领读失败不应阻塞建工位。
- 治理 `docs/CONSTITUTION.md §2`：develop 不可直接改/提交；任何平台写必须走 wrapper，不得 shell 直连 `gh`/`gitee-issue.py` 写。
- 设计意图 `docs/PROJECT_INTENT.md`：freely 支持多设备/多会话并行驱动 issue 生命周期 → 必须有跨会话可见的"谁在做"信号。

### 判定（五选一）
- **设计不完整**：`wt-create` 缺"开工前占坑"步骤；`platform-adapter` 缺"给已存在 issue 加/删标签"能力。→ 补 `doing` 标签认领（claim-doing）+ 收口释放（release-doing）。

### 与既有断言的冲突
- 无（新增一个标签 + 两个 CLI 子命令；不改 `wt-create` 既有参数/resume/恢复语义，认领只加在"全新创建"路径）。

### 影响面
- `platform-adapter.py`（`add_label`/`remove_label` + `claim_doing`/`release_doing` + CLI）
- `wt-create`（建工位前认领检查）
- `wt-close`（三处关闭成功点释放 doing）
- 新增 AT + `bin/test-all` 登记

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（并行协作 / 冲突避免）
- Q2 是否新增真源: 否——`doing` 只是平台 issue 上的一个标签，不是本地新文档/新状态机；本地 `phase_state` 三态不变。
- Q3 是否引入第二判断源: 否——认领的"事实"来自平台标签，由唯一写入口 `platform-adapter` 读写。
- Q4 失败语义: 读失败 → degraded/sync-debt、不阻塞（与既有"不可读是债"一致）；任一平台已有 doing → 认领失败、不建工位。

## 1. 问题与根因

- **现象**：多设备 / 多会话（多 AI 实例）并行时，会同时抢做同一个 issue，导致重复劳动、互相覆盖、浪费算力与 token。
- **根因**：`wt-create` 在创建工位前不检查任务是否已被他人认领，谁先跑谁建工位，第二个照建不误。平台 issue 上也没有一个"正在做"的可见信号。

## 2. 设计（方案 A：平台 doing 标签认领）

1. `wt-create` 在**创建工位之前**，对 raw issue 在各配置平台上检查 `doing` 标签。
2. **任一平台已有 `doing`** → 认领失败：不建工位，打印 **AI 可读**的失败提示，退出非 0。
3. **所有平台都无 `doing`** → 给各平台 issue 打上 `doing`，继续正常建工位。
4. **幂等**：同一会话重跑（resume）不因自己打的 `doing` 而失败（认领检查只在"全新创建"路径，resume/恢复跳过）。
5. 任务结束/放弃时摘掉 `doing`（`wt-close` / `dropped` 收口时释放），供下一个人认领。

### 认领失败提示（AI 会读，务必写清）
- 这个任务已被他人认领（doing），请去找其他任务做，不要在本任务上建工位/改代码；
- 额外提醒：与这个被占任务**有依赖关系或紧密联系**的任务，也建议不要认领（避免与对方冲突/返工）；
- 说明如何查看/释放（`doing` 由持有者在其收口时释放）。

### 备选方案（已否决）
- 设备级 lease / 本地 DB 锁：跨设备不可见、需要额外基础设施、与"平台 issue 是唯一真源"哲学冲突 → 否决。
- 只 `wt-create` 本地标记：跨设备不可见，等于没做 → 否决。

## 3. 唯一改动范围
1. `platform-adapter.py`：`add_label`/`remove_label`（GitHub REST + Gitee `gitee-issue.py` CLI）；`claim_doing`/`release_doing`；CLI `claim-doing`/`release-doing`。
2. `wt-create`：建工位前调用 `claim-doing`。
3. `wt-close`：三处关闭成功点释放 `doing`。
4. AT `test-wt-create-doing-claim.py` + `bin/test-all` 登记。

## 4. 不退化边界
- 不改 `wt-create` 参数/幂等 resume/恢复语义；认领只加在"全新创建"路径。
- 不改 raw 生命周期三态；`doing` 只是平台标签，不是新真源。
- 认领读失败 → degraded、不阻塞（与既有"不可读是债"一致）。
- 不自动改 issue 正文/标题；只操作 `doing` 标签。
- 不改 `create_issue` 既有 `labels` 行为。

## 5. 验收
- 无 `doing`：`claim-doing` 各平台打标并返回 acquired；`wt-create` 正常建工位。
- 有 `doing`：`claim-doing` 返回 claimed + holders，不写；`wt-create` 拒绝、打印 AI 可读提示、不建工位。
- 幂等 / release：`release-doing` 两端能摘除；`wt-close` 三处调用。
- 基线（develop）红：`claim_doing`/`release_doing` 不存在（AttributeError）。
