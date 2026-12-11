# Brainstorms — raw-20261210T122017Z

> 结论：**继续**，单一 candidate `C-20261210T122017Z-A`

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜与多文档交叉

关键词族表（≥3 组，均实搜 `docs/`、`bin/`）：

| 关键词族 | 主要命中 |
|---|---|
| `freely issue-index` | `AGENTS.md`「常用工具路径」；`bin/issue-index`；`bin/freely`（无分发） |
| `issue-index` 命令名 | `bin/freely`（无 thin 分发）、`bin/issue-index`、`docs/system/workspace/scripts/lifecycle/issue-index` |
| thin 分发块 `credentials-setup/wt-adopt-pr` | `bin/freely:93-104`（有同类分发，可作为模板） |
| `--project` 转发 | `docs/system/workspace/scripts/lifecycle/issue-index:13`（接受 `--project`） |
| 同类无路由 bin 脚本 | `governance-merge-gate`、`merge-guarded`、`gitee-issue`、`issue-sync-bootstrap` 等 |

怀疑多份文档：一个 `freely <name>` 命令的可执行性由「AGENTS 常用工具路径声明」「`bin/freely` thin 分发清单」「runtime `main()` case 分发表」「`bin/<name>` wrapper」四处共同描述；只读其中一份必误判。

三类分层表：

| 分层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `bin/issue-index` + `docs/system/workspace/scripts/lifecycle/issue-index`（存在且接受 `--project`） | 权威：实现存在 |
| 当前生效包装 | `bin/freely`（thin 分发清单无 `issue-index`） | 权威：入口未接线 |
| 过时声明（缺陷） | `AGENTS.md`「常用工具路径」声明 `freely issue-index` 可执行 | 被证伪：实际 `unknown command` |

矛盾清单：`AGENTS.md` 声明 `freely issue-index — Issue 索引管理`，但 `bin/freely` 的 thin 分发块（含 `issue-adopt`、`credentials-setup`、`wt-adopt-pr`）没有 `issue-index` 分支，runtime `main()` case 分发表亦无该分支，落到默认分支报 `unknown command`。底层脚本存在且完好，缺陷在入口接线。多个同类 bin 脚本同样无路由（`governance-*` 等），属系统性 drift，但仅 `issue-index` 被 AGENTS 明确写成用户可见命令，故本 issue 以其为准。

平台 open issue 广搜：GitHub #5324 `https://github.com/chatterzhao/freely/issues/5324`，标题 `[RAW-20261210T122017Z] fix: 文档声明的 freely issue-index 子命令未接线（unknown command）`，状态 OPEN。可证伪断言：「AGENTS 声明的 freely issue-index 实际不可执行」——本地直读 `bin/freely` + 实跑 `bin/freely issue-index` **支持**该断言。无其它 open issue 覆盖此 claim；治理动作：继续。

### 0.1 四行实质结论

1. **外部锚点**：`AGENTS.md`「常用工具路径」原文 `freely issue-index — Issue 索引管理`；`bin/freely:93-104` 已有同类 thin 分发模板（`issue-adopt`、`credentials-setup`、`wt-adopt-pr`）；`docs/system/workspace/scripts/lifecycle/issue-index:13` 原文 `--project) PROJECT="$2"; shift 2`。
2. **判定**：**bug（入口接线缺失）**——底层实现完好，defect 仅在 `bin/freely` 未把 `issue-index` 接入 thin 分发，且 `bin/issue-index` wrapper 未传 `--project` 导致索引落到错误项目根。
3. **与既有断言冲突**：无。CONSTITUTION/LAWS 未禁止新增 thin 分发；`check-bin-projection` 类检查要求 bin 投影一致，本修法符合其方向。
4. **影响面**：`bin/freely`（加一个 thin 分发分支）、`bin/issue-index`（补 `--project "$ROOT_DIR"`）；不改 lifecycle 脚本逻辑、不改 runtime 分发表。

### 0.2 全局适配四问

- **Q1 类别**：流程能力修复（CLI 入口接线），非生命周期变更、非副本传播。
- **Q2 职责边界**：与 `bin/freely` thin 分发机制、`bin/<name>` wrapper 约定共享职责；入口分发的最终判定由 `bin/freely` 拥有，`bin/issue-index` 负责正确传参。
- **Q3 结构性冲突**：无。按字面「在 runtime 巨石里加 case 分支」会违反 `bin/freely` 头注释「thin commands are dispatched here so the runtime monolith stays within its line budget」，是反设计——问题应定为「thin 分发缺失」而非「runtime 缺分支」。
- **Q4 门禁失配**：现有 `check-bin-projection` 测 bin 投影一致性，本轮变更维度是「CLI 入口可执行性」；不改旧门禁，新增一条针对性端到端测试钉住 `freely issue-index` 可执行。

### 0.3 二元决策

**继续**。理由：实现脚本存在且正确，AGENTS 已声明该命令，缺陷是可定位的单点接线遗漏；无覆盖者 issue 或实现。修法：在 `bin/freely` 补 `issue-index` thin 分发（与 `issue-adopt` 同型），并让 `bin/issue-index` 传 `--project "$ROOT_DIR"`，再新增 dispatch 测试。

## 1. 决策（发散 → 收敛）

- **方案 A（采用）**：在 `bin/freely` 补 `issue-index` thin 分发 `exec "$ROOT_DIR/bin/issue-index" "$@"`；`bin/issue-index` 补 `--project "$ROOT_DIR"`，使索引落在当前项目根；新增静态+端到端测试钉住「`freely issue-index` 可执行且不报 unknown command」。
- **方案 B（否决）**：在 runtime `main()` case 分发表加 `issue-index)` 分支——会让 runtime 巨石继续膨胀，违反 `bin/freely` 头注释的 thin 分发设计，错误层次。
- **方案 C（否决）**：修正 AGENTS.md 删除该命令声明——dogfood 中开发者确实需要 issue 索引能力，删文档等于砍功能，未修复真实缺口。

## 2. 验收方向

见 `candidates.md` 的 acceptance_criteria 与 B2 的 `verification/pre-tests.md`。
