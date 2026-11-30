---
candidate_id: C-20261130T100418Z-A
status: promoted
source_raw: raw-20261130T100418Z
created_at: '2026-11-30'
milestone: M-20261130T100418Z-A
---

## C-20261130T100418Z-A: 升级所有 example 模板使其与运行时真源同步进化

- candidate_format_version: v2
- title: Upgrade all example templates to runtime truth with parity guard
- status: promoted
- design_verdict: 实现偏差——运行时真源已进化（schema 58 键、CLI 拒绝 `--repo`、slot alias 带绑定），作为新用户入口的 example 未同步
- anchor_refs:
  - `contracts/config/schema.yaml:3`「single source of truth for .freely/config.toml」
  - `docs/system/workspace/scripts/quality/config_schema.py:4`「Single source of truth for config structure」
  - `docs/system/workspace/scripts/runtime/freely:25160-25161`「--repo is no longer needed: repo is auto-detected from git remotes」
  - `docs/system/workspace/scripts/runtime/ai-cli:1445-1454` 生成带槽位绑定的 alias
  - `docs/system/workspace/scripts/tests/test-guidance-text-single-source.py`「this AT pins the invariant across ALL live code and user-facing docs」
  - `docs/system/workspace/scripts/runtime/freely_config.py:2`「TOML-only, no config.env」
- decision_reason: 6 个 example 落后 + 1 个边界项（`.env.example`）= 7 个待处理文件，共享同一根因（无 parity 防线），一次性升级并用机器可验证测试钉住「example ↔ 真源」一致性；不拆 issue、不引入自动生成、不改运行时行为。
- next_action: 进入 B2 物化 I-20261130T100418Z-A → RED 跑 parity 测试全红 → dev-loop 升级 7 文件 → GREEN → guarded PR。
- revisit_trigger: parity 测试出现无法用模板修正覆盖的真源变更（例如运行时新增无法用 TOML 表达的 schema）。
- acceptance_criteria:
  - AT1：`config.toml.example` 键集合 == `contracts/config/schema.yaml` 全部键（含 `skip_ibm_gate.allowed_paths`），diff 为空；新增 parity 测试。
  - AT2：所有 example/模板文本中 `freely feedback --repo` / `--skill` / 幽灵 skill 名出现次数为 0。
  - AT3：`AGENTS.md.example` 覆盖运行时 `AGENTS.md` 全部 H2 章节标题，且含关键内容锚点（命令速查表 `freely pr-create-guarded`、仓库分层「指导开发 Freely 的目录」、会话启动检查「核心.hooksPath」、IBM Framework 路由），避免只补空标题即可通过。
  - AT4：`ai-auth` 示例字段结构与 ai-cli 生成逻辑一致：claude/opencode settings.json schema、codex config.toml 键、zshrc alias 带槽位绑定。
  - AT5：全新临时目录 `freely init` → 复制 example → 填占位符（**不读真实凭据**）→ 机器可判据：`python3 docs/system/workspace/scripts/quality/config_schema.py --project <tmp>` 返回 0（rc 0 = conform / rc 1 = findings / rc 2 = unusable）。**禁止用 `freely doctor` 退出码充当配置通过证据**——`runtime/freely:24775-24778` 明示 doctor 对 config 错误是 diagnostic-only、fail-open。
  - AT6：新增 parity 自动检查并接线到测试入口，防止再次漂移。
  - 不写入真实 API key / 真实 slot 名 / 绝对路径（保持占位符）。
  - 不改变运行时 consumer 行为。
- promotion_gate:
  - B1 §0 完成关键词广搜、三类分层、矛盾清单与「继续」二元决策。
  - 判定为「实现偏差」，与既有 guidance 单一真源断言的冲突已说明。
  - Q4 门禁失配已识别：补 parity 判据模型，不绕过、不放宽既有门禁。
  - 独立 acceptance review verdict=pass（须有实质评审内容，禁止预填空白 pass）。
  - AT5 判据使用 config_schema.py rc 0，不使用 doctor 退出码。
- open_questions: []
- acceptance_reviews:
  - reviewer: independent-general-purpose-agent
    mode: subagent
    round: 1
    summary: FAIL——预填的空白 verdict=pass 是虚假门槛信号；AT5 用 freely doctor 退出码作配置验收，而 runtime/freely:24775-24778 明示 doctor 对 config 错误 diagnostic-only/fail-open，会在最关键的键错误上假绿。
    verdict: fail
    required_fixes:
      - 清空 acceptance_reviews 预填 pass，promotion_gate 不再引用它
      - AT5 改为直接断言 config_schema.py --project <tmp> rc 0，并禁用 doctor 退出码
      - 修正 config_schema.py 锚点行号 :6 → :4
      - 统一文件数口径为 6 落后 + 1 边界 = 7 文件
      - AT3 补内容锚点，避免只补空 H2 标题
  - reviewer: independent-general-purpose-agent
    mode: subagent
    round: 2
    summary: PASS——逐条核实 Round 1 五项 required_fixes 全部闭环；config_schema.py:4 引文逐字命中；runtime/freely doctor 段与 config_schema.py rc 0/1/2 语义与 AT5 新判据一致；AGENTS H2 与内容锚点在运行时实存；C→I→M 绑定三处一致；未读真实凭据。
    verdict: pass
- promoted_issue_id: I-20261130T100418Z-A
- promoted_issue_path: docs/B2-docs/command-wrapper/guidance-text-single-source/raw-20261130T100418Z/issues/I-20261130T100418Z-A.md
- milestone: M-20261130T100418Z-A
- session_refs: []
