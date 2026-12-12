# PRD: Review fork-exit (abandon closeout)
- issue_id: I-20261211T141643Z-A
## Goal
review 结论分岔为「继续改（pass）」与「放弃（dropped）」；放弃由命令完成，不留悬空 PR、不丢未合并提交。
## 实现方案
1. review_verdict.py: VALID += dropped；新增 is_passing/is_abandoned（仅 pass 授权合并）。
2. 新增 scripts/worktree/pr-abandon.py + bin/pr-abandon + runtime dispatch：find-prs-by-raw → close-pr（fail-closed）→ update-ref refs/archive/raw-<key>/<ts> → 置 raw/I-* dropped + closeout_note(reason+ref) → branch -D。
3. 测试 test-pr-abandon.py（11 ok）+ test-verdict-contract 回归（13 ok，727 文档全解析）。
## Dev-Loop Handoff
- 改动：review_verdict.py / pr-abandon.py / bin/pr-abandon / runtime freely / 新测试
- RED→GREEN：旧实现无 dropped、无 pr-abandon；GREEN 11 ok + 13 ok
- 真实环境：dry-run 输出归档 ref + PR 列表；drop 文档含 reason + ref
