---
b1_id: B1-20261208T162331Z
phase_state: completed
source_raw: raw-20261208T162331Z
produced_candidate: C-20261208T162331Z-A
created_at: 2026-12-08
---
# B1_IBM: 平台凭据就绪校验与 auth 引导

## 0. 设计意图审计
关键词：`credentials_doctor` 已存在（raw-20261208T111125Z）；`freely auth` 缺失；IL05A4 多平台授权自动化。
锚点：Gitee IL05A4 原文「无 freely auth 命令，新增/修改平台后想 OAuth 授权无法做到」；既有 credentials_doctor / CREDENTIAL_GUIDE。
判定：实现缺失（无聚合就绪校验、无 auth 引导入口）。
- 二元决策：继续（新增 credential_readiness() 聚合 + freely auth <平台> 只读引导；OAuth 浏览器授权留后续）。证据：平台原文与既有 credentials_doctor 实现。无其它 issue 覆盖该最小切片。
## 0.1 四问
Q1 与既有凭据真源一致；Q2 不放宽门禁；Q3 无降级；Q4 无第二真源（复用 credentials_doctor）。
## Decision: 最小切片：聚合就绪 + auth 引导
## Candidate
- candidate_id: C-20261208T162331Z-A
- status: promoted
- milestone: M-20261208T162331Z-A
