---
b1_id: raw-20261201T093053Z
source_raw: raw-20261201T093053Z
produced_candidate: C-20261201T093053Z-A
status: brainstormed
primary_platform: github
platform_ids:
  github: '4801'
  gitee: IKZFDW
---

# B1 Brainstorm — raw-20261201T093053Z

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜 + 多文档交叉

**关键词族（≥3 组，检索 docs/、bin/、.freely/）**

| 族 | 关键词 | 主要命中 |
|---|---|---|
| 写动作 | `gh issue create` / `issue comment` / `issue close` / `issue edit` / `issue delete` | platform-adapter.py:326/344/352/357/364 |
| 回退机制 | `GraphQL` / `REST` / `fallback` / `gh api --method` | platform-adapter.py:503（set_assignee REST）、:510-530（list 的 REST 回退）、tests/test-platform-adapter-github-rest-fallback.py |
| 标签 | `ensure_github_labels` / `gh label create` / `NOT auto-create` | platform-adapter.py:310-324 |
| 认证 | 细粒度 PAT（`github_pat_`）/ `Resource not accessible` | 2026-12-01 实测：feedback PARTIAL；REST POST 201（#4800/#4801） |

**一个功能可能有多份“文档”**：适配层的说明分布在模块头部契约注释（:1-100）、方法内注释（:310-324、:510-530）、以及测试夹具（test-platform-adapter-github-rest-fallback.py、test-platform-adapter-gitee-search.py）。仅读方法体必漏掉“list 已回退、write 未回退”的矛盾。

**三类分层**

| 层级 | 文件 | 权重 |
|---|---|---|
| 当前生效实现 | platform-adapter.py 的 GitHubHandler 方法（:310-370） | 真相，判定依据 |
| 历史局部文档/注释 | :313「GitHub does NOT auto-create labels」；:510-518「GraphQL 504… REST independent」 | 对当前实现仍有效的设计依据 |
| 权威恢复点 | tests/test-platform-adapter-github-rest-fallback.py（list 回退的既有验收）；test-platform-sync-entrypoint.py（adapter 单写入口） | 定义“回退该怎么测”的既有标准 |

**矛盾清单**

1. `create_issue/close/comment/update/delete`（GraphQL-only）与 `list`（GraphQL→REST 回退）+ `set_assignee`（纯 REST）冲突：同一 handler 内对“GraphQL 不可用”采取两套策略。
2. 模块注释宣称 GitHub 不自动建标签（:313），而 REST `POST /issues` 的 `labels` 字段在缺失标签时的行为无文档化保证——两条路径的标签语义必须显式对齐（B2 结论：REST 路径先 bootstrap 标签）。
3. 2026-12-01 实测与代码假设冲突：代码假定 GraphQL 对已认证用户可用；细粒度 PAT 下 GraphQL createIssue 403，而 REST 201。

**二元决策**：**继续**（方向：把 list 的既有回退原则扩展到全部写路径；不是新建机制）。被覆盖的临时判断：曾考虑“只换 create 为 REST”（方案 A，见 §1），因 comment/close/edit 同类失败而否决。

## 0.1 全局适配四问

- **Q1 类别**：流程能力 + 副本传播（平台写动作的统一执行契约）。
- **Q2 职责边界**：与 `issue-sync`（决定写什么）共享职责；adapter 拥有“怎么写到平台、写失败怎么办”的最终判定；`test-evidence`/`test-gate` 不涉及。
- **Q3 结构性冲突**：按字面“每个动作都有候选链”会不会膨胀？只在 **GitHub handler 的 5 个写方法 + 标签 bootstrap** 落地，Gitee 纯 REST 不引入；不会要求“每文档一工位”“每次同步走 IBM”等反设计。
- **Q4 门禁失配**：现有 adapter 测试（issue-write-one/create、rest-fallback(list)）测的是“单路径行为”；本轮维度是“多候选顺序与回退触发”，需新增断言（顺序、成功路径不触发 REST、used-strategy 可观测、全失败原因聚合）——新增而非放宽。

### 四行实质结论

1. **外部锚点**：platform-adapter.py:510 注释「`gh issue list --json` goes through GraphQL … REST is independent and stays available」（同类实现先例）；tests/test-platform-adapter-github-rest-fallback.py（list 回退验收）；:313「GitHub does NOT auto-create labels」（标签约束）；实测 REST 201 vs GraphQL 403（认证约束）。
2. **判定**：**设计不完整**——回退原则只应用在只读 list，写路径从未覆盖；不是实现偏差（写路径根本没有回退设计）。
3. **与既有断言冲突**：无强制冲突；既有断言（adapter 单写入口、list 回退、标签 bootstrap）必须保持为真，新增断言只加不减。
4. **影响面**：GitHubHandler 的 create/update/comment/close/delete/ensure-labels；`issue-sync create/update/comment/close` 的失败语义（PARTIAL rc=3 保持不变）；新增测试文件；不涉及门禁脚本本身。

## 1. 发散：候选方案

- **A 只换 create**：解决建单，但 comment/close/edit 仍会在下一环节失败。否决。
- **B 候选链 + 自动回退（选定）**：GraphQL → REST →（HTTP 未实现，列为 non-goal/revisit），权限类错误继续下一个候选；不确定错误先查重；全失败聚合原因；成功记录 used-strategy。
- **C 换 classic PAT / GitHub App**：把认证倒退到 GitHub 不再推荐的方式，与 raw 期望相反。否决。

## 2. 收敛：修改边界

- 范围：GitHubHandler 的 `create_issue` / `update_issue` / `add_comment` / `close_issue` / `ensure_github_labels`（REST 版 bootstrap）。
- `delete_issue`：GitHub REST 无 issue 删除端点，保留 GraphQL-only，错误信息显式说明；列入非目标与 revisit_trigger（一旦 REST 提供端点即纳入）。
- 第三层“直接 HTTP”本轮不实现，仅在候选链结构上留位（tuple 列表），列入 revisit_trigger。

## 3. 关键设计点

1. `_github_with_fallback(action, candidates)`：候选 = `(strategy_name, callable)`；返回 `(result, strategy, reasons)`。错误分类集中：`permission_class`（401/403/`Resource not accessible`/`permission`）、`ambiguous`（timeout/5xx/connection reset）、`other`。
2. 可观测：成功回执附 `strategy: graphql|rest`；CLI（issue-sync/feedback）在 `--json`/回执中透出；失败 `error = "graphql: …; rest: …"`。
3. 幂等：`ambiguous` 失败才查重（REST GET `repos/{repo}/issues?state=all&per_page=50`，匹配器复用 identity 契约 `^\[(?:RAW|I)-{key}(-[A-Z])?\]`，与 `search_raw_issue` 的 `--state all` 对齐，不新造第二套匹配语义）；权限类失败确定未创建，直接走 REST；查重命中则返回既有编号（strategy=`dedupe`）。
4. 标签：REST 路径先 `POST /repos/{repo}/labels`（422 已存在即忽略）bootstrap 缺失标签，再带 `labels` 建单；测试断言建单后回读的 labels 集合与请求一致。GraphQL 路径保留既有 bootstrap 逻辑不改。
5. 测试 seam：沿用 `tests/test-platform-adapter-github-rest-fallback.py` 的 `pa.subprocess.run` monkeypatch（模块级 run_text 走同一入口）；CLI 级用例通过 bash + PATH 上的 `gh` stub 脚本（带 shebang，bash 可直接执行，不依赖 exe shim）。

## 4. 风险与回退

- 误判可回退 → 真权限错误被掩盖：错误信息保留两条原因，PARTIAL 语义不变。
- REST 重试重复建单：不确定类失败先查重；权限类不可能已创建。
- 标签静默丢失：REST 路径显式 bootstrap + 回读断言（AC-7）。

## 5. 修订：GREEN 实测后的根因修正（2026-12-01）

初版把 403 归因为“GraphQL 不支持细粒度 PAT”，实测证伪：

- 弱令牌（gh 的 GH_TOKEN/keyring 优先级更高者）在 GraphQL 与 REST 上同为 403；
- `GITHUB_ACCESS_TOKEN` 在 GraphQL 与 REST 上均可写（探针 #4803/#4804 `strategy=graphql`）。

真实根因：**gh 凭据优先级（GH_TOKEN > GITHUB_TOKEN > keyring）** 让权限不足的令牌静默压过配置里的权威令牌，adapter 之前未注入配置令牌。修复随之扩展为“凭据单源（adapter 钉 GH_TOKEN=GITHUB_ACCESS_TOKEN）+ 候选链回退（纵深防御）”。回退设计、幂等、标签与 delete 语义不变；AC-9 表述已按此修订。

