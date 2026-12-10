# Brainstorms — raw-20261210T112350Z

> 结论：**继续**，单一 candidate `C-20261210T112350Z-A`

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜与多文档交叉

关键词族表（≥3 组，均实搜 `docs/`、`bin/`）：

| 关键词族 | 主要命中 |
|---|---|
| `raw-issue-pull --project` | `docs/system/workspace/scripts/runtime/freely:1106`（唯一命中） |
| `--project` in runtime usage | `docs/system/workspace/scripts/runtime/freely` 共 233 处 |
| `cmd_raw_issue_pull` / `raw-issue-pull)` 分派 | `freely:26708-26715`、`freely:27261` |
| `Callers on develop must use --project` | `docs/system/workspace/scripts/sync/raw-issue-pull:59` |
| parity / help 一致性测试 | `docs/system/workspace/scripts/tests/test-raw-issue-pull-parity.py`（测的是 comment 镜像，不测 help） |

怀疑多份文档：一个命令的行为由「顶层 usage 文本」「实现脚本 usage()」「dispatch 转发函数」三处共同描述；只读其中一份必误判。

三类分层表：

| 分层 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | `docs/system/workspace/scripts/sync/raw-issue-pull`（usage 只声明 `--raw-key/--target/--platform`） | 权威：契约来源 |
| 当前生效包装 | `freely:26708 cmd_raw_issue_pull`（原样转发所有参数） | 权威：不改变参数集 |
| 过时声明（缺陷） | `freely:1106` 顶层 usage 多写 `[--project <abs_path>]` | 被证伪：无分派、无实现接受该 flag |

矛盾清单：`freely:1106` 声明 `--project`，但 `cmd_raw_issue_pull` 原样转发给 `sync/raw-issue-pull`，而后者 `case "$1"` 只接受 `--raw-key/--target/--platform/--help`，遇到 `--project` 直接 `Unknown: --project` 退出。实现侧注释 `raw-issue-pull:57-59` 明确说明**故意不支持** `--project`（caller_root 由 `git rev-parse --show-toplevel` 推导，以对当前工位执行 protected-branch 守卫）。两份文档说法冲突，顶层 usage 为过期/错误一方。

平台 open issue 广搜：GitHub #5303 `https://github.com/chatterzhao/freely/issues/5303`、Gitee IL1YIE `https://gitee.com/zhaoquan/freely/issues/IL1YIE`，标题一致 `[RAW-20261210T112350Z] fix: freely --help 顶层为 raw-issue-pull 声明了不存在的 --project 参数`，均为 OPEN。可证伪断言：「顶层 help 与实现不一致」——本地直读源码**支持**该断言。无其它 open issue 覆盖此 claim（按同关键词检索仅此一对镜像）；治理动作：继续。

### 0.1 四行实质结论

1. **外部锚点**：实现 usage `raw-issue-pull:7-8` 写明 `Usage: freely raw-issue-pull --raw-key <key> [--target <dir>] [--platform <github|gitee>]`；实现注释 `raw-issue-pull:57-59` 写明「caller_root 由 cwd 推导，故意不支持 --project」；行为证据 `freely raw-issue-pull --project X` → `Unknown: --project`。
2. **判定**：**bug（帮助契约漂移）**——设计（不支持 --project，强制在目标工位内执行）正确，顶层 usage 文本与实现脱节。
3. **与既有断言冲突**：无。CONSTITUTION/LAWS 未要求 raw-issue-pull 接受 --project；受保护分支守卫依赖「在当前工位执行」的设计不受影响。
4. **影响面**：`docs/system/workspace/scripts/runtime/freely` 的 usage 文本；不改变任何命令分派、参数解析、守卫逻辑。

### 0.2 全局适配四问

- **Q1 类别**：治理元数据修复（CLI 帮助契约与实现对齐），非生命周期变更、非流程能力。
- **Q2 职责边界**：与 `cmd_raw_issue_pull`（转发）和 `sync/raw-issue-pull`（契约）共享职责；实现脚本拥有参数集的最终判定，顶层 usage 必须跟随它。
- **Q3 结构性冲突**：无。按字面「实现 --project」会要求放宽「必须在工位内执行」的守卫，是反设计——问题应定为「help 文本错误」而非「缺功能」。
- **Q4 门禁失配**：现有 parity 门禁测「平台副本一致性」，本轮变更维度是「帮助文本 vs 实现参数集」；不改旧门禁，新增一条针对性测试钉住 help 契约。

### 0.3 二元决策

**继续**。理由：实现设计正确且稳定，缺陷是单一文本声明；无覆盖者 issue 或实现。修法：把 `freely:1106` 的声明改为与实现 usage 一致（移除 `--project`，补 `--platform`），并新增 help-parity 测试。

## 1. 决策（发散 → 收敛）

- **方案 A（采用）**：修订顶层 usage 行，使之与 `sync/raw-issue-pull` 的 usage() 完全一致：`--raw-key <key> [--target <dir>] [--platform <github|gitee>]`；新增静态+行为测试钉住「顶层 help 不声明未实现的 flag」。
- **方案 B（否决）**：在实现中新增 `--project` 参数并改 caller_root 来源——会破坏「必须在包含 raw-key 的工位内执行」的 protected-branch 守卫设计，属用错层次的修改。
- **方案 C（否决）**：只在平台 issue 留评论说明「help 有误」不改代码——dogfood 中按 help 操作的开发者仍会踩坑，未修复契约。

## 2. 验收方向

见 `candidates.md` 的 acceptance_criteria 与 B2 的 `verification/pre-tests.md`。
