# PRD: Persist non-pass review verdicts
- issue_id: I-20261211T141535Z-A
## Goal
所有 verdict 留机器可读文档；合并门禁可区分四态；不放宽 pass-only 合并。
## 实现方案
1. pr-review-guarded 新增 _write_nonpass_review_doc(verdict,round,reason) helper：写文档含 verdict/rounds/base_sha/issue_id，git add + commit（不改 phase_state、不 push）。
2. manual_required 与 FAILED 分支在 exit 1 前调用（verdict=manual_required / fail）。
3. 新增 test-review-nonpass-trace.py 静态断言 + 回归。
## Dev-Loop Handoff
- 改动：pr-review-guarded + 新测试
- RED→GREEN：5 ok；manual-review-round-budget 回归过
