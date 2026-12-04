---
schema_version: '1'
local_id: raw-20261204T105048Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261204T105048Z-A
platform_ids:
  github:
    issue_id: '4830'
    url: https://github.com/chatterzhao/freely/issues/4830
    synced_at: ''
  gitee:
    issue_id: IL0GG5
    url: https://gitee.com/zhaoquan/freely/issues/IL0GG5
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/issues/I-20261204T105048Z-A.md
last_synced_comment_at:
  github: '2026-12-04T12:19:18Z'
  gitee: '2026-12-04T12:19:18Z'
hash: ''
created_at: '2026-12-04T10:50:49Z'
updated_at: '2026-12-04T12:19:32Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261204T105048Z-A
- I-20261204T105048Z-B
- I-20261204T105048Z-C
source_candidate: ''
completed_at: '2026-12-04T12:19:13Z'
closeout_note: ''
severity: P1
---

# fix: Freely 自举收口一致性 — linked 元数据脚手架、superseded 收口与残留工位清理

workflow_kind: fix



## fix: Freely 自举收口一致性 — linked 元数据脚手架、superseded 收口与残留工位清理



| Field | Value |

|-------|-------|

| local_id | `raw-20261204T105048Z` |

| kind | `raw` |

| phase_state | `absorbed` |

| canonical | `docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/issues/I-20261204T105048Z-A.md` |

| created | 2026-12-04T10:50:49Z |

| updated | 2026-12-04T12:19:32Z |



---



> **Freely 治理**：这是 raw issue `raw-20261204T105048Z`。实现前请用 `wt-create --raw-key 20261204T105048Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。



## 背景



本次自举审计发现三处相互独立、但都属于「Freely 自身收口/元数据一致性」的缺口。它们不是同一条实现 bug，需分别验收，可在同一里程碑下物化为多个 I-*。



## 问题 1：`freely meta` 无法生成 linked I-*，且 linked 阶段白名单与 merge gate 不一致



证据：



- `docs/system/workspace/scripts/lifecycle/meta_scaffold.py:282` 的 scaffold choices 只有 `raw|idn|review|pretests`，没有 `linked`；B2 物化 I-* 仍靠手写。

- 同文件 `:44` 的 `LEGAL_PHASE["linked"] = {"completed", "done_b2_ibm", "proposed"}`，而 `scripts/quality/governance-merge-gate` 允许 linked 的合法阶段为 `{"in_b2_ibm", "done_b2_ibm", "in_dev", "blocked_dev", "in_verification", "completed"}`。`freely meta check --path` 会对 gate 认可的合法阶段误报。

- `skills/freely-doc-B2_IBM-execution/SKILL.md` 约 153–174 行的 YAML 示例缺少 `schema_version: '1'`，约 452–470 行仍推荐 bullet 格式；而 merge gate 要求被触碰的 linked 文档使用 YAML frontmatter 且带 `schema_version`。同一条 skill 内自相矛盾，是手写漂移的直接来源。

- 复现：`bash bin/freely meta check --path docs/B2-docs/a2a/handoff/raw-20260615T001626Z/issues/I-20260615T001626Z-A.md` 报 `illegal phase_state='dropped' for kind=linked (allowed ['completed','done_b2_ibm','proposed'])`；该 dropped linked 文档属于历史异常，但白名单缺口是真实的。



期望：



- `freely meta scaffold linked --issue I-<key>-A --title ... --milestone ... --raw-key ...` 生成带 `schema_version: '1'`、`kind: linked`、合法 `phase_state`、`promoted_from`、`source_candidate`、`milestone`、`verification_artifact_dir`、`pre_tests_path` 的 YAML 骨架。

- `LEGAL_PHASE["linked"]` 与 `governance-merge-gate` 的合法集合由同一真源导出，或至少加一致性测试防再次漂移。

- B2 skill 只保留 YAML + `schema_version` 一种格式，并明确「I-* 元数据用 `freely meta scaffold linked` 生成，AI 只填实质内容」。

- `freely meta check --path` 对合法 linked 阶段不再误报；对历史 dropped linked 文档保持默认全仓扫描跳过，不做批量改写。



## 问题 2：promote 后被取代的 raw 没有受支持的收口路径，被误记为 absorbed/completed



证据：



- `docs/B1-docs/raw-20261201T093053Z/issue.md`：`phase_state: absorbed`，`absorbed_into: I-20261201T093053Z-A`，`completed_at` 有值，`promoted_children` 含该 I-*。

- 对应 PR review（`docs/B2-docs/platform/adapter-rest-fallback/raw-20261201T093053Z/code-reviews/pr-review-raw-20261201T093053Z.md`）明确写「纯治理文档 PR，用于按 superseded 情形收口 093053Z」「旧 REST fallback 实现已被更强的 130058Z 凭据发现能力取代」，且没有实现代码合入。

- 但 `tasks.md` T1–T7 全未勾选，`I-20261201T093053Z-A` 却是 `phase_state: completed`，`docs/milestones.md` 的 `M-20261201T093053Z-A` 还把它列入 `completed_issues`，形成「没有落地的完成」。

- `scripts/lifecycle/raw_metadata_contract.py` 的 `transition("dropped")` 只允许从 `proposed` 迁移；一旦 promote 成 absorbed，就没有受支持的「被取代」终态。`scripts/lifecycle/dropped_lane.py` 的 docs-only dropped 语义也只覆盖 promote 前。



期望：



- 提供受支持的 post-promotion supersede 收口：raw 可进入明确的 superseded/dropped 终态，必须带 `completed_at` + `closeout_note`（写明取代者：issue/candidate/实现路径与原文），且不再声称 `absorbed_into` 为已交付实现。

- 对已 promote 但实现被取代的 I-*，能表达「closed as superseded」而不是 `completed`；milestone 的 `completed_issues` 不得再把未交付的 I-* 当完成项。

- 增加 gate 校验：`dropped/superseded` 的 raw 不得保留「已完成的 I-* + completed_issues」矛盾组合；如果保留历史 I-* 目录，必须显式标注 superseded 及取代者。

- 修正 `raw-20261201T093053Z` 的元数据与 milestone 语义，但不删除历史 review 证据、不改写无关历史文档。
  - **范围切分**：该实物修正受 GATE 1b「一个工位一个 issue」限制，无法与本 raw 的实现路径同分支交付；本 raw 交付能力层（契约 + 门禁 + 测试），实物修正由 `raw-20261204T120324Z`（#4833 / IL0GU4）承接。



## 问题 3：失败/中断留下的未注册工位目录无法被 wt-close 发现和清理



证据：



- 现存 `D:\code\my-freely\freely-worktrees\fix-raw-20261130T073134Z-windows-git-bash-bootstrap` 只有 `.freely/config.toml` + `.githooks/**`，无 `.git`；`git worktree list` 不包含它；raw `20261130T073134Z` 早已 completed 并合并（merge commit `e666f7207`），属清理残留。

- 该目录 `config.toml` 的 `PROJECT_ROOT` 指向自身，`FREELY_HOME=/d/code/my-freely/freely`，是 `sync-tooling` 生成物，说明目录在工位注册/分支被删除后仍被写入。

- `bash bin/wt-close --raw-key 20261130T073134Z --force --reason ... --skip-platform --dry-run` 直接报 `no fix/feature branch found`，因为清理逻辑以分支为入口；没有分支的残留目录不可达。

- 同类风险：本次 `wt-create --reopen` 因平台 issue CLOSED 失败，虽然该次失败路径自行删除了目录，但说明「worktree 已建立、后续步骤失败」时必须保证目录/分支/注册三者原子清理。



期望：



- 提供可审计的残留工位清理入口（例如 `freely wt-close --raw-key <key> --prune-orphan-dir` 或 `freely wt-prune --raw-key <key>`）：仅当目录匹配 `<project>-worktrees/*raw-<key>*`、不是已注册 worktree、无 `.git`、且内容仅为 tooling 生成物（或经 `--dry-run` 明确列出）时才删除。

- 默认行为先报告后删除；绝不删除已注册、dirty、含未跟踪业务文件或非本 key 的目录。

- 覆盖 `wt-create` 失败路径的回归测试：worktree add 成功但后续 pull/sync 失败时，目录、临时分支、worktree 注册必须全部回滚。

- 清理现存 `fix-raw-20261130T073134Z-windows-git-bash-bootstrap`，并在 raw/issue 留痕说明其属于已完成 raw 的 tooling 残留，不是未完成工作。



## 非目标



- 不批量重写约 1700 份历史 B1/B2 文档，不为历史 legacy 格式补 `schema_version`。

- 不删除或改写与上述三个问题无关的历史 review、milestone 记录。

- 不改变 fix/feature 的正常主流程与现有门禁强度。



## 验收



1. `freely meta scaffold linked` 可生成通过 `governance-merge-gate` 的 I-* 骨架；`meta check` 与 gate 的 linked 阶段集合一致，并有回归测试。

2. B2 skill 只描述一种 linked 元数据格式（YAML + `schema_version: '1'`），并以 `freely meta scaffold linked` 为唯一生成入口。

3. superseded 收口能力可用：`absorbed → dropped` 受支持、`LINKED_PHASES` 含 `dropped`、gate 识别 `dropped_issues` 并对 dropped linked 要求 `closeout_note`；`raw-20261201T093053Z` 实物标注 superseded 由 `raw-20261204T120324Z`（#4833 / IL0GU4）交付。

4. 残留工位清理有 dry-run 证据、能清理 `fix-raw-20261130T073134Z-windows-git-bash-bootstrap`，且回归测试覆盖误删保护。

5. 相关测试全绿，PR 经 `pr-create-guarded` / `pr-review-guarded` / `pr-merge-guarded` 合并，`wt-close` 收口。

### comment-20261204T121916Z
- source: system
- event: promote_finalized
- children: ["I-20261204T105048Z-A", "I-20261204T105048Z-B", "I-20261204T105048Z-C"]

拆解为以下任务:
1. [I-20261204T105048Z-A](will-be-updated)
2. [I-20261204T105048Z-B](will-be-updated)
3. [I-20261204T105048Z-C](will-be-updated)
