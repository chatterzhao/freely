---
candidate_id: C-20261130T073134Z-A
status: promoted
source_raw: raw-20261130T073134Z
created_at: 2026-11-30
milestone: M-20261130T073134Z-A
---

## C-20261130T073134Z-A: Windows Git Bash fresh-clone bootstrap 契约

- candidate_format_version: v2
- title: 统一 Windows/Git Bash 路径与 fresh-clone 初始化契约
- status: promoted
- design_verdict: bug
- anchor_refs:
  - README.md:108-133
  - docs/CONSTITUTION.md:328-354
  - docs/LAWS.md:47-101
  - docs/system/workspace/scripts/runtime/freely:1293-1300
  - docs/system/workspace/worktree-seed.toml:14-19
- decision_reason: 当前阻断来自跨脚本路径/配置物化不一致，不是单点 Windows 特例；统一边界契约可避免复发并保留现有安全门禁。编码由独立 raw-20261130T095609Z 拥有，本 candidate 显式依赖，避免重复修改平台适配器。
- next_action: 进入 freely-doc-B2_IBM-execution，物化 I-20261130T073134Z-A 与 Windows fresh-clone pre-tests。
- revisit_trigger: UTF-8 raw 合并后 restack，或真实 Windows fresh-clone 证据推翻当前边界判断。
- acceptance_criteria:
  - fresh Windows clone 无需手工建目录、改 config 或设置临时环境变量即可完成 init 与 doctor。
  - init 产物 config_schema VALID，`allowed_paths` 保持 list[str]，agent-table 被释放。
  - `PROJECT_ROOT` 同时满足 Bash 与 Python/Windows 路径语义，sync-tooling 不再静默失败。
  - 依赖 raw-20261130T095609Z 的 UTF-8 契约；本 issue 不重复实现编码层，并在其合并后 restack/merge 上游验证。
  - package activate 使用 canonical path 比较，不误判自家输出，install-state-check 可通过。
  - wt-create 在 Developer Mode 开启时完成 dev/test seed；关闭时 fail-fast 并输出 Developer Mode 修复指引，不静默复制 agent-table。
  - package 使用 canonical containment，拒绝 `..`、根目录与 symlink 逃逸；Git Bash 与原生 Windows terminal launcher 均可用。
  - macOS/Linux 现有初始化、配置、worktree、package 测试不回退。
- promotion_gate: 独立 acceptance review 通过，且 B1 已明确路径表示、symlink fail-fast、package containment/launcher 与测试层级。
- open_questions: []
- acceptance_reviews:
  - reviewer: general-purpose subagent
  - mode: subagent
  - summary: 首轮审查发现 symlink 回退、测试层级、package launcher 与 containment 未决，block_promotion。
  - verdict: fail
  - reviewer: general-purpose subagent (re-review)
  - mode: subagent
  - summary: 首轮阻塞已闭环；symlink fail-fast、package containment/launcher 与测试层级明确，编码 ownership 已剥离，可 promoted。
  - verdict: pass
- promoted_issue_id: I-20261130T073134Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/issues/I-20261130T073134Z-A.md
- milestone: M-20261130T073134Z-A
- depends_on: raw-20261130T095609Z
- session_refs:
  - tool: qoder
  - session_id: unavailable://qoder-session-not-exposed
  - jsonl_path: unavailable://qoder-session-not-exposed
  - role: worker
