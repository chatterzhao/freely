---
b1_id: B1-20261210T082623Z
phase_state: completed
source_raw: raw-20261210T082623Z
produced_candidate: C-20261210T082623Z-A
created_at: 2026-12-12
---

# B1_IBM: freely auth Windows 凭据候选分叉

## 0. 设计意图审计（先于方案）

### B0 前置：关键词广搜 + 多文档交叉
| 关键词族 | 命中 |
|---|---|
| `credentials.env` / `APPDATA` / `XDG_CONFIG_HOME` | `docs/system/workspace/scripts/runtime/freely_user_env.py`、`docs/system/workspace/scripts/sync/platform_credentials.py` |
| `freely auth` / readiness | `docs/B1-docs/raw-20261208T163522Z/issue.md`、`docs/B2-docs/platform/credential-readiness/raw-20261208T162331Z/prd.md` |
| raw key | `docs/B1-docs/raw-20261210T082623Z/issue.md` |

三类分层：当前实现 = `freely_user_env.default_credentials_env_candidates()`（权威候选源）；历史局部 = `platform_credentials._env_file_values()` 硬编码列表；权威恢复点 = `git log` 与已合并的 credential-readiness PRD。

矛盾清单：PRD 明确"不改既有凭据查找顺序"，而 `platform_credentials.py` 后来复制出一份不含 Windows 分支的候选列表，形成分叉。两份文档不冲突——分叉是复制代码引入，不是设计决策。

### 外部锚点
- `docs/system/workspace/scripts/runtime/freely_user_env.py:25-42`：唯一声明 Windows `%APPDATA%/Freely` 与 XDG 候选的真源。
- `docs/system/workspace/scripts/sync/platform_credentials.py:18-27`：硬编码 4 个 POSIX 候选，无 APPDATA/XDG。
- 平台证据：https://gitee.com/zhaoquan/freely/issues/IL1WJ7 、https://github.com/chatterzhao/freely/issues/5263

### 判定
**实现偏差（复制真源导致分叉）**。二元决策：**继续（附方向）**——让 `platform_credentials._env_file_values()` 调用 `freely_user_env.default_credentials_env_candidates()`，删除重复候选列表。

证伪结论：若改为调用真源后 Windows 模拟测试仍 RED，则判定被推翻；实测 RED 0/1 → GREEN 1/0，判定成立。

## 0.1 四问
- Q1 类别：副本传播（凭据候选列表的第二真源消除）。
- Q2 职责边界：`freely_user_env` 拥有候选判定；`platform_credentials` 只消费。
- Q3 结构性冲突：无，不要求每个平台一个实现。
- Q4 门禁失配：cross-platform gate 检查路径/编码，本轮变更正是跨平台候选解析，维度一致。
