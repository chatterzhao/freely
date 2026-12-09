---
b1_id: B1-20261208T111125Z
phase_state: completed
source_raw: raw-20261208T111125Z
produced_candidate: C-20261208T111125Z-A
created_at: 2026-12-08
---
# B1_IBM: 平台凭据引导（收养 Gitee IL0H31）

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族表：
  - `GITEE_ACCESS_TOKEN` / `GITHUB_ACCESS_TOKEN` / `credentials.env` → `docs/system/workspace/scripts/runtime/freely_user_env.py`、`docs/system/workspace/scripts/sync/github_credential.py`、`/root/.config/freely/credentials.env`（本机实测）
  - `token not configured` / `gh not installed` / `BLOCKING` → `docs/system/workspace/scripts/sync/platform-adapter.py`、`bin/freely feedback`
  - `credentials-setup` / `credentials.env.example` → `templates/`（缺失）、`bin/freely`（缺失，仅 stash 中有草案）
  - raw key `IL0H31` → Gitee issue IL0H31（平台锚点）、本 raw
- 怀疑多份文档：是——凭据查找有 `freely_user_env.py`（路径真源）、`github_credential.py`（候选链）、`platform-adapter.py`（探测与提示）三处，必须交叉读。
- 三类分层表：
  - 当前生效实现：`freely_user_env.py`、`github_credential.py`、`platform-adapter.py`（权重：现状）
  - 历史局部文档：环境安装与重启持久化指南.md（运维记录，权重：背景）
  - 当前权威恢复点：Gitee IL0H31 正文 + `templates/credentials.env.example` 草案（权重：需求真源）
- 矛盾清单：`platform-adapter.py::GitHubHandler.detect_reason` 只探 gh，与 `github_credential.py` 已支持 token 候选链矛盾——有 token 无 gh 仍被判不可用；Gitee 无 token 时只报错不给出建 token URL。
- 二元决策：继续（实现引导文件 + 交互脚本 + adapter 探测/提示统一）。
### 外部锚点
- 平台原文：https://gitee.com/zhaoquan/freely/issues/IL0H31「freely 的 issue / PR / label 等操作走平台 REST API，必须 API token；SSH 密钥只能做 git 的 clone/pull/push」。
- 门禁源码：`github_credential.py::_candidates` 注释「Probe order: explicit env -> configured file -> gh's own keyring」。
- 既有实现：`freely_user_env.py::value()` 路径优先级。
- 判定：实现不完整（gh 硬依赖 + 无引导 + 失败语义不清）。
- 与既有断言冲突：无；本轮只新增能力与提示，不放宽任何门禁。
- 影响面：platform-adapter 探测、feedback 失败语义、templates、bin/freely。

## 0.1 全局适配反思（四问）
- Q1 类别：流程能力 + 治理元数据修复（提示与失败语义）。
- Q2 职责边界：凭据路径由 `freely_user_env` 拥有；候选链由 `github_credential` 拥有；探测与 BLOCKING 提示由 `platform-adapter` 拥有；交互写入由新脚本拥有。
- Q3 结构性冲突：不要求"每个命令一个工位"；不引入第二套令牌真源。
- Q4 门禁失配：无门禁放宽；测试维度是"无凭据时能否给出可操作 BLOCKING + 有 token 无 gh 是否可用"。

## Decision: Option A — 统一凭据探测与引导
- 保留现有候选链真源，只让 `detect_reason` 与候选链对齐；新增 `credentials_doctor()` 输出双平台 BLOCKING 文案；新增交互脚本与 example 文件。

## Candidate
- candidate_id: C-20261208T111125Z-A
- status: promoted
- milestone: M-20261208T111125Z-A
