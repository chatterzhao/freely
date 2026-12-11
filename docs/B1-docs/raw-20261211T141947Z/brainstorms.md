---
b1_id: B1-20261211T141947Z
phase_state: completed
source_raw: raw-20261211T141947Z
source_url: https://github.com/chatterzhao/freely/issues/5474
produced_candidate: C-20261211T141947Z-A
created_at: 2026-12-11
---

# B1_IBM: pr-merge-guarded 快进 develop 失败留下 staged 重试循环

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表: `/search/issues` → `gitee-issue.py:305`；`search_issues`/`search_raw_issue` → `platform-adapter.py:1246/1370`；`_discover_one` 已知 id → `:2514`；`state=all` → raw-20261208T105122Z
- 三类分层: server-side search（健康 token，性能契约 raw-20261208T060346Z）；list 全枚举（被 raw-20261207T212131Z/061941Z 否定的反模式）；403 权限错误（本 raw）
- 矛盾清单: 仓库级 token 无 `/search/issues` 权限（403）→ 我上一版回退用 open+closed 各翻 20 页 list（82s，误用全枚举）；正确方式应为单次 state-less `list --state ''` 读全量 + identity title 精准匹配 + 提前终止。
- 二元决策：**继续**（单一 candidate C-20261211T141947Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL28MH 原文「仓库级私人令牌无权执行此操作」；证伪断言「open+closed 分开调用是错误方式，state-less 单次读覆盖全部」经 Gitee v5 实测 list --state '' 返回 78 条全部（证伪结论：断言为真）。

### 外部锚点
- raw-20261208T105122Z: Gitee v5 `/search/issues` 拒绝 state=all（HTTP 400）；state-less 单次读是合法方式。
- raw-20261207T212131Z: 全量枚举在网络抖动下卡死 reconciliation gate —— 禁止退回全枚举。
- raw-20261208T061941Z: Gitee v5 API 矩阵，`search` 原语应单次精准读。
- 实测: `search --state open` 与 `--state ''` 均 403（token 权限）；`list --state ''` 4s 返回全部 78 条。

- 判定: 实现偏差（403 回退误用全枚举 + body 关键词误匹配）。
- 影响面: `GiteeHandler._search_issues_via_list`、`search_raw_issue`、`is_identity_title` helper、3 个契约测试。

### 0.1 全局适配反思（四问）
- Q1: 平台读取能力降级 + 回退实现错误。
- Q2: 回退仍在 GiteeHandler 内，不新增第二套发现逻辑。
- Q3: 无结构性冲突。
- Q4: 门禁失配无——fail-closed 不变。

### 治理动作
- **继续**：C-20261211T141947Z-A → B2 → RED/GREEN → pr-create。
