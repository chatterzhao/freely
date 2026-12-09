# Brainstorms — raw-20261209T065642Z

> 结论：**继续**，单一 candidate `C-20261209T065642Z-A`

## 0. 设计意图审计
- 关键词广搜：`detect_repo_platforms` / `FREELY_PRIMARY_PLATFORM` / `cmd_init_toml` / `config.toml.example` 命中 common.sh、freely、freely_config.py、templates。
- 三类分层：权威 = .git/config 的 origin + platform_roles.py 角色语义；缺口 = init 只写 REPO_PLATFORMS，角色模式默认关闭；文档缺口 = example 角色章节未说清生效规则且 init 不复制。
- 矛盾清单：example 头部声称「首次 init 从 example 复制」，实际 cmd_init_toml 只写传入 KEY=VALUE → 359 行注释丢失。
- 二元决策：**继续**。证据：gitee IL1LZ5（https://gitee.com/zhaoquan/freely/issues/IL1LZ5）逐条列出三处疏漏；github 镜像同 claim；「init 已正确配置角色」被**证伪**（代码只写集合）。
- Q1 开发治理/配置修复；Q2 与 platform_roles.py 共享角色语义；Q3 无反设计；Q4 门禁测配置存在性，补单测钉住推导行为。
- 治理动作：继续，按 origin 推导角色、补齐注释、init-toml 以模板为底稿。

## 1. 决策
方案 A（采用）：三处齐修——origin→PRIMARY、其余→INTAKE、example 注释补全、init-toml 模板复制。
方案 B（否决）：只改文档——代码仍不推导。
方案 C（否决）：把角色写死为 github 主仓——违背「按用户 .git/config 判断」原则。
