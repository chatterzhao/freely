---
candidate_format_version: v2
source_raw: raw-20261204T105048Z
created_at: 2026-12-04
milestone: M-20261204T105048Z-A
---

# Candidates — raw-20261204T105048Z

## C-20261204T105048Z-A: linked 元数据脚手架与合法阶段单一真源

- candidate_format_version: v2
- title: linked 元数据脚手架与合法阶段单一真源
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: `governance-merge-gate` §linked strict frontmatter；`meta_scaffold.py:44`；`freely-doc-B2_IBM-execution/SKILL.md` §I-* 模板
- decision_reason: `freely meta scaffold` 已能生成 raw/IDN/review/pretests，却漏掉 linked，导致 I-* 仍手写；白名单和 B2 skill 又各说一套，必须收敛到 gate 真源。
- next_action: 实现 `scaffold_linked`，共享 `LINKED_PHASES`，更新 B2 skill 与 `test-meta-scaffold.py`
- revisit_trigger: gate 新增 linked 阶段或 B2 目录规范变更
- acceptance_criteria:
  - `freely meta scaffold linked --issue I-x-A --title ... --milestone M-x-A --raw-key x --source-candidate ... --pre-tests-path ... --verification-dir ...` 输出通过 gate 的 YAML 骨架
  - `meta_scaffold.LEGAL_PHASE["linked"]` 与 `governance-merge-gate.LEGAL_LINKED_PHASE` 来自同一常量
  - B2 skill 只保留 YAML + `schema_version: '1'` 一种 I-* 格式，并指向 scaffold 命令
  - `test-meta-scaffold.py` 覆盖 linked 骨架字段与阶段一致性
- promotion_gate: 上述测试 GREEN，且 `meta check` 不再对合法 linked 阶段误报
- open_questions: []
- acceptance_reviews:
  - reviewer: self-audit
  - mode: plan-subagent
  - summary: 对照 gate 980/2084 行与 meta_scaffold 44/282 行，确认缺口真实且边界可在单文件内收敛
  - verdict: pass
- promoted_issue_id: I-20261204T105048Z-A
- promoted_issue_path: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/issues/I-20261204T105048Z-A.md
- milestone: M-20261204T105048Z-A
- session_refs: []

## C-20261204T105048Z-B: post-promotion superseded 收口与 093053Z 语义修复

- candidate_format_version: v2
- title: post-promotion superseded 收口与 093053Z 语义修复
- status: promoted
- design_verdict: 设计不完整 + bug
- anchor_refs: `raw_metadata_contract.transition("dropped")`；`docs/B1-docs/raw-20261201T093053Z/issue.md`；`pr-review-raw-20261201T093053Z.md`；`docs/milestones.md` M-20261201T093053Z-A
- decision_reason: PR review 明确写 superseded/no code，但 raw/I-*/milestone 仍记录 completed；当前状态机没有 post-promotion supersede 路径，必须补上受支持迁移并修正实物。
- next_action: 扩展 dropped transition（absorbed→dropped，清空吸收指针），允许 linked dropped 并要求 closeout_note，补 gate 回归测试；093053Z 实物修正移交 raw-20261204T120324Z
- revisit_trigger: 出现第二种「被取代」语义（如被外部标准取代）需要独立状态时
- acceptance_criteria:
  - absorbed raw 可在提供 reason 时转 dropped，`absorbed_into`/`canonical_issue_path` 清空，`promoted_children` 保留
  - linked 合法阶段包含 dropped，被触碰的 dropped linked 必须有 `closeout_note`
  - superseded 收口能力可用（`absorbed → dropped`、`LINKED_PHASES` 含 `dropped`、gate 识别 `dropped_issues`）；
    093053Z raw / I-* / milestone 的实物标注由 `raw-20261204T120324Z`（#4833 / IL0GU4）交付（GATE 1b 限制）
  - gate 的 dropped-code 检查只作用于本分支 raw key，历史治理修复不误报
  - 回归测试覆盖 transition、gate 合法阶段与 093053Z 文档检查
- promotion_gate: 上述测试 GREEN，`governance-merge-gate --range develop..HEAD` 通过
- open_questions: []
- acceptance_reviews:
  - reviewer: self-audit
  - mode: plan-subagent
  - summary: 对照 raw 契约 258–266 行、dropped 校验 192–196 行与 093053Z 实物，确认「无受支持迁移」是根因而非文档笔误
  - verdict: pass
- promoted_issue_id: I-20261204T105048Z-B
- promoted_issue_path: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/issues/I-20261204T105048Z-B.md
- milestone: M-20261204T105048Z-A
- session_refs: []

## C-20261204T105048Z-C: 残留工位目录的可审计清理

- candidate_format_version: v2
- title: 残留工位目录的可审计清理
- status: promoted
- design_verdict: 实现未完成
- anchor_refs: `worktree-common.sh` 工位根约定；`wt-close` 440–510 行分支解析；残留目录 `config.toml`
- decision_reason: `wt-close` 只按分支发现工位；一旦分支和注册消失，仅剩 tooling 生成物目录，现有命令永久不可达，必须增加受控 prune 入口。
- next_action: 为 `wt-close` 增加 `--prune-orphan-dir`，默认 dry-run，要求 `--force --reason`，拒绝已注册/含 `.git`/含业务文件的目标；补测试并清理现存残留
- revisit_trigger: 出现非 `fix-raw-<key>-*`/`feature-raw-<key>-*` 命名的工位残留
- acceptance_criteria:
  - 无分支但有匹配残留目录时，dry-run 列出目录、文件清单和拒绝原因
  - `--force --reason` 只删除通过校验的残留目录；已注册 worktree、含 `.git`、含业务文件或非本 key 的目录必须拒绝
  - 测试覆盖 dry-run、成功删除、四类拒绝
  - 现存 `fix-raw-20261130T073134Z-windows-git-bash-bootstrap` 被清理并留痕
- promotion_gate: 上述测试 GREEN，实际残留目录清理完成且不影响其他 worktree
- open_questions: []
- acceptance_reviews:
  - reviewer: self-audit
  - mode: plan-subagent
  - summary: 检查 wt-close 解析顺序与工位根约定，确认在分支缺失分支内加入 prune 不会影响正常收口
  - verdict: pass
- promoted_issue_id: I-20261204T105048Z-C
- promoted_issue_path: docs/B2-docs/gate/selfhost-closeout/raw-20261204T105048Z/issues/I-20261204T105048Z-C.md
- milestone: M-20261204T105048Z-A
- session_refs: []
