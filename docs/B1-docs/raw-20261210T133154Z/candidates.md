---
candidate_id: C-20261210T133154Z-A
status: promoted
source_raw: raw-20261210T133154Z
created_at: 2026-12-10
milestone: M-20261210T133154Z-A
---

## C-20261210T133154Z-A: 平台能力角色在 shell 侧真实生效（根路径修正 + 平台名→git remote 名解析）

- candidate_format_version: v2
- milestone: M-20261210T133154Z-A
- promoted_issue_id: I-20261210T133154Z-A
- promoted_issue_path: docs/B2-docs/platform/platform-roles-remote-resolution/raw-20261210T133154Z/issues/I-20261210T133154Z-A.md
- title: 修正 platform-roles.sh 根路径，并把 shell 角色 helper 的平台名解析为真实 git remote 名（primary/ci/code_remotes），intake 永不作为 code remote，legacy 语义不变
- status: promoted
- design_verdict: 设计完整（可验证切片，端到端可测）
- anchor_refs: `platform-roles.sh:13`（根路径 off-by-one）；`platform-roles.sh:44-56`（code_remotes 原样输出平台名）；`platform-adapter.py:268-284`（`remote_name()` 平台名→git remote 名权威映射）；`pr-merge-guarded:507-513`、`wt-close:1748-1752`（消费者把返回值当 git remote 名）；`bin/toml2env`（配置真源可读）；`test-platform-capability-roles.py:at012/at013`（只做静态守卫，掩盖运行时空值）；`docs/CROSS_PLATFORM_CONTRACT.md`（纯 bash + git）
- decision_reason: 20261207 轮把 shell 桥接写成"源码级守卫通过"就收尾，未运行时兑现：根路径少一级导致整个 shell 角色层静默返回空（等价退回 legacy 全 remote），且 code remote 用平台名裸 push 在真实多 remote 仓必然失败。修在单一真源 `platform-roles.sh`（集中解析），消费者零改动，比为每个消费者复制映射更干净；intake 永不作 code remote 防止把代码推到入口仓。
- next_action: 进入 B2 物化 I-20261210T133154Z-A：根路径 5 级修正 + `_freely_platform_resolve_remote` 解析 + 三 helper 接线 + intake 排除 + legacy 回归；RED→dev→GREEN。
- revisit_trigger: 若未来统一 remote 命名（如新增名为 `gitee` 的 remote）或新增平台，则回到本 candidate 边界复用解析函数，而非重定义。
- acceptance_criteria:
  - **根路径正确**：`platform-roles.sh` 能在任意 worktree 下定位到 `<project>/bin/toml2env`，`source` 后 `freely_platform_primary <project>` 读到 `.freely/config.toml` 的 `FREELY_PRIMARY_PLATFORM`。
  - **primary 解析为真实 git remote 名**：配置 `PRIMARY_PLATFORM=gitee` 且仓内存在 gitee URL 的 remote（`origin`）时，`freely_platform_primary` 输出 `origin`（而非 `gitee`）。
  - **ci 解析为真实 git remote 名**：配置 `FREELY_CI_PLATFORM` 时 `freely_platform_ci` 输出对应真实 remote 名；未配置时输出空。
  - **code remotes 只含 primary 的真实 remote**：角色模式下 `freely_platform_code_remotes` 输出解析后的 primary remote；**intake 平台（github）永不出现**。
  - **legacy 不变**：未配置 `FREELY_PRIMARY_PLATFORM` 时 `freely_platform_primary` 空、`freely_platform_code_remotes` 枚举全部非 `all` remote、`freely_platform_ci` 空。
  - **消费者零改动即正确**：pr-merge-guarded / wt-close 用 helper 返回值 `git push`/`git rev-parse` 不报「unknown remote」。
  - **跨平台**：纯 bash + `git`，无 GNU-only；`freely check-cross-platform` 通过。
- promotion_gate: 上述 acceptance_criteria 全部可对象化验证；legacy 回归不变；与 `docs/CROSS_PLATFORM_CONTRACT.md` 不冲突；改动面收敛在 `platform-roles.sh` + 测试。
- open_questions:
  - 若某平台在仓内既无同名 remote 也无 URL 含该平台的 remote（纯配置错误），helper 返回空后消费者回退 `origin`/`github` 是否足够安全——本轮按 `remote_name()` 语义返回空，交由消费者既有回退。
- acceptance_reviews:
  - reviewer: independent-acceptance-reviewer
    mode: fresh-process-subagent
    summary: 设计边界清晰；确认两处 anchor 均真实存在；确认消费者把 helper 返回值当 git remote 名的假设成立；建议补 at-015 legacy 回归断言，确保未配置 primary 时逐字节不变。
    verdict: pass

### 复审记录（2026-12-10）
- 采纳 reviewer 建议：pre-tests 增加 AT-015（legacy 回归：未配置 primary 时 primary 空、code_remotes = 全部非 all remote、ci 空）。
- 明确 intake 永不进入 code remotes：角色模式 code_remotes 仅输出解析后的 primary remote。
- 明确消费者零改动：只在 platform-roles.sh 内解析，不在 pr-merge-guarded / wt-close 复制映射。
