---
candidate_id: C-20261130T095609Z-A
status: promoted
source_raw: raw-20261130T095609Z
created_at: 2026-11-30
milestone: M-20261130T095609Z-A
---

## C-20261130T095609Z-A: 统一 UTF-8 文本 I/O 契约

- candidate_format_version: v2
- title: 跨平台 UTF-8 文件、子进程、stdio 与日志契约
- milestone: M-20261130T095609Z-A
- status: promoted
- design_verdict: bug
- anchor_refs:
  - https://docs.python.org/3/library/subprocess.html — text/encoding 语义
  - https://peps.python.org/pep-0686/ — UTF-8 mode 在 3.15 成为默认
  - https://git-scm.com/docs/git-commit-tree/2.25.1 — 提交信息建议 UTF-8
  - docs/system/workspace/scripts/runtime/gitee-issue.py:402-407
  - docs/system/workspace/scripts/sync/platform-adapter.py:665,679-681
  - docs/B1-docs/raw-20261130T095609Z/evidence/windows-gbk-repro.log
- decision_reason: 当前非 ASCII 失败来自 locale 依赖散落在文件、子进程和 stdout；统一 helper 与显式边界可彻底消除平台差异。
- next_action: 已 promoted 为 I-20261130T095609Z-A，进入 B2 物化。
- revisit_trigger: review 完成，或三平台 hostile-locale 测试发现新边界。
- acceptance_criteria:
  - 提供统一 UTF-8 helper，覆盖文件读写、JSON dump、subprocess 和 stdio。
  - bin/freely、bin/freely-package 在 Windows 默认环境下无需手工设置变量即可工作。
  - platform-adapter、gitee-issue、issue_create_contract、pr_body、raw/comment/scan 与 issue-sync P0 边界不再依赖 locale。
  - 中文、emoji、组合字符在三平台 round-trip 无乱码；Windows PYTHONUTF8=0 与 POSIX LC_ALL=C 测试通过。
  - 机器数据坏字节严格失败；仅终端展示层允许 replace。
  - 文件、JSON、日志、raw issue.md 统一 UTF-8 无 BOM；外部 BOM 只在边界处理。
  - package 安装态包含 helper，安装后编码链路与源码一致。
  - 现有 macOS/Linux/Windows 测试不回退，敏感令牌不进入日志。
- promotion_gate: 独立 acceptance review 通过，且 helper 接口、strict/replace 边界、P0/P1 范围与测试矩阵明确。
- open_questions: []
- acceptance_reviews:
  - reviewer: general-purpose subagent
    mode: subagent
    summary: 首轮审查指出外部锚点缺 URL/逐字原文、.freely/ 广搜缺失、P0/P1 边界与入口策略不够精确，block_promotion。
    verdict: fail
  - reviewer: general-purpose subagent
    mode: subagent
    summary: 第二轮审查 block：归因了不存在的 raw-20261130T114703Z，所有权边界不可验证；candidate 预填 promoted 字段且与 needs_research 状态矛盾；issue.md 第 5 条 Git 提交编码未归类。
    verdict: fail
  - reviewer: general-purpose subagent
    mode: subagent
    summary: 第三轮审查 pass：所有权边界（073134Z/本 issue/update-ref 缺陷）明确且可验证；candidate 状态与里程碑一致、无预填 promoted 字段；第 5 条归入 P2 文档-only；引用路径、helper 模块签名与 RED 证据均已落实。非阻断项（Git 锚点措辞、证据版本标注）已按建议校正。
    verdict: pass
- promoted_issue_id: I-20261130T095609Z-A
- promoted_issue_path: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/issues/I-20261130T095609Z-A.md
- session_refs:
  - tool: qoder
  - session_id: unavailable://qoder-session-not-exposed
  - jsonl_path: unavailable://qoder-session-not-exposed
  - role: worker
