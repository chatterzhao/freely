---
b1_id: B1-20261210T123321Z
phase_state: completed
source_raw: raw-20261210T123321Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL1YYE
produced_candidate: C-20261210T123321Z-A
created_at: 2026-12-11
---

# B1_IBM: feedback 未按平台能力角色分派

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉

- raw `raw-20261210T123321Z`（GitHub #5332 / Gitee IL1YYE）描述：`freely feedback` 在配置了 primary=gitee / intake=github 时，仍在两个平台创建 issue。
- 上游设计来源：`docs/B1-docs/raw-20261207T072749Z/`（平台能力角色 primary/intake/ci）与 `docs/B2-docs/platform/capability-roles-primary-authority/raw-20261207T072749Z/`。
- 代码交叉：`runtime/freely:cmd_feedback`（约 25267）未在调用 platform-adapter 前 `source_config`；`sync/platform-adapter.py:_issue_write_targets`（:1461）用 `resolve_roles(configured, os.environ)`；`sync/platform_roles.py:resolve_roles`（:47）读 `FREELY_PRIMARY_PLATFORM` / `FREELY_INTAKE_PLATFORMS`。

### 外部锚点（引用原文，至少两类）

1. `platform-adapter.py:1464` 原文：`With capability roles configured, only the primary receives new issues.`
2. `platform_roles.py:69` 原文：`primary = str(env.get("FREELY_PRIMARY_PLATFORM") or "").strip() or None`
3. `runtime/freely:4467` `source_config()` 用 `eval "$("$SELF_ROOT/bin/toml2env" ...)"` 把 config.toml 导出成 shell 环境变量；该函数的调用点（:2405/:3990 等）都在真正调用 adapter 之前。

### 二元决策（五选一）

Decision: **新问题（fix，边界清晰）**：feedback 创建路径是唯一缺少 source_config 的出站写路径，影响新 issue 的 primary 归属，进而破坏 raw replica 对账。

## 1. 问题边界与根因

- 根因：`cmd_feedback` 的 create 分支只从 `freely_config.py print` 读 `FREELY_REPO_PLATFORMS`，没有调用 `source_config`，因此 `FREELY_PRIMARY_PLATFORM` / `FREELY_INTAKE_PLATFORMS` 从未 export 给 platform-adapter 子进程。adapter 的 `resolve_roles()` 读不到 primary → 返回 legacy → `_issue_write_targets()` 返回全部 configured 平台 → 两平台都创建。
- 次生缺陷：`_primary_platform="${_platforms%%,*}"` 取 configured 列表第一个当 primary；当 `FREELY_REPO_PLATFORMS="github,gitee"` 而 `FREELY_PRIMARY_PLATFORM=gitee` 时，本地 raw metadata 的 primary_platform 也会写错。
- 影响面：仅 `cmd_feedback` create 路径；`issue-sync create` 已有 source_config，行为正确。

## 2. 方案评估

- 方案 A（采纳）：在 adapter 调用前 `source_config "$SELF_ROOT"`，并让 primary 优先取 `FREELY_PRIMARY_PLATFORM`。单一真源、最小改动、legacy 不变（未配置 primary 时 env 空，adapter 仍走 legacy）。
- 方案 B（否决）：在 `cmd_feedback` 里手工把 `--primary/--intake` 作为 adapter 新参数传入——引入第二套配置传递通道，与 `issue-sync` 分叉。
- 方案 C（否决）：让 adapter 自行读 config.toml——把 shell 配置职责塞进 Python adapter，破坏现有 env 契约与跨平台边界。

## 3. Decision

采纳方案 A。改动收敛在 `runtime/freely` create 分支的约 6 行；不新增字段、不改 adapter、不改门禁。

## 4. 验收映射

| raw 验收 | pre-tests acceptance |
|---|---|
| feedback 只创建 primary 副本 | AT-001 |
| intake 仅入口读取/尽力写 | AT-002 |
| 本地 raw metadata primary 正确 | AT-003 |
| legacy 语义不变 | AT-004 |
