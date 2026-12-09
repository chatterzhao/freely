---
b1_id: B1-20261208T155032Z
phase_state: completed
source_raw: raw-20261208T155032Z
produced_candidate: C-20261208T155032Z-A
created_at: 2026-12-08
---
# B1_IBM: self-host init 删除 .githooks
## 0. 设计意图审计
- 关键词族：sync_repo_hook_assets_from_source / rm -rf target / cp -R source。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL0376 ：source==target 时先删源致 cp 失败、钩子全 D。
- 外部锚点：issue 原文「先 rm -rf target 再 cp -R source target」；源码逐字命中。
- 判定：bug（未处理 source==target 且拷贝失败破坏现状）。
## Decision: source==target 短路；拷贝走临时目录原子替换，失败保留现有钩子。
## Candidate
- candidate_id: C-20261208T155032Z-A
- status: promoted
- milestone: M-20261208T155032Z-A
