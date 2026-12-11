# Brainstorms — raw-20261211T085435Z

## 0. 设计意图审计（先于方案）

### 0.0 关键词广搜与多文档交叉

| 关键词族 | 检索词 | 主要命中（本地） |
|---|---|---|
| ACP init / SDK | `tool-adapter acp`, `ACP binary 探测`, `SDK` | `docs/B1-docs/raw-20261210T082831Z/issue.md`, `raw-20261210T082550Z/issue.md`, `raw-20261210T140952Z/brainstorms.md` |
| sync-tooling / 无 raw_key | `no issue raw_key`, `缺 bin/`, `sync-tooling` | `raw-20261208T160811Z/issue.md`, `raw-20261210T082550Z/issue.md`, `raw-20261211T...` |
| 平台角色 / replica | `roles env-only`, `intake`, `primary`, `reconciliation` | `raw-20261211T080723Z`, `raw-20261210T123321Z`, `raw-20261209T065642Z/issue.md` |
| harness-status / 自定义 bin | `FREELY_ACP_<TOOL>_BIN`, `overlay`, `harness-status` | `raw-20261210T120250Z/issue.md`, `raw-20261210T133005Z/issue.md`, `raw-20261211T142429Z/issue.md`, `raw-20261209T080531Z/issue.md` |

怀疑多份文档：ACP 初始化、tooling 同步、平台角色、harness 校验各自有多份 issue / B2 文档，部分为历史局部实现（已合并），部分为当前权威。只读单份必然误判，以上逐项交叉。

三类分层：
- 当前生效实现：`docs/system/workspace/scripts/lifecycle/raw_reconciliation.py`（role-based 模式，intake missing 不阻塞）、`harness_status.py::resolve_binary`（读 `FREELY_ACP_<TOOL>_BIN`）。
- 历史局部文档：`docs/B1-docs/raw-20261208T160811Z/*`（init tooling sync 首轮修复）。
- 当前权威恢复点：各 breakpoint 的专属 raw / B2 owner issue（见下表）。

矛盾清单：
- raw 描述「harness-status 未读取 FREELY_ACP_HWCLOUD_BIN」与当前实现 `rc_key = FREELY_ACP_{tool.upper()}_BIN` 冲突；当前角色 tool 为 `hwdevspace`，故正确 key 为 `FREELY_ACP_HWDEVSPACE_BIN`。原 key 名已随工具重命名失效，属配置漂移，非实现缺陷。
- raw 描述「reconciliation 要求所有平台副本」与当前 `raw_reconciliation.reconcile()` role-based 模式冲突；但两者在「roles 未导出到 gate 子进程时退化为 legacy 模式」上一致——该缺口已有专属 issue 覆盖。

平台 open issue 广搜：本仓库平台 open issue 中，同 root cause 的断言（roles env-only、init ACP binary 探测、harness overlay、sync-tooling bootstrap）均已有 owner issue，逐条见下表「覆盖者证据」。无新增可证伪断言。

二元决策：**dropped** —— 本 raw 的 4 个断点均已被其他 issue / 已合并实现覆盖，无独立 owner 价值。举证见 §decision。

### 0.1 全局适配四问

- Q1 类别：流程能力 / 副本传播 / 治理元数据修复（多类聚合，非单一生命周期变更）。
- Q2 职责边界：每个断点已有各自 owner issue 与职责边界；本 raw 若继续会形成第二套并行语义。
- Q3 结构性冲突：把 4 个独立断点塞进一个工位会要求「一个问题多套 B1/B2 文档」，反 IBM 单一 owner 设计。
- Q4 门禁失配：无新门禁维度；dropped 走既有 closeout gate（`phase_state=dropped` + `completed_at` + `closeout_note`）。

## discovery（价值与时效性）

该 raw 是 dogfood 验证时把 4 个断点合并记录的一条聚合 issue。提出时间 2026-12-11T08:54:35Z；此后各断点陆续有专属 issue 推进，当前（同一会话复现）其中 3 个已可在现有代码中看到修复或明确 owner，1 个（roles env-only）有独立在途 issue。故本 raw 作为「聚合跟踪项」已无独立实现价值。

## research（覆盖者证据）

| 本 raw 断点 | 覆盖者（issue / 实现） | 证据 |
|---|---|---|
| 1. init --tool-adapter acp SDK 缺失 | `raw-20261210T082831Z`, `raw-20261210T082550Z` | 标题「init 默认解析 tool_adapter=direct，ACP binary 探测与下载在默认路径不可达」「init 不调用 tooling sync，新项目仍缺 bin/scripts/agents」；已合并 `ec1272048` |
| 2. sync-tooling 无 raw_key / 缺 bin | `raw-20261208T160811Z`, `raw-20261210T082550Z` | 标题「init 未同步 bin/ 与 scripts/」「init 不调用 tooling sync」；bootstrap 已 |
| 3. feedback 与 wt-create 副本角色判定不一致 | `raw-20261211T080723Z`, `raw-20261210T123321Z`, `raw-20261209T065642Z` | 标题「adapter roles are env-only so intake still blocks lifecycle」「feedback ignores platform roles, creates on all platforms」；`raw_reconciliation.reconcile()` role-based 分支已存在，缺口=角色未导出到 gate 子进程，归属 080723 |
| 4. harness-status 未读自定义 ACP bin | `raw-20261210T120250Z`, `raw-20261210T133005Z`, `raw-20261211T142429Z` | 标题「harness-status --project ignored when resolving ACP tool overlay」「config schema rejects dynamic FREELY_ACP_<TOOL>_BIN keys」「harness_config 能力判据对齐 harness_status」；当前 `resolve_binary` 已读 `FREELY_ACP_{tool}_BIN` |

本会话实测复现断点 3：无 `--source-platform` 时 `wt-create` 因 github(intake) 缺副本 block；显式 `--source-platform gitee` 后 issue-sync 补齐该副本，工位创建成功。该缺口与 `raw-20261211T080723Z` 同一 root cause。

## decision

判定 **dropped**（前提：诉求已被其他 issue / 实现覆盖，且无独立 I-* owner）。理由：4 个断点均可在上表定位到专属 owner 或已合并实现；继续本 raw 会产生重复工位与返工。按 B1 终态三收束，写 `phase_state=dropped`、`completed_at`、`closeout_note`，并用 `freely comment` 把本证据留到双平台。

- design_verdict: dropped
- anchor_refs: 上表覆盖者 issue 路径与已合并 commit（ec1272048、ad685a64e、5a44c717e）
- next_action: 提交 B1 终态 → pr-create → pr-review → pr-merge → comment 双平台 → issue-sync close → wt-close
