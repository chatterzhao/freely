---
b1_id: B1-20261210T133154Z
phase_state: completed
source_raw: raw-20261210T133154Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1Z8K
produced_candidate: C-20261210T133154Z-A
created_at: 2026-12-10
---

# B1_IBM: 平台能力角色在 shell 侧的真实生效（根路径修正 + 平台名→git remote 名解析）

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- raw `raw-20261210T133154Z`（GitHub #5343 / Gitee IL1Z8K）描述两个耦合缺陷。
- 上游设计来源：`docs/B1-docs/raw-20261207T072749Z/`（candidate C-20261207T072749Z-A「平台能力角色 primary/intake/ci」）与 `docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/`。角色模型在 Python 侧已落地（`sync/platform_roles.py`），但 shell 侧 `runtime/platform-roles.sh` 是后续补的桥接层（tasks.md A8/A9b），当时只有源码级静态守卫（AT-012/AT-013），**运行时从未真正跑通**。
- 代码交叉：`platform-roles.sh:13`（根路径）、`:25-56`（primary/ci/code_remotes）、`sync/platform-adapter.py:268-284`（`remote_name()` 平台名→git remote 名映射，权威参考）。

### 外部锚点（引用原文，至少两类）

1. `platform-adapter.py:274-277`：
   ```python
   if self.name in remote.lower() or self.name in url.lower():
       return remote
   ```
   即「平台名匹配 remote 名或 remote URL」是既有的平台名→git remote 名解析真源。
2. `pr-merge-guarded:507-513` 与 `wt-close:1748-1752`：消费者把 helper 返回值直接当 **git remote 名** 用（`git push "$remote" develop` / `git rev-parse "$_primary_remote/develop"`）。
3. `bin/toml2env --file .freely/config.toml` 明确输出 `FREELY_PRIMARY_PLATFORM="gitee"`，而 `platform-roles.sh` 因根路径错误读到空。

### 判定（五选一）

**新问题（fix，独立于 20261207T072749Z 的 Python 侧角色模型）**：20261207 那轮把 shell 桥接写成"源码级守卫通过"就收尾，未验证运行时；本轮是它的运行时兑现 + 两个具体缺陷修复。不复用旧 candidate，本轮独立开 C-20261210T133154Z-A。

### 与既有断言的冲突

- AT-012（`test-platform-capability-roles.py`）只断言"helper 定义了函数 / pr-merge 引用了 helper"，**从不真正 source 并调用**，因此根路径 off-by-one 与"平台名当 remote 名"两类运行时缺陷都能骗过它。本轮必须新增 **真 source + 真调用** 的端到端断言，否则同类缺陷仍会漏。
- `wt-close:1776` 注释「With capability roles configured, intake platforms ... must never receive code」已表明意图，但 `freely_platform_primary` 返回平台名而非 remote 名时该意图落不了地。

### 影响面

- `runtime/platform-roles.sh`（根路径 + 三个 helper 的解析逻辑）。
- 消费者 `worktree/pr-merge-guarded`（507/621/633）与 `worktree/wt-close`（1748/1776）：不改它们，而是让 helper 返回真实 git remote 名，令其现有 `git push/rev-parse` 语义成立。
- 测试：`docs/system/workspace/scripts/tests/test-platform-capability-roles.py`（新增 at-014 / at-015）。

## 0.1 全局适配反思（四问）

1. **这是真问题还是局部症状？** 真问题。根路径错误让整个 shell 角色层静默返回空（等于静默退回 legacy 全 remote），而"平台名当 remote 名"在真实多 remote 仓库必然 push 失败。
2. **修在源头还是修在消费者？** 修在源头 `platform-roles.sh`：让 helper 输出"真实 git remote 名"，消费者零改动即可正确；避免在 4 个消费者各写一遍平台名→remote 名映射（重复真源）。
3. **会不会破坏 legacy？** 不会。未配置 `FREELY_PRIMARY_PLATFORM` 时 `freely_platform_primary` 仍返回空，`freely_platform_code_remotes` 仍枚举全部非 `all` remote，`freely_platform_ci` 仍返回空——逐字节保持今日行为。
4. **跨平台约束？** 保持纯 bash + `git`，无 GNU-only 语法；使用 `BASH_SOURCE` 相对定位，符合 `docs/CROSS_PLATFORM_CONTRACT.md`。

## Input

raw issue `raw-20261210T133154Z`：配置 `PRIMARY_PLATFORM=gitee` / `INTAKE_PLATFORMS=github` 后 shell 角色判定失效，且 code remote 用平台名裸 push。

## Problem

1. **根路径 off-by-one**：`platform-roles.sh:13` 从 `docs/system/workspace/scripts/runtime/` 上溯 4 级只到 `<project>/docs`，`$root/bin/toml2env` 不存在，`eval` 得空，三个 helper 全部返回空。
2. **平台名 ≠ git remote 名**：即使根路径修好，`freely_platform_code_remotes` 会把配置里的平台名（如 `gitee`）原样输出，而本仓 git remote 只有 `origin`（gitee URL）与 `github`，`git push gitee` 必然失败；intake 平台 `github` 若被当 code remote 还会把代码推到入口仓。

## Brainstorm

### Option A: 只修根路径（最小改动）
只把 `../../../..` 改成 `../../../../..`。能修好缺陷 1，但缺陷 2 仍在：helper 返回平台名，消费者 `git push gitee` 失败。**不充分，否决。**

### Option B: 修根路径 + 在 helper 内解析平台名→真实 git remote 名（采纳）
1. 修正根路径为 5 级 `../../../../..`。
2. 在 `platform-roles.sh` 内新增 `_freely_platform_resolve_remote <project> <platform>`，镜像 `platform-adapter.py:remote_name()`：遍历 `git remote`，若 `platform` 出现在 remote 名或 `git remote get-url` 的 URL 中（均小写化）则命中；无命中时若恰有一个非 `all` remote 则回退它，否则返回空。
3. `freely_platform_primary` / `freely_platform_ci` 在**配置了平台名**时返回解析后的**真实 git remote 名**；`freely_platform_code_remotes` 在角色模式下输出解析后的 primary remote（intake 永不进入）。
4. 保留 legacy：未配置 primary 时行为不变。
消费者（pr-merge-guarded / wt-close）保持零改动。

### Option C: 改所有消费者，让其各自把平台名映射为 remote 名
在 pr-merge-guarded / wt-close 各自加映射。功能可行，但把同一映射逻辑复制 4 份，违反单一真源，且未来新增消费者仍会踩坑。**否决。**

## Decision: Option B

- 修根路径 5 级。
- `platform-roles.sh` 内集中做平台名→真实 git remote 名解析，消费者零改动。
- intake 平台永不作 code remote；legacy 语义保持不变。

### 相对原提案作废的部分
- 不新增统一 remote 命名（`origin` 已是 gitee）。

### 保留的部分
- 角色配置真源仍在 `.freely/config.toml`；`platform-adapter.py` 的匹配算法是唯一参考实现，shell 侧对齐之。

## Candidate

- 产出 `C-20261210T133154Z-A`（见 `candidates.md`）。
- milestone `M-20261210T133154Z-A`。
- 下一跳：B2 物化 `I-20261210T133154Z-A`：根路径修正 + 平台名→git remote 名解析（primary/ci/code_remotes）+ intake 排除 + legacy 回归；RED→dev→GREEN。
