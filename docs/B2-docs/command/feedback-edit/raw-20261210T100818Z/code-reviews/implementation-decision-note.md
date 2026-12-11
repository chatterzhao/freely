---
issue_id: I-20261210T100818Z-A
issue_path: docs/B2-docs/command/feedback-edit/raw-20261210T100818Z/issues/I-20261210T100818Z-A.md
phase_state: in_dev
---

- issue_id: I-20261210T100818Z-A

## Implementation Decision Note

- decision: 用 `_tmp_issue` 标志区分 discovery stub 与真实本地 issue.md；stub 不写回并输出 platform-only 提示，成功/失败路径均 `rm`；真实路径行为不变。
- why_this: 三个缺陷共用同一根因——stub 被当成真实文档处理。一处标志即可同时闭合谎报与泄漏，并保持 AT-001 已确认的设计非目标。
- alternatives_considered: 删除 discovery（违背设计）；只改文案（不修泄漏）。均否决。
- boundary_non_goals: 不改 discovery 设计；不改 platform-adapter / comment 语义；不抬高 check-runtime-size 预算（本修复净减 2 行）。
- residual_risk: 静态提取 edit 分支依赖固定注释锚点；锚点若被重命名需同步测试提取逻辑。

---

## 自评审发现的新问题（dogfood 证据）

在 dogfood 自举中按 `freely --help` 操作 raw issue，发现顶层 help 为 `raw-issue-pull` 声明了不存在的 `--project` 参数（子命令 help 与实现均无此参数）。已评审确认与本次修复无直接关联，通过 `freely feedback` 单独登记为 raw-20261210T112350Z（github #5303 / gitee IL1YIE），不在本 issue scope 内修复。
