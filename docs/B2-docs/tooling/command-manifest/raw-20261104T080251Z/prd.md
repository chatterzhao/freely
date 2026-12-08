# PRD: 命令 manifest
## Goal
每个 bin 入口有机器可读副作用契约，高危命令可审计。
## 实现方案
contracts/commands/*.yaml + command_manifest.py + freely commands --json/--coverage；覆盖与审计覆盖分离。
## Dev-Loop Handoff
RED→实现→GREEN→PR。
