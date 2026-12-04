# Brainstorms — raw-20261202T125255Z

## 0. 设计意图审计（先于方案）

- 外部锚点（原文）: GOAL §1.1「骨架脚本化 + 单一真源 + 状态机写入 + 漂移检查」；`docs/system/workspace/scripts/lifecycle/raw_metadata_contract.py` 已是 frontmatter 单一真源（new_raw_metadata/validate）；`docs/system/workspace/scripts/sync/issue_create_contract.py:203-217` 的 body 投影表是 frontmatter 的镜像；本轮 060341Z/130058Z/125040Z/125255Z 四次收口均因手改 frontmatter 不同步 body 表、写错 kind/phase、漏 IDN 字段反复被门禁拦截。
- 判定：实现不完整——真源已存在，但缺少「生成骨架 + 漂移检查 + 一键修复」的统一入口，AI 仍逐字手写。
- 冲突：无。不删断言、不改 CI_CORE、不放宽门禁；只新增可审计的离线工具。
- 影响面：新增 `bin/meta`（freely meta 投影）与 `meta_scaffold.py`；不改任何门禁判定逻辑。

## 根因

同一事实分散在 frontmatter、正文投影表、SVG、milestones 多处，且生成命令缺失。AI 每次手写都可能在任一处漂移；`raw-reconciliation` / `governance-merge-gate` 只在收口阶段报错，反馈周期长。

## 方案

- A（采用）：新增 `freely meta scaffold`（按真源生成合规骨架，AI 只填实质）、`freely meta check`（离线漂移检查，默认只看脚手架文档，支持 --raw-key/--path 显式范围）、`freely meta sync`（从 frontmatter 一键修复 body 投影表）。复用 raw_metadata_contract 与 issue_create_contract 的投影格式，不重复定义字段。
- B（否决）：把格式写进 review checklist 靠人看——不可机检、必然回归。
- C（否决）：在门禁里自动改派生文件——违反「先修生成器/真源，不手工改派生」，且隐藏真实漂移。

## 决策

采用 A；骨架用 `<!-- meta-scaffold -->` 标记，check 默认只看标记文档（存量历史数据不进门禁信号），显式范围可查任意文档；sync 逐行按真源修复、保留正文其余字节。
