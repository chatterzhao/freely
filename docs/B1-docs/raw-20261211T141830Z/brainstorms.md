---
b1_id: B1-20261211T141830Z
phase_state: completed
source_raw: raw-20261211T141830Z
source_url: https://github.com/chatterzhao/freely/issues/5392
produced_candidate: C-20261211T141830Z-A
created_at: 2026-12-11
---

# B1_IBM: 主平台 Gitee PR 无法由命令合并或关闭

## 0. 设计意图审计（先于方案）
- 关键词族表: `merge_pr`/`close_pr` → platform-adapter.py:1547；`close-pr` 入口 → :3081/:3767；`find-prs-by-raw` → :2973；Gitee v5 `/pulls` → gitee-issue.py
- 三类分层: GitHub handler merge_pr/close_pr（正确，用 _write REST）；Gitee handler（返回 skipped）；pr-merge-guarded _sync_prs_across_platforms（传分支名，错误）
- 矛盾清单: 角色配置 primary=gitee/intake=github，但 gitee PR 无法关闭；close_pr 期望 PR 号，调用方传分支名；skipped 伪装成功
- 二元决策：**继续**（单一 candidate C-20261211T141830Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL28KD 原文「gitee PR merge via API not yet implemented」；证伪断言「仓库级 token 有 PR 写权限，API 路径 /repos/{o}/{r}/pulls/{n} 可用」经实测 404(PR not found) 而非 403 验证成立。

### 外部锚点
- platform-adapter.py:960（GitHub merge_pr 用 _write，正确模式）
- platform-adapter.py:1547（Gitee merge_pr/close_pr 返回 skipped）
- platform-adapter.py:3081（close_pr 期望 PR 号）
- pr-merge-guarded:624-641（_sync_prs_across_platforms 传分支名、失败仅 WARNING）
- 实测: PATCH/PUT /repos/zhaoquan/freely/pulls/99999 → 404 PR not found（路径对、权限够）

- 判定: 能力缺口 + 参数语义错误。
- 影响面: gitee-issue.py (pr 子命令)、platform-adapter.py (GiteeHandler merge/close + find-prs match 加 platform)、pr-merge-guarded (按 PR 号关闭)。

### 0.1 全局适配反思（四问）
- Q1: 平台能力缺口 + 调用参数语义。
- Q2: 平台读写统一走 adapter，不裸 gh/curl。
- Q3: 无结构性冲突。
- Q4: 修 skipped→真实实现，门禁可见。

### 治理动作
- **继续**：C-20261211T141830Z-A → B2 → 测试 → 提交 → pr-create。

<!-- 增量修复：GiteeHandler 无 _write，PR merge/close 必须用 _api；已实测 close-pr 398 返回 200 closed。 -->
