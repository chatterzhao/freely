# Tasks: I-20261209T023737Z-A

- [ ] T1 在 `pr_lifecycle.py` 新增纯函数 `assess_existing_prs(local_head, matches, is_ancestor)`（owner: I-20261209T023737Z-A）
- [ ] T2 在 `pr_lifecycle.py` 新增 `render_existing_pr_guidance(raw_key, matches)`（与判定同源）
- [ ] T3 在 `platform-adapter.py` 为 GitHub/Gitee handler 新增 `list_prs(state="all")`（head ref/sha/state）
- [ ] T4 在 `platform-adapter.py` 新增模块级 `find_prs_by_raw_key(raw_key, platforms)`（含读取失败 ok=False）
- [ ] T5 在 `guarded_pr_update` push 前接入检查A；diverged fail-closed 复用同一引导（检查B）
- [ ] T6 写单测 `docs/system/workspace/scripts/tests/test-guarded-pr-existing-pr-check.py`（AT-001..004），RED→GREEN
