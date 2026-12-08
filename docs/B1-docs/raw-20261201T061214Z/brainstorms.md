---
b1_id: B1-20261201T061214Z
phase_state: completed
source_raw: raw-20261201T061214Z
produced_candidate: C-20261201T061214Z-A
created_at: 2026-12-01
---
# B1_IBM: issue-sync frontmatter Windows 读空

## 0. 设计意图审计
关键词：`_fm_get` / `2>/dev/null || true` → `bin/issue-sync.d/lib-frontmatter.sh:6`；MSYS `/d/...` → issue 正文。
锚点：raw 正文「同一命令把 ROOT_DIR 覆盖为原生 D:/... 路径后 GitHub 与 Gitee 均成功」；wt-close `_fm_get` stdin 读法（已验证）。
判定：实现不完整（读路径未绕开 MSYS + 错误被静默吞掉）。
- 二元决策：继续（stdin 读字节 + `_py_path` 规范化写路径 + 不吞错误）。证据：平台原文 https://gitee.com/zhaoquan/freely/issues/IKZA33 与 https://github.com/chatterzhao/freely/issues/4788；wt-close `_fm_get` 既有实现。无其它 issue 覆盖此修复。
## 0.1 四问
Q1 与 wt-close 已验证做法一致；Q2 不放宽门禁（反而 fail-closed）；Q3 无降级；Q4 无第二真源。
## Decision: 统一 _fm_* 的 Windows 安全读写
## Candidate
- candidate_id: C-20261201T061214Z-A
- status: promoted
- milestone: M-20261201T061214Z-A
