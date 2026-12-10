# Brainstorms — raw-20261210T113200Z

> 结论：**继续**，单一 candidate `C-20261210T113200Z-A`

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜与多文档交叉

| 关键词族 | 主要命中 |
|---|---|
| `rg` in governance-check | `docs/system/workspace/scripts/quality/governance-check` 共 16 处（47-55、308、317、330、890-893） |
| `command -v rg` 预检 | 全仓 0 处（governance-check 无预检） |
| `grep` 兜底 / 跨平台契约 | `docs/CROSS_PLATFORM_CONTRACT.md`、`bin/check-cross-platform` |
| `missing promoted_issue_path` 误报 | governance-check:891；本轮实测对已含字段的文件误报 |

多份文档交叉：governance-check 的「检查意图」（字段/索引存在性）与「检查工具」（rg）分离；只读调用点会以为字段真的缺失。

三类分层：
- 当前生效实现：governance-check 用 rg 做存在性检查；
- 当前权威约束：CROSS_PLATFORM_CONTRACT 要求不依赖单一平台二进制；
- 缺陷：无 rg 预检/兜底，16 处 `|| fail` 把工具缺失误判为字段缺失。

矛盾清单：raw 期望「明确错误或 grep 兜底」；现状是 6884 条具体误报（含 `missing promoted_issue_path` 而文件确实有该字段）。平台镜像：GitHub #5307（https://github.com/chatterzhao/freely/issues/5307）、Gitee IL1YJG（https://gitee.com/zhaoquan/freely/issues/IL1YJG）为同一 claim；源码直读+实测**证伪**「字段确实缺失」（文件含 promoted_issue_path:）。无其它 open issue 覆盖。治理动作：**继续**，修工具缺失处理，不改检查语义。

### 0.1 四行实质结论

1. 外部锚点：`governance-check:891` 源码 `rg -n "promoted_issue_path:" ... || fail ...`；实测 `which rg` 为空时该检查对含字段文件 FAIL；CROSS_PLATFORM_CONTRACT 的跨平台约束。
2. 判定：**bug（工具可用性未预检）**——检查设计正确，工具缺失时的错误归因错误。
3. 与既有断言冲突：无。没有任何断言要求必须使用 ripgrep。
4. 影响面：仅 governance-check 的工具层；检查字段/门槛语义不变。

### 0.2 全局适配四问

- Q1：治理元数据/工具链修复，非生命周期变更。
- Q2：与 `check-cross-platform` 共享「跨平台工具可用」职责；governance-check 应自行兜底或明确报错，不依赖调用方环境。
- Q3：无反设计；加 fallback 不引入第二套判定语义，只替换文本匹配实现。
- Q4：门禁维度是「字段存在性」，故障维度是「工具可用性」；新增测试钉住工具缺失时仍能正确判定字段存在性。

### 0.3 二元决策

**继续**：加 rg compat shim（`command -v rg` 缺失时用 grep 兜底，标记 BEGIN/END 便于测试提取），并新增 RED→GREEN 测试；不修改任何检查字段或 fail 条件。

## 1. 决策

- A（采用）：脚本顶部加入带标记的 grep 兜底 shim，覆盖 16 处 `rg -n`/`--fixed-strings` 用法；测试提取真实 shim 行为验证。
- B（否决）：只 `exit 2` 报错——虽明确，但在无 rg 环境完全无法自检，降低可维护性。
- C（否决）：把 16 处 rg 全部改写成 grep——改动面大且易引入正则语义差异，不符合最小改动。

## 2. 验收方向

见 candidates.md 与 B2 pre-tests.md。
