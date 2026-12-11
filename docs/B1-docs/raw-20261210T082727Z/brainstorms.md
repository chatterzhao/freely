---
b1_id: B1-20261210T082727Z
phase_state: completed
source_raw: raw-20261210T082727Z
source_url: https://github.com/chatterzhao/freely/issues/5267
produced_candidate: C-20261210T082727Z-A
created_at: 2026-12-10
---

# B1_IBM: ensure-acp-binary registry 路径与 triplet

> 结论：**继续**，单一 candidate `C-20261210T082727Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表:
  - `ensure-acp-binary` / `tool-registry.toml` → `scripts/runtime/ensure-acp-binary`、`paths.sh`、`freely`
  - `freely_tool_registry_path` → `scripts/runtime/paths.sh:15`（唯一真源）
  - `MINGW|TRIPLET|unknown` → `ensure-acp-binary` case 分支、Windows 404
  - `2>/dev/null` → `freely` 调用 ensure-acp-binary 处
- 怀疑多份文档: 是——#4154 的历史 issue、当前源码、调用方三者需交叉。
- 三类分层表:
  - 历史先例: `docs/B1-docs/raw-20261103T132614Z/issue.md:44`（GH #4154：同类路径漂移）
  - 当前权威路径真源: `scripts/runtime/paths.sh`（accessor 已存在，freely:90-91 已对齐）
  - 当前缺陷实现: `scripts/runtime/ensure-acp-binary`（仍用 `$SCRIPT_DIR/tool-registry.toml`）
- 矛盾清单: freely 主程序已用 accessor，ensure-acp-binary 漏改；路径不存在导致 registry 读取失败，调用方把 stderr 吞掉只留 WARN。
- 二元决策: **继续**。证据：仓库实测 `docs/system/workspace/tools/tool-registry.toml` 存在而 `scripts/runtime/tool-registry.toml` 不存在。
### 外部锚点（引用原文，至少两类）:
  - 设计真源: `scripts/runtime/paths.sh:15` `freely_tool_registry_path`
  - 历史先例: `docs/B1-docs/raw-20261103T132614Z/issue.md:44`（#4154）
  - 当前调用方: `scripts/runtime/freely:21562` `2>/dev/null`
- 判定（五选一）: bug（实现偏离已确认的路径 accessor 契约 + 平台覆盖缺失）。
- 影响面: ensure-acp-binary、freely ACP 初始化、Windows 平台 ACP 安装。
### 0.1 全局适配反思（四问）
- Q1 类别: 运行时能力（ACP binary 发现/安装）+ 跨平台适配。
- Q2 职责边界: 路径解析归 paths.sh accessor；ensure-acp-binary 只消费 accessor；stderr 归调用方透传。
- Q3 复用判定: 已有 accessor，不新建第二套路径真源。
- Q4 反向贡献: Windows triplet 是通用跨平台能力，落实现目录。

## 1. 根因分析
- 根因 1: `ensure-acp-binary:9` 硬编码 `REGISTRY="$SCRIPT_DIR/tool-registry.toml"`，该文件在 #4154 后已迁至 `docs/system/workspace/tools/`，主程序已改 accessor 但此脚本漏改。
- 根因 2: `freely` 调用方 `"$ensure_script" ... 2>/dev/null || true` 把真实错误吞掉，只打印泛化 WARN，掩盖根因 1。
- 根因 3: `case "$(uname -s):$(uname -m)"` 只覆盖 Darwin/Linux；MINGW64_NT 落到 `TRIPLET=unknown`，github_release 下载 URL 404。

## 2. 方案评估
- 方案 A（选定）: ensure-acp-binary source paths.sh 并用 accessor 解析 registry；调用方透传 stderr；补 MINGW/MSYS/CYGWIN triplet。
- 方案 B: 在 runtime 目录放一个 tool-registry.toml 副本。否决——制造第二真源，#4154 已明确禁止。
- 方案 C: 只在文档里说明手工设置 FREELY_ACP_*_BIN。否决——不修根因，Windows 仍装不上。

## 3. 结论
- 继续，单一 candidate。验收：registry 路径来自 accessor；错误可见；Windows triplet 非 unknown；RED→GREEN 有真实测试证据。
