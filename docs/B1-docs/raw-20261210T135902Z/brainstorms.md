# Brainstorms — raw-20261210T135902Z
> 结论：继续，单一 candidate `C-20261210T135902Z-A`。scaffold 依赖 stdout 重定向，CLI banner 混入文档首行；新增 --output 直写绕过。
## 0. 设计意图审计
### B0 前置
- `meta_scaffold.py` scaffold 用 print 到 stdout；`bin/freely` banner 已走 stderr。
- 二元决策: **继续（能力增强）**。证据：官方 B2 命令 `... > I-*.md` 生成文档首行为 banner，门禁解析失败；dogfood 中实际发生。证伪结论：banner 已在 stderr，故污染来自重定向路径的脆弱性；提供 --output 直写即可根除，不需改 banner。后继：B2 物化 I-20261210T135902Z-A → --output RED/GREEN → PR。
### 锚点
- B2 skill 文档的重定向命令；meta scaffold --output 缺失。
### 判定
**bug**（产物路径脆弱）。
### 影响面
- `docs/system/workspace/scripts/lifecycle/meta_scaffold.py`。
## 1. Brainstorm
- Option A（采用）：scaffold 增加 --output，直接写文件；stdout 行为不变。
- Option B（否决）：移动 banner——已走 stderr，不解决重定向脆弱性。
## 2. 收敛
采用 Option A；candidate `C-20261210T135902Z-A` 进入 B2。
