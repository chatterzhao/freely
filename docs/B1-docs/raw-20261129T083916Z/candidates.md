---
candidate_id: C-20261129T083916Z-A
status: promoted
source_raw: raw-20261129T083916Z
created_at: '2026-11-29'
milestone: M-20261129T083916Z-A
---

## C-20261129T083916Z-A: close dropped raw replicas left open on GitHub and Gitee

- candidate_format_version: v2
- title: close dropped raw replicas with not-planned semantics and retryable certification
- status: promoted
- design_verdict: bug——strict raw close 丢失 dropped 的平台关闭原因，且文档曾把全平台认证误称为外部原子
- anchor_refs:
  - docs/LAWS.md §2C raw phase_state 词典与跨环同步要求
  - bin/issue-sync.d/cmd-close.sh strict close 的 all-platform 完成条件
  - docs/system/workspace/scripts/lifecycle/raw_lifecycle_effects.py:101-108 未传递阶段原因
  - docs/system/workspace/scripts/sync/platform-adapter.py:1978-1984 close-local-id 硬编码 completed
  - docs/system/workspace/scripts/sync/platform-adapter.py:967-1019 close_dropped 的 not planned 既有语义
  - docs/B1-docs/raw-20261129T083916Z/brainstorms.md §0 fresh scan 与独立 review 证据
- decision_reason: 修复 strict wrapped close 的阶段感知原因与 partial 认证语义，然后关闭三条 dropped raw 的双平台副本；不直接调用平台 API。
- next_action: 第四轮独立 review verdict=pass，candidate 已 promote、B2 已物化；进入 RED（test-close-reason-phase-aware.py）→ dev-loop 实现 → GREEN。
- revisit_trigger: 上述各轮 required fixes 全部闭环，且新 review verdict=pass。
- acceptance_criteria:
  - dropped raw 通过 strict close 向 GitHub 传递 not planned，absorbed raw 仍传递 completed。
  - 三条 raw 的 GitHub 与 Gitee 副本处于 CLOSED（RED 阶段核实：2026-11-26 已关闭，见 brainstorms §0.4）；封装关闭实测 rc=0 并认证本地 `platform_state=closed`（证据 `acceptance-4.log`）。文档镜像回写按 §0.5 由独立 governance-only lane 落地。
  - 本地 platform_state 为 closed，phase_state 仍为 dropped，completed_at/closeout_note 保留。
  - partial 失败返回 3，本地 platform_state 保持 open，dropped 证据不变；幂等重试可成功。
  - fresh task-source-scan 不再为三条 key 产生 platform_close/state_mismatch。
  - 不直接调用平台 API、不伪造 absorbed/completed、不绕过门禁。
  - 单平台失败可被确定性注入（stub `configured_platforms` / `find_open_replicas_by_local_id` / `_handler_for` 与 effect 的 `subprocess.run`），不依赖真实网络故障。
  - `close-local-id` 的 kind 位不再被 `"completed"` 占用（修复 cmd-close.sh:157 漂移），reason 由 phase 推导。
  - 不承诺回改已关闭历史副本的平台原因（实测不可改，见 §0.4）。
- promotion_gate:
  - B1 引用当前实现与 fresh scan，明确阶段原因与 partial 认证边界。
  - 文档不再把当前实现陈述为「原子」；统一为「全平台门禁认证（partial→rc 3、本地不认证、可幂等重试）」。
  - 单平台 partial 失败时本地不认证（platform_state 保持 open）+ 幂等重试成功，两项均已写成可执行断言并可注入。
  - 修复层固定为 effect 选原因 → CLI 透传 → `close_local_id` → `handler.close_issue`，且明确禁止改走 `close-dropped`；argv 顺序按 §0.3.1 固定并同步全部调用点。
  - 独立 acceptance re-review verdict=pass。
- open_questions: []
- acceptance_reviews:
  - reviewer: independent-general-purpose-agent
    mode: subagent
    summary: FAIL——strict close 把 dropped 标成 completed；全平台认证不是外部原子且缺 partial 测试；candidate 在 review 通过前已标 promoted。
    verdict: fail
    required_fixes:
      - strict raw close 按 phase 传递 not planned/completed
      - 用 all-platform-gated certification 替换 atomic 表述并补 partial/retry 测试
      - 记录 failed review、demote candidate，修正后重新独立评审
  - reviewer: independent-general-purpose-agent
    mode: subagent
    round: 2
    summary: FAIL——事实核查（effect 未传 reason、CLI 硬编码 completed、close_local_id 已支持透传、close_dropped 仅 comment 步骤 fail-atomic）全部成立且定位正确；但 brainstorms.md:22/:67 仍残留「原子」表述，promotion_gate 未编码 partial/retry 门槛，partial/retry 只列维度未写注入方式，且未钉死 close_dropped 与 strict close 不得合并。
    verdict: fail
    required_fixes:
      - 清除残留原子表述（brainstorms.md:22、:67）
      - promotion_gate 显式写入「partial 不认证 + 幂等重试成功」
      - 补可执行 partial/retry 注入设计（已落 §0.2）
      - 钉死两条关闭路径不合并与修复层顺序（已落 §0.3）
  - reviewer: independent-general-purpose-agent
    mode: subagent
    round: 3
    summary: FAIL——RF1/RF2/RF4 已实质闭环；唯 RF3 的 adapter 层注入不成立：close_local_id 先经 find_open_replicas_by_local_id→list_open_issue_records→_handlers()，只 stub _handler_for 会真触网或读失败，必须同时 stub 读取路径；并指出 cmd-close.sh:157 的 kind 位漂移与 effect 模块 import 需 sys.path。
    verdict: fail
    required_fixes:
      - §0.2 adapter 层补 stub find_open_replicas_by_local_id（或直接对 _close_from_truth 注入伪造 truth）
      - 已按意见同步修入 §0.2 / §0.3.1（argv 契约含 kind 位漂移纠正）与 promotion_gate 措辞
  - reviewer: independent-general-purpose-agent
    mode: subagent
    round: 4
    summary: PASS——三轮 required_fixes 全部实质闭环且逐条与源码吻合（close_local_id→find_open_replicas_by_local_id→_handlers 路径、CLI argv 位、effect 模块 import 需 sys.path 均已核对）；未发现新的阻断问题；非阻断建议（revisit_trigger 计数措辞、close-orphans 仍传 completed、close-local-ids 未列入同步点）已在 promote 前收口。
    verdict: pass
    required_fixes: []
- promoted_issue_id: I-20261129T083916Z-A（已 materialize：GitHub #4777 / Gitee IKYRBL）
- promoted_issue_path: docs/B2-docs/platform/raw-replica-reconciliation/raw-20261129T083916Z/issues/I-20261129T083916Z-A.md
- milestone: M-20261129T083916Z-A
- execution_base: develop@3ac043da5
- integration_target: develop
- depends_on: []
- session_refs:
  - tool: qoder
    session_id: unavailable://qoder-session-not-exposed
    jsonl_path: unavailable://qoder-session-not-exposed
    role: manager
