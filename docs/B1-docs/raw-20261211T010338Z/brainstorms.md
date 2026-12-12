---
b1_id: B1-20261211T010338Z
phase_state: completed
source_raw: raw-20261211T010338Z
source_url: https://github.com/chatterzhao/freely/issues/5370
produced_candidate: C-20261211T010338Z-A
created_at: 2026-12-12
---

# B1_IBM: guarded 命令角色配置桥接

> 结论：**继续**，单一 candidate `C-20261211T010338Z-A`

## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：resolve_roles / FREELY_PRIMARY_PLATFORM / platform-roles / pr-create-guarded → sync/platform_roles.py、runtime/platform-roles.sh、runtime/freely。
- 三类分层：设计真源 raw-20261207T072749Z（角色 opt-in）；shell 真源 platform-roles.sh::_freely_roles_read；Python 缺口 resolve_roles 只读 env。
- 二元决策：**继续**。证据：https://github.com/chatterzhao/freely/issues/5370 实测向 github(intake) 推分支；本地读码确认 cmd_pr_create_guarded 无配置加载。
- 判定：bug（配置与执行两世界分裂）。
- 影响面：intake 收到代码推送；合并/收口需手工 workaround。

### 0.1 全局适配反思（四问）
- Q1 类别：运行时配置一致性；Q2 职责边界：解析归 platform_roles.py，导出归 platform-roles.sh，入口只调用；Q3 复用判定：复用 tomllib 与现有 toml2env，不造新格式；Q4 反向贡献：config 回退可复用于所有 Python 调用方。

## 1. 根因分析
- Python resolve_roles 只接受 environ；shell 侧 _freely_roles_read 能读 config 但未在 guarded 入口导出到 env。

## 2. 方案评估
- 方案 A（选定）：Python 增可选 project 参数从 config.toml 回退（env 优先）；shell 增 freely_export_platform_roles 并在四个 guarded 入口调用。
- 方案 B：所有调用方手工 export env。否决——易漏，且违背配置真源。
- 方案 C：强制 role-based。否决——破坏 opt-in 语义。

## 3. 结论
继续，单一 candidate。验收：3/3 OK；env 优先；无配置时 legacy 不变。
