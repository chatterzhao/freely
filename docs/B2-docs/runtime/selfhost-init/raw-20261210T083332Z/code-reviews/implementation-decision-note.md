---
issue_id: I-20261210T083332Z-A
issue_path: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/issues/I-20261210T083332Z-A.md
phase_state: done_b2_ibm
---

- issue_id: I-20261210T083332Z-A
- issue_path: docs/B2-docs/runtime/selfhost-init/raw-20261210T083332Z/issues/I-20261210T083332Z-A.md

## Implementation Decision Note

- decision: 按资产类型对 init 的四处写入做最小侵入的保留式修改，不抽象通用框架。
- why_this: 与 raw-20261208T155032Z 确立的「init 不破坏宿主现状」设计同源；四类资产边界清晰，可用契约测试 + dogfood 实跑逐条验收。
- alternatives_considered: 全局禁止写已有文件（会让新项目缺必需配置）；统一备份回滚框架（超出 P2 scope）。
- boundary_non_goals: 不改 hook 门禁语义；不处理 config.toml 全量重写（raw-20261210T082916Z）与 ai-auth 模板内容错误（raw-20261210T083019Z）；不重复实现已修复的 .gitignore 无 --force 追加。
- residual_risk: 保留宿主自定义 hooksPath 意味着该 hook 配置可能不经过 Freely 门禁，需要告警而非静默接管；此风险由 log_warn 显式暴露。
