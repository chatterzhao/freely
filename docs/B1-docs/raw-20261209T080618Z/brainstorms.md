# Brainstorms — raw-20261209T080618Z

> raw: `raw-20261209T080618Z`（Gitee IL1N3G / GitHub #5189）
> 标题：fix: acp.args 多元素被逗号 join，需多参数的 ACP 工具无法纯配置表达
> 结论：**继续（实现修复）**，单一 candidate `C-20261209T080618Z-A`

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜 + 多文档交叉

一个能力可能有多份文档，其中可能有局部、过期或废弃版本；只读一份必误判。本轮广搜记录：

| 关键词族 | 检索范围 | 主要命中 |
|---|---|---|
| KW1 `acp.args` / `acp_args` | `docs/system/workspace/scripts/runtime/` | `tool-registry-query.py:152`（list 逗号 join）、`freely:14668`（`read -ra` 按空白拆）、`acp-bridge.py:882`（`.split()` 按空白拆） |
| KW2 `join(",")` / `",".join` | `scripts/runtime/*.py` | `tool-registry-query.py:152` 唯一命中；其他字段输出为 `print(value)` |
| KW3 `tool-registry-query.py` / `_tool_registry_get` | `scripts/runtime/freely`、`scripts/tests/` | `freely:107-110`（`_tool_registry_get` 包装）、`freely:115`（`--list`）；`tests/test-acp-tool-config.py`（overlay 查询测试） |
| KW4 `session.supports_fork` / registry overlay | `docs/system/workspace/tools/`、`scripts/tests/` | `tool-registry.toml`、`acp-tool-config.toml`、`test-acp-tool-config.py`（TC1-TC10 覆盖 overlay 分层） |

### 0.0.1 三类分层表

| 类别 | 命中 | 权重 |
|---|---|---|
| **当前生效实现** | `tool-registry-query.py:152` 逗号 join；`freely:14668` `read -ra`；`acp-bridge.py:882` `.split()` | 权威现状——三段分隔符不一致是根因 |
| **历史局部文档** | 无专门描述 `acp.args` 输出格式的契约文档 | 不存在，故不能以「历史约定」豁免 |
| **当前权威恢复点** | raw issue 实测（qoder overlay 双元素参数被拼成非法单参数）；`test-acp-tool-config.py` 的 field 查询用例 | 判定依据 |

### 0.0.2 矛盾清单

1. **查询层 vs 消费层**：查询层用逗号 join 列表，两个消费层都用空白拆分——分隔符协议不一致。
2. **契约 vs 实测**：`acp-tool-config.toml` 契约允许 `args = ["--acp", "--dangerously-skip-permissions"]`，实测最终 argv 是单个字面量 `--acp,--dangerously-skip-permissions`。
3. **隐式约定 vs 显式声明**：当前靠 `args = ["--acp --dangerously-skip-permissions"]`（单元素含空格）绕过，但契约从未声明该约定。

### 0.0.3 二元决策

**继续**：这是真实的契约违约（用户按声明的多元素数组配置后行为错误），非过时诉求；无其它 issue 覆盖。

### 0.0.4 平台 open issue 广搜

| platform | issue_id | title 关键字 | state | 可证伪断言 | 验证结果 |
|---|---|---|---|---|---|
| gitee | IL1N3G | acp.args 多元素逗号 join | open | 多元素 args 被拼成非法单参数 | **支持**（代码三段分隔符不一致 + 实测） |
| github | #5189 | 同上镜像 | open | 同上 | **支持**（同源镜像） |

同一组关键词未命中其它 open issue 覆盖同一 claim；不存在重复/部分覆盖/依赖排序需要。

### 0.0.5 治理动作

**继续**：走 B1 → B2 → RED → dev → GREEN → guarded PR 修 `tool-registry-query.py` 的列表输出分隔符。

## 0.1 全局适配反思

- Q1 类别：治理元数据修复（查询层输出协议），不是生命周期变更。
- Q2 职责边界：`tool-registry-query.py` 拥有「字段值如何序列化给 shell 消费」的判定；`freely` 与 `acp-bridge.py` 只消费，不改。
- Q3 结构性冲突：无。修查询层单点即可，不要求「每个工具一个分支」。
- Q4 门禁失配：现有门禁测配置解析/路径，不测输出分隔符；因此补专门的 RED 测试钉住。

## 1. 发散→收敛→决策

方案 A（选定）：查询层 list 改为空白 join，与 `read -ra` 和 `.split()` 对齐。优点：单点修复，单元素行为不变，不改变运行时协议。缺点：含空格的元素会被拆开——但这是既有隐式约定，本次不扩大 scope。

方案 B（否决）：运行时改为显式数组（NUL 分隔 / 重复 `--acp-arg`）。优点：协议更严谨。缺点：同时改 3 处、扩大回归面，超出本 raw 边界（用户只要求多元素可用）。

方案 C（否决）：在查询层对 `acp.args` 特判输出逗号并让消费层按逗号拆。缺点：引入字段特例，长期漂移风险更高。

**决策**：方案 A。

## 2. 覆盖域 / scope

单点：`docs/system/workspace/scripts/runtime/tool-registry-query.py` 的 list 输出；测试：`docs/system/workspace/scripts/tests/test-acp-tool-config.py` 补多元素用例。不碰 `freely` / `acp-bridge.py`（它们已是空白拆分，修后自然对齐）。

## 3. 完成自检

- [x] §0 有关键词广搜、三类分层、矛盾清单、二元决策
- [x] §0.1 四问回答
- [x] 覆盖域单点、方案有论据
- [x] 下一跳：candidate promoted → B2
