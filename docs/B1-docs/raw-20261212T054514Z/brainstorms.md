---
b1_id: B1-20261212T054514Z
phase_state: completed
source_raw: raw-20261212T054514Z
source_url: https://gitee.com/zhaoquan/freely/issues/IL2AS2
produced_candidate: C-20261212T054514Z-A
created_at: 2026-12-12
---
# B1_IBM: gitee 平台 close 副本失败时空错误，缺「查全状态」引导
## 0. 设计意图审计
- 关键词族表: GiteeHandler.close_issue → platform-adapter.py:1200（失败仅返回 status=error，丢弃 r.stderr）；_report_platform_statuses → raw_lifecycle_effects.py:~67（只打印 error 字段）；gitee-issue.py cmd_list:269-279（--state '' 不传 state → 查所有状态）
- 三类分层: 原始 HTTP 404（gitee CLI 有）；归一化空错误（adapter 丢弃）；可执行排查引导（缺）
- 矛盾清单: close 失败展示 `IL28LJ: ` 空串，开发者无法判断「不存在」还是「已 closed」；反复手工查，浪费 token
- 二元决策：**继续**（单一 candidate C-20261212T054514Z-A）。证据：https://gitee.com/zhaoquan/freely/issues/IL2AS2 原文描述空错误；证伪断言「保留原始错误 + list --state '' 引导可区分不存在/已关闭」经 test-gitee-close-guidance 11 ok + 真实 close IL28LJ 端到端（error 含 HTTP 404 + 引导）验证成立。
### 外部锚点
- raw-20261210T050149Z（404 幂等处理范式，本 raw 沿用错误信息保留）
- gitee v5 list 不传 state 返回 open+closed（本 raw 单例查询依据）
- 判定: 诊断缺口（错误吞掉 + 无引导）。影响面: platform-adapter.py + raw_lifecycle_effects.py + 新测试。
### 0.1 全局适配反思
- Q1: close 错误不可操作。Q2: guidance 单一函数源，adapter + lifecycle 共享。Q3: 无冲突。Q4: 不改 fail-closed。
### 治理动作
- **继续**：C-20261212T054514Z-A → B2 → 测试 → pr-create。
