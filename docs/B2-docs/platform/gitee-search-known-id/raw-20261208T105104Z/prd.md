# PRD: gitee search state=all 修复

## Goal
恢复 gitee 平台 raw issue 发现能力，使 `wt-create --source platform` 能从 gitee 读取 raw issue 并创建工位，不把平台 API 读失败误判为 absence。

## 实现方案
1. `GiteeHandler.search_raw_issue` 用 `("open", "closed")` 两次 `search_issues` 替代 `state="all"`。
2. 合并两次结果，按 `is_identity_title` 身份过滤，构造 matches 字典。
3. 任一读取失败 → 返回 None（unknown），保留 fail-closed；两次都成功且无命中 → `{"matches": []}`。
4. 更新两个契约测试文件的断言，新增 closed 副本合并与读失败 unknown 用例。

## Dev-Loop Handoff
- RED：先跑 `test-gitee-issue-search.py` + `test-platform-adapter-gitee-search.py`，断言当前实现仍传 all → RED。
- 实现：改 adapter，改测试断言。
- GREEN：同两条测试命令全绿；再跑真实 API 搜索验证。
- E2E：`wt-create --source platform` 物化成功。
