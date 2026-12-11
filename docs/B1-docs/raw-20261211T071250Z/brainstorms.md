# Brainstorms — raw-20261211T071250Z

> 结论：继续，单一 candidate `C-20261211T071250Z-A`。`commands.md` 是运行时消费的公开契约文档，未列入打包清单导致每次 pr-merge 后打包静默降级。

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- `commands.md` / `package-allowlist.txt` → `docs/system/workspace/commands.md`（存在）、`package-allowlist.txt`（未声明该路径）。
- `runtime-file-parity` / `undeclared runtime file` → `bin/freely-package` 的 parity 检查。
- `install-state refresh` → `pr-merge-guarded` 合并后调用 `freely-package --version auto --activate`。
- 分层表：当前证据 `pr-merge` 实测 `[runtime-file-parity] runtime-referenced file missing from package allowlist: docs/system/workspace/commands.md`；权威真源 `package-allowlist.txt`（清单驱动打包）。
- 矛盾：清单的维护规则（"新增 workspace 产品文件必须同时更新此清单"）与现状（commands.md 已作为运行时文档存在但未登记）冲突。
- 二元决策: **继续（修 bug）**。证据（原文引用 + 实测证伪）：`package-allowlist.txt` 原文「新增 workspace 产品文件时必须同时更新此清单，否则打包产物将遗漏」；pr-merge 实测 `[runtime-file-parity] 1 undeclared runtime file(s) - packaging aborted`。证伪结论：若 parity 真源本身误判，则应在 parity 扫描侧修；但 commands.md 确为运行时消费的公开契约，按清单规则应显式登记——属清单缺项，不是误判。后继：B2 物化 I-20261211T071250Z-A → RED/GREEN → PR 合并 develop。
### 外部锚点
- `docs/system/workspace/package-allowlist.txt` 顶部维护责任说明。
- `pr-merge-guarded` 合并输出 `[MERGE-GUARD] warning: install-state refresh failed`。
### 判定
**bug**（清单缺项）：commands.md 作为运行时引用文件未登记入打包清单。
### 影响面
- `docs/system/workspace/package-allowlist.txt`（补一行）。

## 0.1 全局适配反思（四问）
- Q1 类别：工具链/打包能力。
- Q2 职责边界：清单维护归 workspace-governance；parity 检查只验证清单完备性，不改判定。
- Q3 结构性冲突：无。
- Q4 门禁失配：需补断言钉住 commands.md 在清单内，不绕过 parity 门禁。

## 1. Brainstorm
- Option A（采用）：把 commands.md 加入 allowlist 框架文档段。
- Option B（否决）：改 parity 扫描排除公开契约文档——掩盖清单缺项，削弱门禁。

## 2. 收敛与决策
采用 Option A；candidate `C-20261211T071250Z-A` 进入 B2。
