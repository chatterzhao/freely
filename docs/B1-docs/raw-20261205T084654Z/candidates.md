---
candidate_id: C-20261205T084654Z-A
status: promoted
source_raw: raw-20261205T084654Z
created_at: 2026-12-05
milestone: M-20261205T084654Z-A
---

## C-20261205T084654Z-A: wt-create doing 标签认领（跨设备/跨会话抢先占坑）

- candidate_format_version: v2
- title: wt-create 建工位前用平台 `doing` 标签认领，抢不到就提示换任务
- status: promoted
- design_verdict: 设计不完整（wt-create 缺开工占坑步骤 + platform-adapter 缺对已存在 issue 的加/删标签能力）
- anchor_refs: `platform-adapter.py`（唯一跨平台写入口，`create_issue` 已有 labels 语义）；`wt-create`「不可读平台是债不是事实」（降级不阻塞）；`CONSTITUTION §2`（develop 不可直接改、平台写必须走 wrapper）
- decision_reason: 多设备/多会话并行会同时抢做同一 raw。用平台 `doing` 标签作为跨会话可见的"谁在做"信号，是最小改动、无新真源、跨设备可见的方案。否决设备级 lease/本地 DB 锁（跨设备不可见、需额外基础设施）。
- next_action: B2 物化 I-20261205T084654Z-A + prd/pre-tests/tasks/code-review
- revisit_trigger: N/A（已 promote）
- acceptance_criteria:
  - 无 `doing` 时 `claim-doing` 各平台打标并返回 acquired；`wt-create` 正常建工位
  - 任一平台已有 `doing` 时 `claim-doing` 返回 claimed + holders 且不写；`wt-create` 拒绝、打印 AI 可读提示（任务已被他人认领，去找其他任务，有依赖/紧密关系的任务也别抢）、不建工位
  - 幂等：resume/恢复路径不重复认领；同会话重跑不因自己打的 doing 失败
  - `release-doing` 各平台能摘除；`wt-close` 三处关闭成功点均释放 doing
  - 读失败平台记 degraded、不阻塞建工位（与既有"不可读是债"一致）
  - 基线（develop）红：`claim_doing`/`release_doing` 不存在（AttributeError）
- promotion_gate: 上述 acceptance_criteria 在 pre-tests 全绿
- open_questions:
  - 多平台部分认领成功（一端 acquired、另一端失败）时是否回滚已打的 doing？（本 issue：保留并记 failures，不自动回滚，避免与"多写一次=多一次竞态"冲突）
  - `doing` 标签是否需在 issue 关闭后由平台自动清理？（本 issue：显式 release-doing 释放，不依赖平台自动行为）
- acceptance_reviews:
  - reviewer: manual
  - mode: subagent
  - summary: 评审 raw issue + 真实验证（Gitee IL0NEM / GitHub #4843 两端 acquire → 二次 claimed=holders → release 全清），确认设计正确、无新真源、降级语义与既有哲学一致
  - verdict: pass
- promoted_issue_id: I-20261205T084654Z-A
- promoted_issue_path: docs/B2-docs/git-worktree/wt-create/raw-20261205T084654Z/issues/I-20261205T084654Z-A.md
- milestone: M-20261205T084654Z-A
- session_refs: []
