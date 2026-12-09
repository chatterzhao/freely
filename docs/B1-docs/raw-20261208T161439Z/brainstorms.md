---
b1_id: B1-20261208T161439Z
phase_state: completed
source_raw: raw-20261208T161439Z
produced_candidate: C-20261208T161439Z-A
created_at: 2026-12-08
---
# B1_IBM: doctor 源码模式豁免 install_state
## 0. 设计意图审计
- 关键词族：install_state MISMATCH / dangling latest / git checkout dev 模式。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL03NV ：源码 checkout 天然无打包激活，doctor 误报 out-of-sync。
- 外部锚点：issue 原文「dev 模式豁免 install-state 校验」；源码错误分支逐字命中。
- 判定：实现未完成（UX）。
## Decision: git 源码 checkout 时输出 not_applicable 与指引，安装版仍报 MISMATCH。
## Candidate
- candidate_id: C-20261208T161439Z-A
- status: promoted
- milestone: M-20261208T161439Z-A
