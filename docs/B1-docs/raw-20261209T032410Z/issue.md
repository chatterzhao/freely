---
schema_version: '1'
local_id: raw-20261209T032410Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261209T032410Z-A
platform_ids:
  github:
    issue_id: '5176'
    url: https://github.com/chatterzhao/freely/issues/5176
    synced_at: ''
  gitee:
    issue_id: IL1J1S
    url: https://gitee.com/zhaoquan/freely/issues/IL1J1S
    synced_at: '2026-12-09T09:51:10Z'
primary_platform: github
canonical_issue_path: docs/B2-docs/docs/entry-doc/raw-20261209T032410Z/issues/I-20261209T032410Z-A.md
last_synced_comment_at:
  github: '2026-12-09T09:51:10Z'
  gitee: '2026-12-09T09:51:10Z'
hash: ''
created_at: '2026-12-09T03:24:10Z'
updated_at: '2026-12-09T10:24:17Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
promoted_children:
- I-20261209T032410Z-A
source_candidate: docs/B1-docs/raw-20261209T032410Z/candidates.md#C-20261209T032410Z-A
completed_at: '2026-12-09T09:40:00Z'
closeout_note: ''
severity: P2
---

# docs: AGENTS.example 与能力真源漂移、project-docs 未注册

## 背景
本地 develop 已与 origin/develop、github/develop 对齐（0 ahead / 0 behind），工作树 clean。对 docs 层做能力对齐审计后，发现以下治理文档与能力真源存在漂移或内部矛盾，均属纯文档修复（docs-only）。

## 发现
1. 根 `AGENTS.md` 与 `docs/system/workspace/AGENTS.md.example` 漂移 4 处：
   - 根多了 `freely check-cross-platform` 命令速查行
   - 根多了权威来源第 5 条 `docs/CROSS_PLATFORM_CONTRACT.md`
   - example 仍是 `wt-close <branch>`，根已是 `wt-close --raw-key <key>`
   - example 仍写 `bin/freely-package`，根已是 `freely-package`
   该 example 是 `freely init`/新项目 cp 的模板真源（projection_verify.py、ensure_project_agents_md、test-example-runtime-parity.py、test-agents-md-merge-chain.py 等多处消费），漂移会被单源/parity 测试持续放大。
2. 根 `AGENTS.md`「指导开发 Freely 的目录」清单里 `docs/B2-docs/` 重复列了两次。
3. `docs/system/workspace/ibm-framework.md` 第 149 行把 I-* 写成「由 B2 skill 物化到 `docs/B1-docs/`」，与 `docs/LAWS.md` §2C（物化到 `docs/B2-docs/{epic}/{story}/raw-{raw key}/issues/`）及同文件 243/272/291 行矛盾；应为 `docs/B2-docs/`。
4. `docs/project-docs/` 能力索引（raw-20261208T152050Z / IL02KN）未注册进 AGENTS.md 仓库分层、README 仓库结构、CONSTITUTION §5 基线结构；且其 README 内 `bin/issue-sync`、`docs/system/.../platform-adapter.py` 等路径缺 `../` 前缀，从 docs/project-docs/ 解析会断链。

## 期望
- 将 `AGENTS.md.example` 与根 `AGENTS.md` 重新对齐（以根为较新真相）或显式明确模板生成链，消除漂移。
- 删除重复目录行；修正 ibm-framework 物化目录；修正 project-docs 相对链接并把其登记进目录分层。

## 验收
- `diff docs/system/workspace/AGENTS.md.example AGENTS.md` 无实质漂移（仅保留有意差异并写明原因）。
- `AGENTS.md` 仓库分层清单无重复目录行。
- `ibm-framework.md` 内 I-* 物化目录唯一指向 `docs/B2-docs/`。
- `docs/project-docs/README.md` 内链接可解析，且「能力索引」在 AGENTS/README/CONSTITUTION 三处目录分层中可检索到。

## 处理路径
纯文档修复，符合 docs-only 门禁；由 Freely 自身按规范流程处理（不涉及 freely 逻辑变更）。

> **Freely 治理**：这是 raw issue `raw-20261209T032410Z`。实现前请用 `wt-create --raw-key 20261209T032410Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

### comment-20261209T095107Z
- source: system
- event: promote_finalized
- children: ["I-20261209T032410Z-A"]

拆解为以下任务:
1. [I-20261209T032410Z-A](will-be-updated)
