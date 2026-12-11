---
b1_id: B1-20261210T080526Z
phase_state: completed
source_raw: raw-20261210T080526Z
source_url: https://github.com/chatterzhao/freely/issues/5255
produced_candidate: C-20261210T080526Z-A
created_at: 2026-12-11
---

# B1_IBM: wt-adopt-pr 混淆 Freely 安装根与目标项目根

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- 关键词族表（搜 docs/ bin/ .freely/）:
  - 命令名 `wt-adopt-pr` → `bin/wt-adopt-pr:3`、`docs/system/workspace/scripts/worktree/wt-adopt-pr:11`、`docs/system/workspace/scripts/tests/test-wt-adopt-pr.py`
  - 机制名 `ROOT_DIR` / `SELF_ROOT` / `FREELY_ROOT` → `wt-adopt-pr:11`、`wt-create:330`（`git rev-parse --show-toplevel`）、`runtime/freely:32`（`SELF_ROOT` 5 级）、`runtime/freely:4645`（`FREELY_HOME=$SELF_ROOT`）
  - 字段名 `freely_root` / `dev_project_root` → `docs/B1-docs/raw-20261210T102417Z`（全局统一方案）、`network-proxy-resolver.sh:18-20`
  - raw key `raw-20261210T080526Z` → 本目录 `issue.md`、GitHub #5255 / Gitee IL1W66
- 怀疑多份文档: 是。同一个「根」概念在运行时脚本、worktree 薄封装、worktree 实现脚本中各有不同定义，且存在 `FREELY_ROOT` 覆盖层与 `FREELY_HOME` 读写不一致的历史债务。只读一份必误判。
- 三类分层表:
  - 当前生效实现: `docs/system/workspace/scripts/worktree/wt-adopt-pr:11`（`ROOT_DIR=${FREELY_ROOT:-.../../../../..}`）、`bin/wt-adopt-pr:3`（薄封装，调用实现脚本时不传根）、`bin/freely:dispatch`（`exec bash .../wt-adopt-pr` 未设置 FREELY_ROOT）
  - 历史局部文档: `docs/B1-docs/raw-20261210T080526Z/issue.md`（本轮 dogfood 实测记录）、`docs/B1-docs/raw-20261210T083136Z`（FREELY_HOME 读写分叉）
  - 当前权威恢复点: `runtime/freely:32` 的 `SELF_ROOT`（脚本相对定位）、`wt-create:330` 的 `git rev-parse --show-toplevel`（cwd 项目根）、`raw-20261210T102417Z` 的 `freely_root`/`dev_project_root` 命名约定
- 矛盾清单:
  1. `wt-adopt-pr:11` 默认 `../../../..` 从 `.../worktree` 退 4 级得到 `docs/`，不是仓库根；而 `bin/freely` 调用它时不注入 `FREELY_ROOT`，生产路径必然落到 `docs/bin/freely`（不存在）。
  2. `wt-adopt-pr` 把 `ROOT_DIR` 同时用于工具路径（platform-adapter、bin/freely、seed）和项目路径（`git -C` 建 worktree），自举时两者相等掩盖 bug，用户项目必然错。
  3. 测试 `test-wt-adopt-pr.py:104` 用 `FREELY_ROOT=str(self.project)` 让工具根==项目根，从不构造分离场景，因此静态/行为测试全绿也不覆盖本 bug。
  4. `FREELY_HOME` 写 = `$SELF_ROOT`（`freely:4645`），读 = `~/.freely`（`install_state.py:47`），与工具根语义分叉（raw-20261210T083136Z 另案）。
- 平台 open issue 广搜（`platform-adapter.py search-all 'wt-adopt-pr' 'ROOT_DIR' 'FREELY_ROOT'`）:
  - github #5255（本 raw，OPEN，doing）— 可证伪断言「生产路径 ROOT_DIR 落到 docs/ 且双根混淆」，验证：支持（脚本相对定位 + 调用链 + 测试 fixture 三处证据）。
  - github #5256 / gitee IL1Y6B（raw-20261210T102417Z，OPEN）— 可证伪断言「根路径需要全局统一为 freely_root/dev_project_root」，验证：支持（本 issue 是该全局问题的具体实例）。
  - gitee 其余命中（IL1WM3 / IL1Z8D / IL28C5）为不同主题的广泛关键词命中，与本 raw 部分覆盖或无直接关系。
  - 两平台均返回 ok，无 unknown。
- 多 issue 治理表:
  - #5255 与 #5292（102417Z）**依赖排序**：#5292 定义全局命名模型，#5255 是其中一个具体实例。本 raw 只修 `wt-adopt-pr` 一个命令，但变量命名向 `freely_root`/`dev_project_root` 约定对齐（用 `SELF_ROOT` 表工具根、`DEV_PROJECT_ROOT` 表项目根），避免各自改名后再分叉；全仓统一改名由 #5292 负责，不在本 raw 范围。
  - #5256（源码目录迁移可行性研究）与本 raw 仅主题相邻，不吸收。
- 二元决策: **继续**（方向：在 `wt-adopt-pr` 内拆分工具根与项目根，工具根用 SELF_ROOT/FREELY_ROOT 覆盖，项目根用 cwd 的 `git rev-parse --show-toplevel`；补端到端测试构造工具根≠项目根场景；自举场景继续通过）。

### 外部锚点（引用原文，至少两类）

- 实现（目标脚本）: `docs/system/workspace/scripts/worktree/wt-adopt-pr:11`「`ROOT_DIR="${FREELY_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../.." && pwd -P)}"`」——默认少退一级。
- 调用方: `bin/freely` 的 wt-adopt-pr 分发「`exec bash "$ROOT_DIR/docs/system/workspace/scripts/worktree/wt-adopt-pr" "$@"`」——未注入 `FREELY_ROOT`。
- 既有正确模式: `docs/system/workspace/scripts/worktree/wt-create:330`「`ROOT_DIR="$(git rev-parse --show-toplevel)"`」、`runtime/freely:32`「`SELF_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../../../.." && pwd -P)"`」。
- 既有测试: `docs/system/workspace/scripts/tests/test-wt-adopt-pr.py:104`「`FREELY_ROOT=str(self.project)`」——工具根与项目根恒等，盲区来源。
- 设计文档: `docs/B1-docs/raw-20261210T102417Z/issue.md`（全局 `freely_root`/`dev_project_root` 约定）。

- 判定（五选一，附证据）: **bug（实现偏差）**。`ROOT_DIR` 层级错误且其双重语义未被拆分；工具根与项目根在用户项目场景下不等。
- 与既有断言的冲突: 无。修复不放宽任何 gate（doing claim、duplicate PR、base lane、unpushed divergence 全部保留）。
- 影响面: `docs/system/workspace/scripts/worktree/wt-adopt-pr`（实现）、`docs/system/workspace/scripts/tests/test-wt-adopt-pr.py`（补 E2E 场景）；不触碰 `wt-create`、不触碰全局根命名（#5292 范围）。

## 0.1 全局适配反思（四问）

- Q1 类别: bug 修复（路径解析） + 流程能力（用户项目场景可用）。
- Q2 职责边界: 工具根语义属于 `runtime` / 安装层（SELF_ROOT / FREELY_ROOT）；项目根语义属于 worktree 层（wt-create 的 `git rev-parse --show-toplevel`）。本轮明确两者在 `wt-adopt-pr` 内分离，不改写其他命令。
- Q3 结构性冲突: 无。按字面实现不会要求「每个项目一个工具根」之类反设计；两根本来就是不同职责。
- Q4 门禁失配: 现有测试门禁测的是「PR head 名 / fail-closed / audit」等行为维度，本轮变更维度是「路径根解析 + 用户项目场景」。维度不一致 → 补一条端到端测试锁定分离场景，不绕过任何门禁。

## Input

- 现象、证据、期望、边界见 `docs/B1-docs/raw-20261210T080526Z/issue.md`。

## Problem

- `wt-adopt-pr` 的默认 `ROOT_DIR` 退级错误（4 级落到 `docs/`），生产调用链未注入 `FREELY_ROOT`，导致 `bin/freely` 与 `worktree-common.sh` 解析失败。
- 同一个 `ROOT_DIR` 同时承担工具根与项目根；自举场景两者相等掩盖 bug，用户项目场景（FREELY_HOME ≠ 项目根）必然在建 worktree 时操作错误仓库。
- 现有测试用 `FREELY_ROOT=项目根` 构造 fixture，无法暴露根混淆。

## Brainstorm

### Option A: 拆分 SELF_ROOT / DEV_PROJECT_ROOT + 补分离场景 E2E 测试（推荐）

- `SELF_ROOT="${FREELY_ROOT:-<script 相对 5 级>}"` 只用于工具文件（adapter、seed、bin/freely、worktree-common、FREELY_HOME 写入）。
- `DEV_PROJECT_ROOT="$(git rev-parse --show-toplevel)"` 只用于项目操作（`git -C`、worktree 路径、`.freely` 本地状态、sync-tooling source）。
- `_adapter` 的 `FREELY_PROJECT_ROOT` 指向 `DEV_PROJECT_ROOT`。
- 新增 E2E 测试：临时目录里「安装根」与「用户项目根」分离，调用 adopt 后断言 worktree 建在用户项目旁、工具从安装根解析，且所有 gate 仍生效。
- 优点：一处定义两个根，命名向 #5292 约定靠拢；端到端锁定用户项目场景。缺点：需同时改实现与测试，必须有 RED-GREEN。

### Option B: 仅把退级改为 5 级，保留单一 ROOT_DIR

- 优点：改动最小。缺点：用户项目场景仍把 worktree 建到工具根，核心 bug 未修。否决。

### Option C: 由 bin/freely 显式注入两个根环境变量

- 优点：调用方显式。缺点：改变 bin/freely 调用契约，影响面外溢到其他 thin 命令；且脚本仍可能被直接 `bash` 调用而失效。否决。

### Option D: 等待 #5292 全局统一后一次性重命名所有根

- 缺点：#5292 范围大、周期长，本 raw 一直无法关闭；#5292 自身也标注需要具体实例先行。否决（改为依赖排序：本 raw 先行并与约定对齐）。

## Decision: Option A

- 理由：直接修复生产路径与用户项目场景，E2E 测试可证伪；命名向 #5292 约定对齐，避免后续二次分叉；所有 gate 保持。

## Candidate

- candidate_id: C-20261210T080526Z-A
- status: promoted
- milestone: M-20261210T080526Z-A
