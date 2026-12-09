# PRD — I-20261207T055200Z-A

## Goal

让 GitHub raw 搜索的传输失败走 unknown/重试，而不是事实级 missing 假拦截。

## 实现方案

1. `platform-adapter.py` GitHubHandler.search_raw_issue：`result.returncode != 0` 时 `return None`。
2. 新增 `tests/test-gh-search-transport-not-missing.py`（AT-001 rc!=0→None、AT-002 rc==0 空→matches=[]）。

## Dev-Loop Handoff

- 改动：platform-adapter.py（+3 行守卫）、新增测试脚本。
- RED：AT-001 返回 {'matches': []}。
- GREEN：AT-001 返回 None；AT-002 保持 matches=[]。
- 验收见 `verification/pre-tests.md`。
