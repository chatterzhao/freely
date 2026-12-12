# Implementation Decision Note — I-20261211T141830Z-A
- issue_id: I-20261211T141830Z-A
- issue_path: docs/B2-docs/platform/gitee-pr-close/raw-20261211T141830Z/issues/I-20261211T141830Z-A.md
- verdict: pass
## 决策
补 gitee v5 PR merge/close 能力；close-pr 按 PR 号（经 find-prs-by-raw）而非分支名；失败 fail-closed。
## 理由
GitHub handler 已有 _write REST 模式可复用；实测仓库级 token 有 PR 写权限（404 非 403）；skipped 伪装成功是 bug。
## 边界
不用裸 gh/curl；不改 GitHub handler；不放宽门禁。

<!-- 增量修复：GiteeHandler 无 _write，PR merge/close 必须用 _api；已实测 close-pr 398 返回 200 closed。 -->
