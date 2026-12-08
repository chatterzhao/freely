---
b1_id: B1-20261208T163522Z
phase_state: completed
source_raw: raw-20261208T163522Z
produced_candidate: C-20261208T163522Z-A
created_at: 2026-12-08
---
# B1_IBM: 多平台凭据自动探测
## 0. 设计意图审计
- 关键词族：platform_credentials / freely auth / credentials.env / FREELY_REPO_PLATFORMS。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL05A4 ：无统一授权抽象与 `freely auth`。
- 外部锚点：issue 原文「自动判断哪种凭据可用」；github_credential.py 已有候选探测但仅限 GitHub。
- 判定：实现未完成。
## Decision: 新增分平台凭据发现 + freely auth 状态命令；配置模板说明平台范围与性能影响。
## Candidate
- candidate_id: C-20261208T163522Z-A
- status: promoted
- milestone: M-20261208T163522Z-A
