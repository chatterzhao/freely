---
schema_version: '1'
local_id: raw-20261209T065642Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T065642Z-A
platform_ids:
  github:
    issue_id: '5184'
    url: https://github.com/chatterzhao/freely/issues/5184
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-09T06:56:43Z'
updated_at: '2026-12-09T12:04:09Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: open
promoted_children:
  - I-20261209T065642Z-A
source_candidate: ''
completed_at: '2026-12-09T12:10:00Z'
closeout_note: ''
severity: P2
---

# fix: init 按 origin 推导 primary/intake 并修正平台配置文档与生成方式

<!-- workflow_kind: fix -->

## 背景（已核实现状）
平台配置起始正确性问题，三处疏漏。基于 `.git/config` 由用户自己判断（网络好的 remote），代码应据此推导角色。

## 疏漏 1：init 不把 origin 的平台设为 primary
- `runtime/lib/common.sh:43 detect_repo_platforms()` 硬编码顺序：先 github(line 50) 再 gitee(line 51)，只填 `FREELY_REPO_PLATFORMS`。
- `platform_roles.py:47-89 resolve_roles()`：`FREELY_PRIMARY_PLATFORM` 必须显式配置才启用角色模式；`FREELY_INTAKE_PLATFORMS` 留空时自动推导=配置集合减 primary；CI 必须显式配。
- 结果：init 后角色模式默认关闭（所有平台都权威），用户配的网络好的 `origin` 没有成为 primary。
- 期望：从 `.git/config` 读 `origin` remote 的平台 → 写入 `FREELY_PRIMARY_PLATFORM`；其余已配置平台 → 写入 `FREELY_INTAKE_PLATFORMS`；CI 保持显式配置。修改 `detect_repo_platforms()` 或 init 流程。

## 疏漏 2：config.toml.example 平台章节注释不达标（.freely/config.toml.example:217-241）
- 未说清 `FREELY_REPO_PLATFORMS`（不分主次）与 `FREELY_PRIMARY_PLATFORM`/`INTAKE`/`CI`（主次分开）的关系：**配了后者则前者失效/仅作集合**？如何配置才生效？
- 后者多个字段（PRIMARY/INTAKE/CI/CI_REQUIRED）各自职能、何时配置、留空默认值、示例，均未注释清楚。
- 期望：补齐对比表 + 生效规则 + 每个字段的"何时配置/留空后果/示例"。

## 疏漏 3：init 不复制 config.toml.example，导致注释全丢、维护双份
- `runtime/freely_config.py:160 cmd_init_toml()` 用 `dict_to_toml(data)` 从传入 KEY=VALUE 生成 config，**不复制 example**。
- `config.toml.example` 头部声称"首次 init 从 example 复制"，与实际不符。
- 真实 config 只剩裸 key=value，359 行注释（含平台章节）全部丢失；example 与生成逻辑两份维护，易不一致。
- 期望：init 改为**复制 config.toml.example 再按需填值**，或对 example 作为唯一事实源做明确约定（并修正头部注释），消除双份维护。

## 边界
- 不改 `resolve_roles()` 的角色语义（primary/intake/ci 的定义保持）。
- 不强制开启角色模式：若用户显式配置了 primary/intake，init 不覆盖。
- 不删除 `FREELY_REPO_PLATFORMS`（兼容旧配置）；仅在有 primary 时明确其"集合"定位。
- 平台清单仍仅 gitee/github（gitcode 暂不支持）。

## 验收
- GREEN：新项目 init 后，origin 对应平台写入 PRIMARY，其余写入 INTAKE，CI 留空。
- GREEN：config.toml.example 平台章节含对比表 + 各字段说明。
- GREEN：init 生成的 config 保留 example 注释（或明确文档约定单一事实源）。
- 回归：显式配置优先，不被 init 覆盖；旧配置兼容。

> **Freely 治理**：这是 raw issue `raw-20261209T065642Z`。实现前请用 `wt-create --raw-key 20261209T065642Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
