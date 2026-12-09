---
b1_id: B1-20261208T153138Z
phase_state: completed
source_raw: raw-20261208T153138Z
produced_candidate: C-20261208T153138Z-A
created_at: 2026-12-08
---
# B1_IBM: doctor 诊断与子命令 --help
## 0. 设计意图审计
- 关键词族：cmd_doctor / cmd_init / unknown arg: --help / agent_working empty。
- 三类分层：当前实现（报错无下一步，--help 报 unknown arg）/ 历史局部（全量 usage dump）/ 权威（子命令专属帮助 + 可执行下一步）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL0380 ：init 后 doctor 报错无指引。
- 外部锚点：issue 原文「没有直白告诉用户下一步该做什么」；源码 log_error 逐字命中。
- 判定：实现未完成（UX）。
## 0.1 四问
Q1 流程能力；Q2 doctor 拥有诊断输出，init 拥有参数说明；Q3 无反设计；Q4 不绕过门禁，仅改善可读性。
## Decision: init/doctor 支持 --help；agent identity 失败给出明确配置步骤。
## Candidate
- candidate_id: C-20261208T153138Z-A
- status: promoted
- milestone: M-20261208T153138Z-A
