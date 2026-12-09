# Brainstorms — raw-20261209T054003Z

> raw: `raw-20261209T054003Z`（Gitee IL1KY0 / GitHub #5182）
> 标题：fix: Gitee v5 /pulls 不支持 state=all，不传才是全部
> 结论：**dropped（前提被推翻）**

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜 + 多文档交叉

一个功能可能有多份文档，其中可能有局部、过期或废弃版本；只读一份必误判。本轮广搜记录：

| 关键词族 | 检索范围 | 主要命中 |
|---|---|---|
| KW1 `state=all` / `"all"` | `docs/system/workspace/scripts/sync/platform-adapter.py` | L717（GitHub `gh issue list --state all`）、L1169（`raw-20261208T105122Z`）、L1173（`if state == "all"`）、L1204（`raw-20261208T105104Z`）、L2572（`_list_prs_for_handler(state="all")`）、L2632（docstring） |
| KW2 `/pulls` | 同上 | L819/L868/L884/L894（GitHub REST 路径）、L1279/L1291/L1301/L1317（Gitee 写路径）、**L2608（本次争议点）** |
| KW3 `/search/issues` | 同上 | L668、L753、L762、L1204 |
| KW4 `list_prs` / `find_prs_by_raw_key` / `assess_existing_prs` | `sync/*.py`、`worktree/*.py` | `platform-adapter.py:2572/2628/2631/2649/2668/2678/2687`、`pr_lifecycle.py:159/204` |

### 0.0.1 三类分层表

| 类别 | 命中 | 权重 |
|---|---|---|
| **当前生效实现** | `platform-adapter.py:2572-2628` `_list_prs_for_handler`（gitee 分支 L2605-2626 传 `state`）；`platform-adapter.py:2631` `find_prs_by_raw_key` 调 `_list_prs_for_handler(handler, "all")`；`pr_lifecycle.py:159` `assess_existing_prs` | 权威现状 |
| **历史局部文档** | L1169 `raw-20261208T105122Z`、L1204 `raw-20261208T105104Z` 两条注释——**均属 issues 端点**，不是 `/pulls` | 仅作背景，不得当 `/pulls` 现状 |
| **当前权威恢复点** | 本轮实测（见 §0 锚点 A/B/C/D/E），对 `zhaoquan/freely` 真实仓库 | 判定依据 |

### 0.0.2 矛盾清单

1. **raw 的核心断言 vs 实测**：`/pulls` 传 `state=all` 被 raw 判为「错误语法」；实测 `state=all` 返回 HTTP 200 且分页正确（292 条唯一 PR）。
2. **raw 的类比 vs 端点差异**：raw 引用 `platform-adapter.py:1204` 作为「同类教训」。该注释原文限定 `GET /search/issues`；`/pulls` 是**不同端点、不同枚举**，类比不成立。
3. **raw 的「不传才是全部」vs 实测**：不传 `state` 返回 **0 条**，不是「全部」。若照此实现，会静默漏检全部 merged PR。
4. **raw 内部自相矛盾**：raw 正文写「当前实现虽在本机侥幸返回了 merged PR」——即承认当前实现**能**返回 merged PR，与「错误语法」定性冲突。

### 0.0.3 二元决策

**dropped** —— 前提被推翻（`/pulls` 的 `state=all` 合法且必要；「不传 state 才是全部」为假）。

### 0.0.4 平台 open issue 广搜

| platform | issue_id | title | state | 命中关键词 | 可证伪断言 | 验证结果 |
|---|---|---|---|---|---|---|
| gitee | IL1KY0 | [RAW-20261209T054003Z] fix: Gitee v5 /pulls 不支持 state=all，不传才是全部 | open | `state=all`、`/pulls` | `/pulls` 传 `state=all` 是错误语法 | **推翻**（§0 锚点 A/B） |
| github | #5182 | 同上（raw 副本） | open | 同上 | 同上 | **推翻**（同源 raw，镜像） |

> 说明：本 raw 是 `raw-20261209T023737Z`（pr-create existing-PR 检测）的 dogfood follow-up，其唯一诉求即本条断言；无其它 open issue 覆盖同一 claim。`search-all` 在本轮未额外命中其它同 claim 的 open issue。

### 0.0.5 治理动作

**dropped**：不实现。证据留双平台（`freely comment --issue raw-20261209T054003Z --file ...`），再按 `raw_closeout_gate` 要求在 B1 终态记录提交后关闭双平台副本。

### 0.1 四行实质结论

1. **外部锚点（引用原文，至少两类）**
   - **A（实测 · 合法）**：`GET /repos/zhaoquan/freely/pulls?state=all&per_page=100` → `http=200`，第 1 页 `count=100`、`states={'merged': 99, 'closed': 1}`；分页 `page=1 count=100 / page=2 count=100 / page=3 count=92`，`total_rows=292 unique_numbers=292`（无重复、无缺页）。
   - **B（实测 · 枚举被校验）**：`GET /pulls?state=bogus_value` → `Gitee API 400: {"messages":["state does not have a valid value"]}`。Gitee **确实**校验 `state` 枚举；`all` 能通过校验，说明 `all` 是合法成员，而非「未定义行为」。
   - **C（实测 · 不传 state ≠ 全部）**：`GET /pulls?per_page=100`（不传 state）→ `http=200 count=0`。当前仓库无 open PR，故 `state` 缺省等价于 `open`，**不是**「全部」。
   - **D（实测 · all 是唯一覆盖 merged 的取值）**：`state=closed` → `count=5, states={'closed': 5}`（**不含 merged**）；`state=open` → `count=0`。只有 `all` 同时覆盖 merged + closed。
   - **E（源码注释 · 端点限定）**：`platform-adapter.py:1204-1206` 原文：`raw-20261208T105104Z: Gitee v5 GET /search/issues rejects state=all (HTTP 400). Use two legal reads (open + closed)`；`platform-adapter.py:1169-1172` 原文：`raw-20261208T105122Z: Gitee v5 rejects state="all" with HTTP 400. An empty state is a single plain read covering open AND closed (verified against IL1A4W closed / IL1AFO open)`。两条均**显式限定 issues 端点**。
   - **F（源码 · 调用方依赖 all）**：`platform-adapter.py:2649` `prs = _list_prs_for_handler(handler, "all")`，docstring L2632 `"""Query all PRs (state=all) per platform, keep head refs containing raw-<key>."""` —— 上游 `find_prs_by_raw_key` 的契约就是 `all`。
   - **G（官方文档 · 平台评论原文）**：`comment-platform-1`（platform / mirrored）原文：`我看了 https://gitee.com/api/v5/swagger#/getV5ReposOwnerRepoPulls，state 参数支持 all, open,closed,merged。` —— Gitee v5 官方 Swagger 的 `getV5ReposOwnerRepoPulls` **明确列出 `state` 支持 `all / open / closed / merged`**。这是独立于实测的权威文档锚点，直接推翻 raw 的「`all` 非法」前提。已按 `resolution-20261209T080200Z` 标记 `status: adopted`。

2. **判定（五选一）**：**bug 不存在于 raw 指认的对象上** —— raw 把 `/search/issues` 的枚举约束错误迁移到 `/pulls`。raw 指认的「实现偏差」在 `/pulls` 上不存在；反而 raw 自己提出的修法会引入新 bug。

3. **与既有断言的冲突**：**有**。`find_prs_by_raw_key` 契约要求 `state=all`（L2649/L2632）；raw 的「期望 1：需要全部状态时不传 state 参数」与该契约直接冲突。谁该改：**raw 该改（推翻），实现不改**。

4. **影响面**：若按 raw 实现，`pr-create-guarded` 的 existing-PR 检查（`raw-20261209T023737Z` 刚合入）在 Gitee 上会退化为「只查 open」——本仓库当前 open PR 为 0，即**静默漏检全部 292 条 merged/closed PR**，正是母 raw 要防的「以为没有 PR」。属于回归而非修复。

### 0.2 全局适配四问

- **Q1 类别**：流程能力（pr-create 门禁的平台读取正确性）——但本轮判定为**无需变更**。
- **Q2 职责边界**：`_list_prs_for_handler` 拥有「按 state 枚举 PR」的最终判定；`find_prs_by_raw_key` 拥有「按 raw key 匹配」的判定。raw 试图改前者，但前者的 `all` 取值已被实测证明合法且必需。
- **Q3 结构性冲突**：按字面实现 raw 会要求「Gitee 上不传 state 也能拿全部 PR」——实测不可能（返回 0）。即 raw 的诉求本身在平台上不可满足 → 问题定错了层，应改问题定义（推翻），不是改实现。
- **Q4 门禁失配**：现有门禁维度是「existing-PR 检测能否发现同 raw 的 merged PR」（`tests/unit/test-guarded-pr-existing-pr-check.py`，7 passed）。raw 的修法会让该维度在 Gitee 侧**从绿变红**。不得绕过门禁，也不得就地放宽。

## 1. discovery

raw 于 dogfood `raw-20261209T023737Z`（Gitee IL1I5N / GitHub #5175）时提出，断言 `platform-adapter.py:2608` 的 `_list_prs_for_handler` 对 Gitee v5 `GET /pulls` 传 `state=all` 是错误语法，正确用法是「不传 state 参数才是全部」，并要求补测试断言「调用参数不含 state」。

价值与时效性审视：raw 提出的时间（2026-12-09T05:40:03Z）晚于 `raw-20261209T023737Z` 合入，诉求是加固刚合入的 existing-PR 检测——**动机正确、时效有效**。但其技术前提需独立验证，不能因动机正确而默认成立。

## 2. research

### 2.1 端点差异是本轮关键

`/search/issues` 与 `/pulls` 是两个不同端点，枚举不同：

| 端点 | `state=all` | 不传 state | 依据 |
|---|---|---|---|
| `/search/issues` | **400 拒绝** | 覆盖 open+closed | 源码注释 E（`raw-20261208T105104Z` / `raw-20261208T105122Z`） |
| `/pulls` | **200，合法且分页正确** | **0 条**（缺省=open） | 本轮实测 A/C |

raw 把前者的约束迁移到后者，类比不成立。

### 2.2 `state=all` 不是「侥幸」，而是合法枚举成员

锚点 B 是决定性的：`state=bogus_value` 返回 `400 {"messages":["state does not have a valid value"]}`。Gitee 对 `state` 做枚举校验，非法值会被**明确拒绝**。`all` 返回 200 且数据正确（锚点 A），说明 `all` 在枚举内。

raw 的「属于未定义行为，平台可能返回空/报错」是**推测**；实测显示该推测的两个分支（返回空 / 报错）都不成立——返回空的是「不传 state」，报错的是「非法值」。

### 2.3 照 raw 实现会造成回归

`find_prs_by_raw_key`（L2649）以 `all` 为契约调用。改为「不传 state」后，Gitee 侧退化为只查 open。本仓库当前 `state=open` 为 0 条，即 existing-PR 检查在 Gitee 上**静默漏检全部 292 条 merged/closed PR**——正是母 raw `raw-20261209T023737Z` 要防的失败模式。

raw 的「期望 2：补测试断言调用参数不含 state」会把错误行为钉成测试，进一步放大回归。

### 2.4 raw 的其它诉求项复核

- 「期望 3：复核 GitHub `gh pr list --state all` 是否正确」——GitHub 侧 `all` 合法（`platform-adapter.py:2582` 传 `--state all`），**已满足，无需变更**。
- 「期望 4：回归 existing_pr_gate 仍能发现同 raw 的 merged PR」——当前实现已满足（锚点 A：`state=all` 含 merged 99 条）。**只有不改才能保持**。

### 2.5 附带观察（不属本 raw scope）

`state=merged` 单次读取返回 `The read operation timed out`。当前实现不依赖该取值（用 `all`），故不影响本轮判定；如需跟进应另开 raw。

## 3. decision

**dropped —— 前提被推翻。**

- 覆盖者证据：raw 的唯一诉求「`/pulls` 不该传 `state=all`」被本轮实测（锚点 A/B/C/D）直接推翻；其「正确用法是不传 state」被锚点 C 证明为假（返回 0 条）。
- 现有实现（`state=all`）正确且必需，**不修改任何代码**。
- 不产出 candidate，不进入 milestone，不进 B2/dev。
- 按 `freely-doc-B1_IBM-execution` 的 dropped 举证责任：属「前提被推翻」，证据为可复现的 API 实测 + 源码注释原文。

### 3.1 复现命令

```bash
python3 - <<'PY'
import importlib.util
spec = importlib.util.spec_from_file_location(
    "pa", "docs/system/workspace/scripts/sync/platform-adapter.py")
pa = importlib.util.module_from_spec(spec); spec.loader.exec_module(pa)
h = pa._probe_handler("gitee")
for params, label in [
    ({"state": "all", "per_page": "100"}, "state=all"),
    ({"per_page": "100"}, "state omitted"),
    ({"state": "closed", "per_page": "100"}, "state=closed"),
    ({"state": "bogus_value", "per_page": "100"}, "state=bogus"),
]:
    try:
        st, pulls = h._api("GET", "/pulls", params)
        print(label, "http=", st, "count=", len(pulls or []))
    except Exception as e:
        print(label, "ERROR", str(e)[:160])
PY
```

实测输出（2026-12-09，`zhaoquan/freely`）：

```
state=all     http= 200 count= 100   # 3 页共 292 条唯一 PR，含 merged 99 / closed 1
state omitted http= 200 count= 0     # 缺省 = open，当前无 open PR
state=closed  http= 200 count= 5     # 不含 merged
state=bogus   ERROR Gitee API 400: {"messages":["state does not have a valid value"]}
```

## 4. 下一跳

**终止 B1_IBM 流程**（dropped）。不进入 `freely-doc-B2_IBM-execution`。

落地顺序（按 skill 要求）：
1. raw frontmatter 改 `phase_state: dropped` + `closeout_note` + `completed_at`
2. 本文档随分支 commit → `freely pr-create-guarded` → `freely pr-merge-guarded develop <branch>`
3. merge 持久化后，`freely comment --issue raw-20261209T054003Z --file <本文档>` 把证据留到双平台
4. 再关闭双平台副本（`raw_closeout_gate` 要求 B1 终态记录已提交）
5. `freely wt-close --raw-key 20261209T054003Z`
