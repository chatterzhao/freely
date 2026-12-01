---
candidate_id: C-20261201T042749Z-A
status: promoted
source_raw: raw-20261201T042749Z
created_at: 2026-12-01
milestone: M-20261201T042749Z-A
---

## C-20261201T042749Z-A: wt-close / freely-package 的 Windows 原生路径契约

- candidate_format_version: v2
- title: Git Bash MSYS 路径（/d/...、/c/...）不得直接交给原生 python3 open()，也不得与原生盘符路径做字符串比较
- milestone: M-20261201T042749Z-A
- status: promoted
- design_verdict: bug
- anchor_refs:
  - https://www.msys2.org/docs/filesystem-paths/ — MSYS 路径与 Windows 原生路径的差异
  - https://cygwin.com/cygwin-ug-net/using.html — cygpath 管理路径转换
  - docs/system/workspace/scripts/worktree/wt-close — `_fm_get` 读取 frontmatter
  - bin/freely-package — `refuse_dangerous_output` containment 比较
  - docs/system/workspace/scripts/runtime/freely — `abs_path_or_fail` 已接受盘符绝对路径（同族契约）
  - docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-1.log
  - docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/verification/test-evidence/acceptance-2.log
- decision_reason: 同一族缺陷（MSYS 路径泄漏进原生工具边界）已在 UTF-8 收尾与 install-state 刷新两处真实阻断狗粮流程；不修则 Windows 下 wt-close 与合并收尾永远假失败，且用户只能靠改路径表示绕过。
- next_action: 已 promoted 为 I-20261201T042749Z-A，进入 B2 物化与 guarded PR。
- revisit_trigger: 其他入口（issue-sync、raw-issue-pull、hooks）再次出现 MSYS 路径进入原生 python3 或路径字符串比较时重审。
- acceptance_criteria:
  - `wt-close` 读取 worktree issue.md frontmatter 时，MSYS 路径（/d/...）与原生盘符路径输入都能得到同一 phase_state，显式 UTF-8 解码，不依赖宿主代码页。
  - `bin/freely-package` 的 containment 判定在 /c/... 与 C:/... 两种表示下结果一致；合法的 `~/.freely/versions/<name>` 输出被接受并规范化为原生路径。
  - 真实现场：default env 下 `freely-package` 不再报 output outside（真实打包推进到既有 allowlist 缺陷为止）；`wt-close` 读取修复在 default env 以真实脚本函数证明，post-merge 收尾复跑同一命令（AT-003 证据）。
  - POSIX（macOS/Linux）行为不变：路径本就是 POSIX 形式，转换函数透传。
  - 不引入第二条路径策略：统一用 `cygpath -m` 规范化后比较，缺失 cygpath 时透传原值。
- promotion_gate: 独立 acceptance review 通过，且两处修复以修复前/后对照证据证明 RED→GREEN。
- open_questions: []
- acceptance_reviews:
  - reviewer: general-purpose subagent
    mode: subagent
    summary: 首轮 fail：AT-003 GREEN 使用 PROJECT_WORKTREES_ROOT 覆盖却宣称"不设置覆盖"，与自身 target_environment/PRD 矛盾；AT-001 RED 仅一行摘要。要求补 default env GREEN + install-state 刷新证据或降级。
    verdict: fail
  - reviewer: general-purpose subagent
    mode: subagent
    summary: 复核 pass：acceptance-3 重写为纯 default env（真实 package containment 通过、parity OK、剩余 abort 归因既有 allowlist 缺陷；wt-close 前置门禁顺序显式说明）；AT-001/002 增加可复跑抽取命令，与实际 diff 一致；containment 未削弱。nit（AT-003 expected_output 措辞）已修正。
    verdict: pass
- promoted_issue_id: I-20261201T042749Z-A
- promoted_issue_path: docs/B2-docs/platform/wt-close-msys-path/raw-20261201T042749Z/issues/I-20261201T042749Z-A.md
- session_refs:
  - tool: qoder
  - session_id: unavailable://qoder-session-not-exposed
  - jsonl_path: unavailable://qoder-session-not-exposed
  - role: worker
