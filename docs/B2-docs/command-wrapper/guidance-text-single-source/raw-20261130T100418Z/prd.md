# PRD: example 模板与运行时真源 parity

## Goal

新用户/新设备仅靠复制 `*.example` + 填占位符，即可快速准确搭建 Freely 环境；example 与运行时真源同步进化，不再漂移。

## 实现方案

1. 6 个 example 升级到运行时真源：`config.toml.example` 补齐 6 键；`AGENTS.md.example` 对齐章节与命令；ai-auth 三份槽位配置按 ai-cli 生成结构重写；`zshrc-aliases.example` 加槽位绑定。
2. `.env.example` 改为指向 `config.toml.example` 的说明（机制已废弃）。
3. 新增 `test-example-runtime-parity.py` 六个检查（config keys / guidance / agents / ai-auth / e2e-config / wired），接线 `bin/test-all` CORE + ci。

## Dev-Loop Handoff

- RED：用 develop 基线 example 跑新测试，6 项全红。
- dev：只改 example 与测试接线，不改运行时 consumer，不读真实凭据。
- GREEN：test-pre-merge 工位跑 parity 全绿 + `bin/test-all --ci`。
- 注意 AT5 用 `config_schema.py` rc 0，不用 doctor 退出码（diagnostic-only fail-open）。
