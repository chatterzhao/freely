# Brainstorms — raw-20261210T050149Z

> 结论：**继续**，单一 candidate `C-20261210T050149Z-A`

## 0. 设计意图审计（先于方案）
- 关键词广搜（≥3 组）：
  - `release_doing` → platform-adapter.py:1895；bin/issue-sync.d/*；wt-close。
  - `close_issue` / `close_dropped` / `_close_from_truth` → platform-adapter.py:1931 / 1958 / 2553（关闭成功路径内均未释放 doing）。
  - `claim_ownership_decision` / `read_local_ownership` → platform-adapter.py:1622 / 1662（no_local_claim → False）。
  - `remove_label` → platform-adapter.py:659（GitHub）/ 1202（Gitee，404 未归一化）。
  - `raw-20261207T070858Z` / `doing 释放` → docs/B1-docs/ 历史记录（声称已修，仍复现）。
- 三类分层：当前生效实现 = platform-adapter.py 的 `release_doing`（仅由调用点触发）；历史局部文档 = raw-20261207T070858Z 的修复说明（声称已覆盖，但关闭核心未接入）；权威约束 = issue 中「关闭即释放、幂等、跨设备」验收。
- 矛盾清单：raw-20261207T070858Z 声称已修 vs IL1L8T（closed 2026-12-09 后仍 doing）；注释「仅 primary 持有 doing」vs 历史遗留双平台残留。
- 二元决策：**继续**。覆盖者证据缺失——历史修复未进入关闭核心，closed+doing 仍可复现。平台副本：gitee IL1TV8 https://gitee.com/zhaoquan/freely/issues/IL1TV8 ；github #5251 https://github.com/chatterzhao/freely/issues/5251 ，同一 claim，无其他 owner。
- Q1 生命周期变更（关闭副作用）；Q2 与 `claim_doing` / issue-sync close 共享职责，释放应放在关闭成功路径内部；Q3 按字面实现不会要求「每个文档一个工位」，无反设计；Q4 现有门禁测路径/存在性，本轮需以单元+集成测试钉住「关闭即释放、幂等、无本地 claim 也释放」。

## 0.1 全局适配四问
- Q1：生命周期变更（issue 关闭的 doing 释放副作用）。
- Q2：release_doing 为唯一释放真源；关闭动作是授权来源。
- Q3：无结构性冲突——不新增工位/IBM 门禁。
- Q4：门禁维度错配（现状只测路径），新增 AT 覆盖状态传播，不放宽既有门禁。

## 1. 决策
- 方案 A（采用）：把 doing 释放收进 `close_issue` / `close_dropped` / `_close_from_truth` 的成功路径；释放以关闭动作授权，no_local_claim 视为 self（other_session 仍需显式授权）；Gitee 404 / Labels not found 归一化为已释放；释放覆盖所有配置平台以清理历史残留；raw_lifecycle_effects 的 close-platforms / close-linked 同步调用。
- 方案 B（否决）：只在 wt-close / issue-sync close 调用点补释放——历史修复已证明调用点分散必然遗漏。
- 方案 C（否决）：定期脚本扫全平台清理——治标不治本，且无关闭时原子性。

## 2. 平台 open issue 广搜
- gitee IL1TV8 / github #5251 为本 issue 自身；未见覆盖者 open issue。
- 治理动作：继续，不 absorbed / dropped。
