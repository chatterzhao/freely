---
b1_id: B1-20261210T083002Z
phase_state: completed
source_raw: raw-20261210T083002Z
source_url: https://github.com/chatterzhao/freely/issues/5277
produced_candidate: C-20261210T083002Z-A
created_at: 2026-12-11
---

# B1_IBM: test-all 悬空测试引用

> 结论：**继续**，单一 candidate `C-20261210T083002Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：`test-harness-validator-overlay` → `bin/test-all:30,126`；`harness_config._registry` / `harness_status.load_registry` → `docs/system/workspace/scripts/runtime/`；`effective registry` → `raw-20261209T080531Z` / `f95d4e8e2`。
- 三类分层：历史先例 `docs/B1-docs/raw-20261209T080531Z/`（校验器接入 overlay）；当前实现 `harness_config.py` / `harness_status.py`；测试面 `test-harness-project-overlay.py`（相邻但不同判据）。
- 矛盾清单：`bin/test-all` 注册了一个 git 全历史中都不存在的测试文件；实现已落地、回归测试缺失。
- 二元决策：**继续**。证据：`grep -n test-harness-validator-overlay.py bin/test-all` 命中两处；`git log --all -- <path>` 空；`bin/test-all` 实测 `test-harness-validator-overlay.py` 计入 failing。
- 外部锚点：`https://github.com/chatterzhao/freely/issues/5277`；`https://gitee.com/zhaoquan/freely/issues/IL1WLI`。
- 判定（五选一）：bug（测试契约悬空：已注册测试文件缺失）。
- 影响面：CORE/CI_CORE 测试门禁可信度；harness 双模型能力判据无回归保护。

### 0.1 全局适配反思（四问）
- Q1 类别：测试基础设施缺口（非产品能力缺失）。
- Q2 职责边界：测试文件归 `docs/system/workspace/scripts/tests/`；`bin/test-all` 只注册，不实现。
- Q3 复用判定：已有相邻测试 `test-harness-project-overlay.py`，但判据不同，不复用、不制造第二套语义。
- Q4 反向贡献：把「两模型能力判据必须一致」固化为可复用回归测试，供后续 harness 变更消费。

## 1. 根因分析
- `f95d4e8e2` 让 harness_config/harness_status 改读 effective registry，但测试文件随变更遗漏，注册行留在 bin/test-all。
- 结果：`bin/test-all` 把缺失文件计为 failed，CORE 门禁长期带噪，真正的双模型一致性无回归保护。

## 2. 方案评估
- 方案 A（选定）：补 `test-harness-validator-overlay.py`，断言（1）显式 project overlay 对两模型均可见；（2）两模型能力判据对齐；（3）handshake_supported=false 在两模型均为 unsupported。
- 方案 B：从 `bin/test-all:30,126` 移除注册。否决——删除测试意图，双模型一致性失去保护，与 raw 结论相悖。
- 方案 C：复用 `test-harness-project-overlay.py` 改名冒充。否决——判据不同，制造语义混淆。

## 3. 结论
继续，单一 candidate。验收：新测试 3/3 OK；`bin/test-all` 不再把该文件计为 failing；RED→GREEN 有真实证据。
