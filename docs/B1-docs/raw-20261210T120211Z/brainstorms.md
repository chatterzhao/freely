## 0. 设计意图审计（先于方案）
### B0 前置：关键词广搜 + 多文档交叉
- 关键词族：`PROJECT_ROOT` / `load_config` / `project relocation` / `doctor` → 平台原文 https://github.com/chatterzhao/freely/issues/5318 与 https://gitee.com/zhaoquan/freely/issues/IL1YS8。
- 三类分层：当前生效实现 = develop HEAD `docs/system/workspace/scripts/runtime/freely:4518-4528` 的存在性校验；历史局部 = raw 原文；权威恢复点 = develop HEAD 源码。
- 矛盾清单：无——raw 所述硬失败在 develop HEAD 100% 复现（`doctor` / `live-status` 均 exit 1）。
- 二元决策：**推进完成（absorbed → I-20261210T120211Z-A）**，非 dropped；不修表面症状，修 `load_config` 未利用 `--project` 真源的根因。

### 外部锚点（引用原文）
- `AGENTS.md`「会话启动检查」：要求 `cd <project-path>` 后以真实项目路径操作；本项目迁移后该契约与 config 绝对路径冲突。
- `docs/CONSTITUTION.md` §5（执行）：禁止绕过门禁；本修复只经 fix 工位 + guarded merge，未用 --no-verify/--force。
- 同类实现：`freely_config.py upsert` 是既有 config 写入真源，本修复复用而非新建第二套语义。

# Brainstorms: raw-20261210T120211Z

## 0. 判定

这是 **bug**：项目被整体迁移后 `load_config` 对失效的 `PROJECT_ROOT` 只做存在性校验并 `exit 1`，没有任何自愈或可执行修复指引。不是增强需求，是 dogfood 迁移场景的真实失败。

## 1. 覆盖域

raw issue 提到的点，逐项分析：

| 点 | 落点 | 本次是否处理 |
|----|------|--------------|
| `PROJECT_ROOT` 指向不存在的旧路径 | `docs/system/workspace/scripts/runtime/freely` `load_config()` ~L4525 | 是 |
| `doctor` / `live-status` 硬失败 | 同一 `load_config` 校验分支 | 是 |
| scan 把 prunable 幽灵工位列为 ready | `task-lifecycle-scan.py` 的 worktree 判定 | 否，另开 raw（独立边界） |
| 自愈审计 | `.freely/run/` 审计记录 | 是 |

覆盖域收敛：本 issue 只处理 **PROJECT_ROOT 失效的受控自愈**；scan 幽灵工位是独立的扫描器问题，不混在一起。

## 2. 根因分析

`load_config()` 流程：`source_config()` 从 `.freely/config.toml` 读 `PROJECT_ROOT` → 校验非空/绝对/目录存在 → 不存在即 `log_error` + `exit 1`。

`config.toml` 存的是**迁移前的绝对路径**。项目被 mv / cp / 从备份恢复 / 从一个 codespace 迁到另一个后，这个绝对路径和真实目录脱钩。运行时已经通过 `--project` 拿到了正确目录（本 sandbox 中 `resolve_project_or_fail` 能解析到 codespace 新路径），但校验逻辑没有利用这个已知真源，导致自废武功。

不是“用户必须手工改配置”的产品定位——Freely 面向任意托管项目，迁移/复制是常态，配置里写死绝对路径本身就是脆弱设计。

## 3. 方案方向

| 方向 | 做法 | 优点 | 代价 |
|------|------|------|------|
| A. 只报错不修 | 改进错误文案，打印正确路径 | 零风险 | 用户仍需手工编辑，未解决核心痛点 |
| B. 受控自愈（选中） | 当 `PROJECT_ROOT` 失效但 `--project`/git 根有效时，用 `freely_config.py upsert` 修正 config，写审计记录，重新 source | 一次修复，后续命令全可用；可审计可回滚 | 需要防误修：只在候选目录确实是 freely 项目时动手；候选与配置值不同才写 |
| C. 改成相对路径 | config 里不再存绝对路径 | 根治 | 改动面太大，影响所有 consumer，超出 bug 范围 |

选 B。理由：利用运行时已知的 `--project` 真源，不引入新配置语义；写入走既有 `freely_config.py upsert` 单一通道；只在明确可判定时修改，失败时保留原硬失败行为，不静默吞错。

## 4. Fidelity 基线

candidate 验收必须能从本 brainstorms 的 Decision 推导：
- 健康配置（`PROJECT_ROOT` 目录存在）→ 零写入、零输出（不扰动现有行为）。
- 失效配置 + `--project` 指向有效 freely 项目 → config 被修正，命令继续；审计记录含 from/to/reason。
- 失效配置 + 无可靠候选 → 保留原失败，但给出带正确路径的提示。
- 端到端：迁移后的项目跑 `doctor` / `live-status` 不再因 `PROJECT_ROOT` 退出。

## 5. 价值

仍相关且未被覆盖。当前 sandbox 100% 复现（`doctor` / `live-status` 均因该错误退出），是 dogfood 推进的实际阻塞点。不 dropped，不缩小 scope。
