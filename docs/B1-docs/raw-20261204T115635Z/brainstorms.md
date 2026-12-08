---
b1_id: B1-20261204T115635Z
phase_state: completed
source_raw: raw-20261204T115635Z
produced_candidate: C-20261204T115635Z-A
created_at: 2026-12-04
---
# B1_IBM: deploy-skills MSYS 路径与 xargs 失败
## 0. 设计意图审计
关键词：deploy-skills / MSYS / cygpath / argv / xargs / frontmatter / 退出码。
分层：scripts/skills/deploy-skills:137 name trim 用 xargs；:140 python3 -c 拼接 MSYS 路径；:2>/dev/null 吞错；末尾无失败汇总退出。
矛盾：AGENTS.md 要求改 skill 后 deploy-skills，但 Windows 上永远 failed=33 且看似成功。
锚点：raw issue 修复方案 1-4 + 补充证据（MSYS 大环境 xargs）。
判定：实现不完整 + 误导性诊断。
## 0.1 四问
Q1 工具链健壮性；Q2 与 projection 机制共享（bin/deploy-skills 是副本）；Q3 与 raw-20261205T094556Z（find -exec + 同族）一致；Q4 不放宽测试断言。
## Decision: argv 传路径 + bash 展开 trim + 不吞错 + 失败累计非零退出。
## Candidate
- candidate_id: C-20261204T115635Z-A
- status: promoted
- milestone: M-20261204T115635Z-A
