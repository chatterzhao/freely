# Brainstorms — raw-20261211T080723Z

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜 + 多文档交叉

| 关键词族 | 检索词 | 主要命中 |
|---|---|---|
| 角色模型 | `FREELY_PRIMARY_PLATFORM`, `resolve_roles`, `raw-20261207T072749Z` | `docs/system/workspace/scripts/sync/platform_roles.py`, `platform-adapter.py` |
| 消费点 | `_claim_platforms`, `_issue_write_targets`, `pr_open_check`, `guarded_pr_update` | `platform-adapter.py:1595/1641/2887/2973` |
| 配置源 | `read_config`, `role_env_with_config`, `toml2env` | `freely_config.py`, `platform-adapter.py:1545` |
| 门禁 | `raw-reconciliation-gate`, `wt-create` | `raw-reconciliation-gate.py:127` |

三类分层：当前生效实现 = `platform_roles.resolve_roles`（纯函数）+ `role_env_with_config`（config 基线 + env 覆盖）；历史局部文档 = 早期「env-only」调用方式；权威恢复点 = raw-20261207T072749Z 角色语义 + 本 raw 证据链。

矛盾清单：`guarded_pr_update` 已用 `role_env_with_config()`（raw-20261211T144856Z），其余三处仍用 `os.environ`；`raw-reconciliation-gate.py` 也只读 `os.environ`。同一进程内两套判据并存 → 半角色状态。

平台 open issue 广搜：同 root cause 的断言（doing claim 平台集合差异）见 `raw-20261211T073832Z`，属边界相邻；本 raw 覆盖 issue 写 / PR 创建 / 整体入口，不重复。

二元决策：**继续（实现未完成）** —— 角色模型已定界，缺的是把 config 真源接到全部消费点；不放宽任何门禁，primary 仍 fail-closed。

### 0.1 全局适配四问

- Q1 类别：副本传播 / 治理元数据修复（角色解析真源统一）。
- Q2 职责边界：`resolve_roles` 拥有判定；`role_env_with_config` 拥有 env/config 优先级；消费点只调用，不自行解析。
- Q3 结构性冲突：无——统一到单一 helper 不产生反设计。
- Q4 门禁失配：门禁维度（平台必需性）与变更维度（判据来源）不一致 → 改判据来源（config 基线），不放宽门禁强度。

## discovery（价值与时效性）

角色模式在 issue 写、doing 认领、PR 创建/推送上整体退化为 legacy，GitHub 抖动仍阻塞生命周期；当前仍相关且 P1。

## research

- 证据 1：`platform-adapter.py` 三处 `resolve_roles(configured, os.environ)`（:1595/:1641/:2887），而 `configured_platforms()` 在 env 缺失时回退 `read_config`。
- 证据 2：`role_env_with_config()`（:1545）已存在且被 `guarded_pr_update`（:2973）使用——修法有现成真源。
- 证据 3：本机实测 `config.toml` 配 gitee-primary/github-intake，但三处消费点仍返回双平台。
- 证据 4：`raw-reconciliation-gate.py:127` 只读 `os.environ`，wt-create 子进程未继承 source_config → gate 退化 legacy，intake 缺副本会误阻塞（本会话复现）。

## decision

判定 **实现未完成**，design_verdict=实现未完成。修法：把三处 `os.environ` 改为 `role_env_with_config()`；`raw-reconciliation-gate.py` 以 config 为基线合并 env（env 显式覆盖），primary 不可用仍 fail-closed。anchor_refs: `platform_roles.py`, `platform-adapter.py:1545/2973`, `raw-20261207T072749Z`。

证伪结论（可复现证据）：本会话实测 role env-only 导致 legacy 回退，覆盖者 owner 见 https://github.com/chatterzhao/freely/issues/5460 与 https://gitee.com/zhaoquan/freely/issues/IL26E1；修复后 RED→GREEN 单测与 gate role-based receipt 均可复现，断言「角色模式整体退化」被推翻。

Decision: 继续实现（已物化 I-20261211T080723Z-A 并完成），平台副本在 PR 合并后关闭。
