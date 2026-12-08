---
schema_version: '1'
local_id: raw-20261205T071215Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261205T071215Z-A
platform_ids:
  gitee:
    issue_id: IL0MPD
    url: https://gitee.com/zhaoquan/freely/issues/IL0MPD
    synced_at: ''
  github:
    issue_id: '4840'
    url: https://github.com/chatterzhao/freely/issues/4840
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-05T07:12:15Z'
updated_at: '2026-12-08T11:08:32Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-05T00:00:00+00:00'
closeout_note: ''
severity: P2
---

# feat: ACP 工具配置改 git-untracked acp-tool-config.toml + custom 合并

workflow_kind: feature

## feat: ACP 工具配置改 git-untracked acp-tool-config.toml + custom 合并

| Field | Value |
|-------|-------|
| local_id | `raw-20261205T071215Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `none` |
| created | 2026-12-05T07:12:15Z |
| updated | 2026-12-05T07:12:15Z |

---

> **Freely 治理**：这是 raw issue `raw-20261205T071215Z`。实现前请用 `wt-create --raw-key 20261205T071215Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 背景 / 问题

当前把 ACP 工具的注册/配置（如 `[hwcloud]`）直接写进**系统 git 跟踪**的 `docs/system/workspace/tools/tool-registry.toml`，再由 `tool-registry-query.py` 合并 `~/.freely/tool-registry.toml`（home-global 用户覆盖）。这套做法有四个硬伤：

1. **违反 develop 纪律**：develop 上不允许直接改/提交（develop 对接 ACP、注册 ACP，是受保护主管位）；往 tracked 的 `tool-registry.toml` 里塞 ACP 配置，就是在 develop 改 tracked 文件。
2. **用户无法自助加自定义 ACP**：想接一个新的 ACP（如本机 DevStation 的 `hwcloud serve --acp` :8787），必须改 tracked 文件或等 freely 发版。
3. **版本升级无法安全合并**：新版本 example 新增支持的 ACP 配置时，用户本地已有的自定义配置不能被覆盖，但目前没有安全追加/合并机制。
4. **校验器≠运行时**：`~/.freely/tool-registry.toml` 用户覆盖是 home-global，且 `harness-status`/`doctor`/`harness-select` 只读系统 registry、不合并用户覆盖 → 运行时能用但校验报 unknown。

## 期望（设计）

把 ACP 工具配置从 tracked 的 `tool-registry.toml` 拆出来，改成**项目本地、git 不跟踪**的分层配置 + 自动组装：

- `acp-tool-config.toml.example`（**tracked**，系统支持的 ACP 工具配置，随 freely 版本走；把当前支持的 [claude]/[codex]/[opencode]/[hwcloud] 等写进 example）。
- `acp-tool-config.toml`（**git-untracked**，`freely init` 时自动从 example 生成；作为"系统内部生效配置"，可被 init / 升级命令安全重建或同步）。
- `custom-acp-tool-config.toml`（**git-untracked**，用户自定义；**永不被升级覆盖**）。
- 运行时把 `acp-tool-config.toml`（系统）+ `custom-acp-tool-config.toml`（用户）**组装**成一份 effective config（用户项覆盖/追加系统项）；`harness-status`/`doctor` 等校验器也读这份组装结果（消除"校验器≠运行时"）。
- `freely init` 行为：`acp-tool-config.toml` 不存在 → 从 example 生成；已存在 → 保留不动；`custom-acp-tool-config.toml` 不动。

## 版本升级合并（关键痛点）

新版本 example 新增了支持的 ACP 配置、而用户本地 `acp-tool-config.toml` 可能已有自己改动时，需要一条命令（如 `freely acp-config sync` / `acp-tool-config merge`）：

- **按某个 ACP 工具（如 `hwcloud`）把 example 里的新增/默认配置追加**到 effective 配置；
- **不覆盖用户已有自定义项**（用户改过的保留，只有新增项才追加）；
- 更干净的方案：`acp-tool-config.toml` 完全机器管理（升级时安全重建），用户的个性化全部放 `custom-acp-tool-config.toml`（不受升级影响），effective = 两者组装。

## 好处 / 代价

- 好处：用户可**自助配置自定义 ACP，不必等 freely 发版**；develop 保持干净（不碰 tracked 文件）；版本升级可安全同步新支持项、不丢用户配置。
- 代价 / 难点：需新增"组装 + 同步"逻辑，并让**校验器与运行时读同一份 effective config**；要定义清楚 example / acp-tool-config / custom 三层的优先级与合并语义。

## 现状参考

- 系统文件 `docs/system/workspace/tools/tool-registry.toml`（tracked，含 `[claude]/[codex]/[opencode]` 等）。
- `docs/system/workspace/scripts/runtime/tool-registry-query.py`：读系统 registry，并合并 `~/.freely/tool-registry.toml`（home-global、shallow per-tool）。
- 校验器（harness-status/doctor/harness-select）只读系统 registry，不合并用户覆盖。

## 验收

- `freely init` 生成 git-untracked 的 `acp-tool-config.toml`（从 example），不污染 git。
- 用户在 `custom-acp-tool-config.toml` 加自定义 ACP，运行时 + harness-status 都认（组装生效），无需改 tracked 文件。
- 升级到新版本（example 新增 ACP 配置）后，一条 sync 命令能把新支持项并入、不覆盖用户 custom。
- develop 的 tracked 文件零改动（`tool-registry.toml` 不再被塞 ACP 配置）。

## 备注

- 触发场景：把 `hwcloud serve --acp`（DevStation :8787）接成 freely agent 时，发现往 tracked tool-registry.toml 加配置违反"develop 不改"纪律，且用户无法自助配置。
- 代码里那个文件是 `tool-registry.toml`（registry），解析器是 `tool-registry-query.py`。
