# PRD: GitHub REST 读回退
## Goal
无 gh 但有 token 时 GitHub 读路径仍可用，避免双平台流程阻塞。
## 实现方案
GitHubHandler 新增 _rest_read / _gh_available；search_raw_issue 与 search_issues 在无 gh 时走 REST；读失败返回 None（unknown）。
## Dev-Loop Handoff
RED→实现→GREEN→PR。
