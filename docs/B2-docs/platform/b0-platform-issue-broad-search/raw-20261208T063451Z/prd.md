# PRD: B0 平台 open issue 广搜与多 issue 治理
## Goal
让 B0 主动在当前仓库平台上按关键词检索 open issue，把命中当作待证伪 claim，并给出多 issue 治理动作。
## 实现方案
1. platform-adapter.py: compile_search_intent（平台无关意图→平台 q）、search_all_platform_open_issue（跨平台、去重、unknown 保留）、search-all CLI；GitHubHandler.search_issues。
2. freely-doc-B1_IBM-execution §0：平台广搜表、claim 证伪项、多 issue 三态治理表、治理动作追问。
## Dev-Loop Handoff
RED 契约测试→实现→GREEN→真实 dry-run（两平台 ok、含命中与治理决策）。
