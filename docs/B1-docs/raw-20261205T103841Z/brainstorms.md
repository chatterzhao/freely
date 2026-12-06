---
b1_id: B1-20261205T103841Z
phase_state: completed
source_raw: raw-20261205T103841Z
source_url: https://github.com/chatterzhao/freely/issues/4846
produced_candidate: C-20261205T103841Z-A
created_at: 2026-12-07
---

# B1_IBM: fix — unit 缓存指纹缺少 Python 解释器 / PATH

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表（≥3 组）:
  - 缓存入口 `run_cached.sh` → `docs/system/workspace/scripts/tests/unit/run_cached.sh`（`_fingerprint:28-57`、`KEY:60`）。
  - 指纹字段 `CACHE_VERSION`/`os`/`uname`/`pyutf8`/`pyio`/`tmpdir` → `run_cached.sh:26,31-35`。
  - 解释器/PATH `python3`/`PATH`/`sys.executable` → `run_cached.sh` 指纹未包含；消费者 `bin/test-all` 经 `run_cached.sh` 复用。
  - 既有承诺 → `run_cached.sh:9`「content hash + environment fingerprint」；raw-20261202T125040Z 的「内容哈希 + 依赖指纹 + 环境」。
- 怀疑多份文档: 是——「缓存设计承诺（environment fingerprint）」与「实际四变量环境指纹」不一致。
- 三类分层表:
  - 当前生效实现: `run_cached.sh` `_fingerprint`（现状，缺解释器/PATH）。
  - 历史局部文档: raw issue 正文的复现步骤（背景）。
  - 当前权威恢复点: `run_cached.sh` 头部承诺 + raw-20261202T125040Z 契约。
- 矛盾清单: 设计承诺「environment fingerprint」vs 实现只含 4 个环境变量；PATH/解释器不在其中。
- 二元决策: 继续（方向：指纹加入 python3 真实解释器路径、PATH 规范化哈希、环境体积摘要；CACHE_VERSION 升 v2；补「换解释器必须 miss」回归测试；保留 NO_CACHE 旁路）。

### 外部锚点（引用原文，至少两类）:
- 设计文档/契约: `run_cached.sh:9`「keyed by (content hash + environment fingerprint)」；raw-20261202T125040Z「内容哈希 + 依赖指纹 + 环境」。
- 缺陷源码: `run_cached.sh:31-35`「os=%s uname=%s pyutf8=%s pyio=%s tmpdir=%s」——环境仅 4 变量，无 python3/PATH。
- 既有实现: `run_cached.sh:60`「KEY="$(_fingerprint "$@")"」逐字节重放 stdout+rc。
- 判定（五选一）: **实现未完成**——环境指纹设计存在但覆盖不全，导致过时失败被重放。
- 与既有断言的冲突: 无。修复只让指纹更敏感（更多 miss），不放宽消费者断言。
- 影响面: `run_cached.sh` 指纹与 `CACHE_VERSION`；新增回归测试。

## 0.1 全局适配反思（四问）
- Q1 类别: 流程能力（测试基础设施正确性）。
- Q2 职责边界: `run_cached.sh` 拥有缓存键（内容+依赖+环境）判定；`bin/test-all` 只消费。
- Q3 结构性冲突: 无。仅细化环境指纹。
- Q4 门禁失配: 缓存把「过时失败」当事实，与「缓存只重放已验证结果」维度不一致；修复让环境变化即 miss，consumer 断言不减。

## Input
- raw issue `raw-20261205T103841Z`（GitHub #4846），kind=fix，severity=P1。
- 现象：无 pyyaml 的 python3 跑出的失败被写入缓存；换正确解释器仍重放失败，除非删缓存。

## Problem
`_fingerprint` 只含 cache 版本、args、OS/uname、PYTHONUTF8/PYTHONIOENCODING/TMPDIR、语料与 runtime 哈希，不含 `python3` 实际解释器与 `PATH`，坏环境的失败结果被当作事实重放。

## Brainstorm
### Option A: 指纹加入 python3 真实路径 + PATH 规范化哈希 + 环境体积摘要；CACHE_VERSION v2
- 优点：最小且直接覆盖根因；环境变化即 miss；保留 NO_CACHE；不删断言。
### Option B: 缓存失败结果不落盘（失败不写缓存）
- 优点：简单。缺点：会失去失败复现缓存，但主要问题是环境维度，治标且改变语义。
### Option C: 每次强制 NO_CACHE
- 缺点：放弃缓存收益，违背设计。

## Decision: Option A
- 理由：与「environment fingerprint」承诺一致，最小改动，环境维度变化即 miss，消费者断言不减。B 改变缓存语义且不覆盖成功结果的错误重放；C 放弃缓存。
- 边界：不动断言；保留 NO_CACHE。

## Candidate
- candidate_id: C-20261205T103841Z-A
- status: promoted
- milestone: M-20261205T103841Z-A
- design_verdict: 实现未完成
