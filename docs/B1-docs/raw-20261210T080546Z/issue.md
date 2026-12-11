---
schema_version: '1'
local_id: raw-20261210T080546Z
kind: raw
phase_state: dropped
absorbed_into: ''
platform_ids:
  github:
    issue_id: '5256'
    url: https://github.com/chatterzhao/freely/issues/5256
    synced_at: ''
  gitee:
    issue_id: IL1W6C
    url: https://gitee.com/zhaoquan/freely/issues/IL1W6C
    synced_at: ''
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:05:46Z'
updated_at: '2026-12-11T16:23:18Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-12-11T14:25:00Z'
closeout_note: 'dropped: 研究结论已完整落 brainstorms.md；目录/根路径决策 owner 为 raw-20261210T102417Z
  (GH #5292, OPEN, 无 I-* owner)。本 raw 明确不实现，诉求已被覆盖者承接，无平行 I-* owner。证据见 brainstorms.md
  §0 与双平台 comment。'
severity: P1
---

# docs: 研究 Freely 源码位于 docs/system/workspace 的成因与迁出可行性（含用户项目路径兼容）

## 起因

dogfood 中发现 `wt-adopt-pr` 的路径 bug（另见 raw-20261210T080526Z），顺着"Freely 源码为什么在 `docs/system/workspace/`、打包后是否还在 docs、能否/应否移出"做了一轮设计链路研究。本 issue 只登记研究结论与待 B1 评审的决策，**不实现**。

## 已核实的现状

1. **源码在 docs 内是刻意设计，不是历史垃圾**。
   - `docs/pre-brainstorms/20260306-0248--issue-brainstorm-routing-guard/brainstorms.md:86-100` 原文："路径归属总原则：`docs/system/workspace/` 是 Freely 对外暴露工作能力的统一入口；agents/skills/scripts/hooks 都应在 system/workspace 下有清晰归属或映射；`bin/`、`.githooks/` 等运行时位置不应作为主定义源，而应视为安装或投影后的落点"。
   - commit `a79782bdf`（refactor: move runtime sources into workspace scripts）把 369 行的 `bin/freely` 拆成薄投影，真源移到 `docs/system/workspace/scripts/runtime/freely`。
   - `AGENTS.md` §仓库分层明确把 `docs/system/` 列为"Freely 能力目录"，把 `docs/B1-docs`、`docs/B2-docs` 列为"指导开发 Freely 的过程文档"。

2. **打包后源码仍在 docs 内**（实测 `/root/.freely/versions/latest/`）：顶层只有 `bin/ contracts/ docs/ templates/`；`docs/system/workspace/scripts/runtime/freely` 存在；`bin/freely` 仍按 `$ROOT_DIR/docs/system/workspace/scripts/runtime/utf8-env.sh` 解析。也就是说"打包后就不在 docs 内"的假设**不成立**，源码树与安装树同构。

3. **迁移规模（粗略统计）**：引用 `docs/system/workspace/scripts` 的文件约 833 个，skills 约 92、hooks 约 39、agents 约 23；`projection.lock` 有 82 条投影（bin 72 / hooks 8 / agents 2），每条 source 都是 docs 路径；`docs/system/workspace/package-allowlist.txt` 也按 docs 路径列举。用户项目的 `.githooks/*` 包装层回退路径是 `$FREELY_HOME/docs/system/workspace/hooks/<name>.sh`（见 `.githooks/pre-commit`），也在契约里。

4. **现有路径脆弱性已产生真实 bug**：`wt-adopt-pr` 用脚本相对层级推根，少退一级；同目录其他脚本用 git 推根，风格不统一（详见 raw-20261210T080526Z）。

## 判断

- 原始设计**在当时是合理的**：它解决了"能力真源与安装落点分裂"的问题，且投影门禁保证 bin/.githooks 不漂移。不能因为有 bug 就判原始设计错误。
- 但如今成本已经显性化：近千个文件硬编码同一路径前缀，路径约定靠人肉维护；相对层级推算反复出错；`docs/` 同时承载治理文档与可执行源码，认知负担高。
- 结论：**值得作为一次正式 B1 重构评审**，而不是立刻物理搬迁。需先确定"移动是否净收益为正"，再谈怎么移。

## 若决定移动，候选目录结构与配套改动（供 B1 评审，不预设结论）

1. 结构草案：新建顶层 `freely/`（或 `runtime/`）承载 `agents/ skills/ scripts/ hooks/ tools/`，`docs/` 只保留治理与说明文档。注意 `src/` 已被 Probe/Tauri 前端占用（`docs/PROJECT_INTENT.md:223` 明确 src/src-tauri 不是核心运行时），不宜复用 `src/` 造成二次混淆。
2. 全量引用面：`projection.lock` 的 source/target、`package-allowlist.txt`、`.githooks/*` 包装层、`bin/*` 薄投影、skills/agents 内部相对引用、测试里的 `Path(__file__).parents[N]`、docs 内所有指向能力的链接，都需要同步；`freely check-bin-projection` / `package-runtime-file-parity` 等门禁要一起调整。
3. 兼容策略（必须二选一并写进决策）：(a) 保留 `docs/system/workspace/**` 作为 thin re-export 兼容层，让旧版本 FREELY_HOME 与用户项目 hook 回退路径继续可用；(b) 版本化硬切换 + 迁移脚本，明确最低兼容版本。不能只改源码目录而不管已安装的旧版本。
4. 用户项目视角（关键约束）：`freely` 是给用户开发应用用的，用户项目里的路径必须区分 **Freely 安装根（SELF_ROOT/FREELY_HOME）** 与 **目标项目根（cwd git root）**。无论源码放 docs 内还是外，这条边界都必须成立；移动目录本身不能成为修复 `wt-adopt-pr` 类 bug 的借口，根语义要先在真源里理清（raw-20261210T080526Z）。
5. RED/GREEN 建议：baseline 用一个"新目录布局 + 用户项目场景"的契约测试确认 RED；GREEN 需同时满足投影门禁、打包 parity、用户项目 hook 回退、旧版本兼容四项。

## 边界

本 issue 只做研究与决策记录；任何物理移动都需独立 B1→B2→dev→test→guarded PR 流程，并保留 above 兼容策略的评审结论。

## 关联（复盘补充）

本 issue 研究的「Freely 源码位于 `docs/system/workspace`」与根路径表述是同一问题的两面。全局统一方案见 `raw-20261210T102417Z`（GitHub #5292）：收敛为 `freely_root` / `dev_project_root`，并要求自举时语义仍然正确。

与本 issue 直接相关的已核实事实：

- `$SELF_ROOT/docs/system/workspace` 与 `$project/docs/system/workspace` 的分裂**仍未解决**，比例从 `raw-20261103T132614Z/issue.md:49` 记录的 75:14 扩大到 **91:16**。
- `freely:372` / `:403` 用 `"${project}/docs/system/workspace/scripts/runtime/agent_working.py"` 解析 freely **自己的** runtime Python；`runtime/watchdog_sse.py:14` 用 `PROJECT_ROOT` 环境变量把 `docs/system/workspace/scripts/runtime` 插入 `sys.path`。自举下恰好正确，非自举下依赖目标项目已被 sync 过。
- `docs/system/workspace/scripts/runtime/network-proxy-resolver.sh:19` 与 `platform-roles.sh:13` 按 BASH_SOURCE 上溯 **4** 层（落到 `<repo>/docs`），而 `freely:32` 上溯 **5** 层 —— 见 `raw-20261210T102458Z`。

因此「源码放在 `docs/system/workspace` 是否合理」与「根路径如何命名/解析」必须一起决策：只改其一会立刻在另一处产生新的歧义。

> **Freely 治理**：这是 raw issue `raw-20261210T080546Z`。实现前请用 `wt-create --raw-key 20261210T080546Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
