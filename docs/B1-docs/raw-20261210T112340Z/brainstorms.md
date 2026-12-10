---
b1_id: B1-20261210T112340Z
phase_state: completed
source_raw: raw-20261210T112340Z
source_url: https://github.com/chatterzhao/freely/issues/5302
produced_candidate: C-20261210T112340Z-A
created_at: 2026-12-10
---

# B1_IBM: platform-adapter search-all 崩溃

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表: `search-all` / `search_all_platform_open_issue` → `platform-adapter.py:2134`、`freely-doc-B1_IBM-execution` B0 前置；`shutil` → `platform-adapter.py:508`；`_safe` → `platform-adapter.py:3280`。
- 怀疑多份文档: 是——函数 docstring 承诺「A platform read failure is unknown — never a fabricated empty result」，但实现直接遍历 `_safe` 返回值，未区分 list 与 error dict。
- 三类分层: 当前实现 = `platform-adapter.py:2134`（现状）；权威约束 = B1 skill B0 前置 + 函数 docstring；历史背景 = 无。
- 矛盾清单: docstring 的 `unknown` 契约与实现崩溃矛盾；GitHub handler 因缺 `shutil` import 抛 NameError，被 `_safe` 包成 dict 后触发 `AttributeError`。
- 二元决策: **继续**——补齐 import + 防御非 list/非 dict 返回值，恢复 `unknown` 契约。

### 外部锚点
- 设计文档: B1 skill §B0 前置「执行 platform-adapter.py search-all ... 每个平台独立返回 ok 或 unknown」
- 门禁源码注释: `platform-adapter.py:2141`「A platform read failure is 'unknown' — never a fabricated empty result」
- 既有同类实现: `_close_exit_code` 已用 `isinstance(item, dict)` 守卫（`:3289`）
- 判定: **实现未完成**——契约已定义，实现缺 import 与类型守卫。
- 与既有断言的冲突: 有；修复方向是补防御，不改契约。
- 影响面: `platform-adapter.py` 两处；RED 测试；B2 治理文档。

## 0.1 全局适配反思
- Q1: 流程能力（B0 平台广搜入口）
- Q2: 与 `_safe` 错误处理契约共享职责；`search_all_platform_open_issue` 拥有结果归类。
- Q3: 若让各 handler 各自返回统一结构 → 扩散改动；本轮在函数边界统一守卫即可。
- Q4: 门禁测文档存在性，不测平台广搜健壮性；用 RED 测试补判据，不放宽门禁。

## Input / Problem / Decision
实测 `platform-adapter.py search-all task-scan` 抛 `AttributeError: 'str' object has no attribute 'get'`，GitHub handler 另抛 `NameError: name 'shutil' is not defined`。B0 广搜不可用，agent 无法发现双平台重复 issue。
- Option A（选中）：补 `import shutil` + `found` 非 list 记 unknown + 跳过非 dict 条目。
- Option B（否决）：只补 import——仍会在任何平台异常时整体崩溃。
- Option C（否决）：改所有 handler 返回类型——扩散到平台层，超出边界。
## Candidate
- candidate_id: C-20261210T112340Z-A
- status: promoted
- milestone: M-20261210T112340Z-A
