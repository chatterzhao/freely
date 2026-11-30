# PRD: 跨平台 UTF-8 文本 I/O 契约

## Goal

Freely 的文本边界（文件、JSON、subprocess、stdio、日志、issue/PR 正文）在任何平台默认 locale 下都按 UTF-8 工作，
机器数据遇坏字节严格失败，终端展示层才降级；用户不需要手工设置 `PYTHONUTF8`/`PYTHONIOENCODING`。

## Why Now

Windows 默认 GBK 已让 `freely feedback` 在 Gitee 创建时失败，`freely package` 的 seed parity 读取 manifest 抛
`'gbk' codec can't decode byte 0x94`，直接阻断 Windows bootstrap 分支（raw-20261130T073134Z）的验收。
PEP 686 要到 Python 3.15 才默认 UTF-8，Freely 支持 3.11+，不能等待。

## Product Surface

- 新模块 `docs/system/workspace/scripts/runtime/utf8_text_io.py`
- 新入口环境片段 `docs/system/workspace/scripts/runtime/utf8-env.sh`
- P0：`sync/platform-adapter.py`、`runtime/gitee-issue.py`、`sync/issue_create_contract.py`、`worktree/pr_body.py`、runtime `freely` 的 raw/comment/scan、`bin/issue-sync.d/`
- P1：worktree 与 runtime 的文本 subprocess/decode 调用方，含 `worktree/worktree_seed.py`
- 入口：`bin/freely`、`bin/freely-package`、`bin/issue-sync`、`bin/gitee-issue`、`raw-issue-pull`、`pr-create-guarded`
- 测试：hostile-locale 矩阵与 round-trip

## Non-Goals

- 不改路径表示、config schema、worktree seed 语义、package containment（raw-20261130T073134Z）。
- 不自动修改任何 git config；提交信息编码只写文档建议。
- 不放宽机器数据错误处理（禁止用 replace 掩盖坏数据）。

## Non-Negotiables

- 机器数据 strict；replace 仅限终端展示。
- UTF-8 无 BOM；外部 BOM 只在边界用 `utf-8-sig` 处理。
- 单一 helper，不新增第二套编码策略。
- `main/develop` 不直接写入。
- 敏感令牌不进入日志或证据文件。

## Context Pack

- B1：`docs/B1-docs/raw-20261130T095609Z/brainstorms.md`
- RED 证据：`docs/B1-docs/raw-20261130T095609Z/evidence/windows-gbk-repro.log`（stdout gbk + subprocess 乱码）
- 现场：`freely feedback` Gitee 失败；`package-seed-parity` 经 `worktree_seed.load` 读 manifest 抛 GBK 解码错误
- 上游依赖：无；本 issue 是 `raw-20261130T073134Z` 的依赖

## Decomposition Tree

1. helper 与 hostile-locale 单测
2. 入口 shell 环境与 stdio 配置
3. P0 机器数据边界迁移
4. P1 调用方与 worktree_seed
5. 三平台矩阵、文档与回归

## Prototype Path

先写 hostile-locale 测试并跑出 RED（当前 GBK 行为），再落地 helper 与入口环境，逐文件替换后按层跑 GREEN。

## Eval Plan

- **Unit**：helper 的 strict/replace、BOM、JSON、subprocess 编码；空环境 `PYTHONUTF8=0`。
- **Integration**：issue 创建/拉取/同步、comment、PR body、raw 物化在 `PYTHONUTF8=0` 下 round-trip。
- **End-to-End**：`freely feedback` 中文/emoji 全链路；`freely package` seed parity。
- **Real-Environment**：Windows 默认环境复跑；POSIX `LC_ALL=C` 由 CI/macOS 执行。
- **Failure signal**：UnicodeDecodeError/EncodeError、替换字符写入机器数据、BOM 出现、用户需手工设环境变量。
- **Failure handling**：回到本工位修复；不得用 replace 掩盖；不得绕过测试矩阵。

## Execution Slices

- B1：`utf8_text_io.py` + 单测
- B2：`utf8-env.sh` + 入口 source
- B3：P0 模块迁移
- B4：P1 模块与 `worktree_seed.py`
- B5：三平台矩阵、文档、回归
- B6：test-pre-merge → guarded PR/review/merge/wt-close

## Revisit Triggers

- Python 3.15 默认行为变化。
- 平台 API 返回非 UTF-8 字节。
- 新增 Python-facing 入口未 source 环境片段。
- Windows 控制台策略变化（UTF-8 code page / WT）。

## Dev-Loop Handoff

先执行 pre-tests 的 RED；只改本 issue 拥有的边界。完成后在 test-pre-merge 收集 GREEN，
再走 guarded PR/review/merge/wt-close；`raw-20261130T073134Z` 将消费本结果并 restack。
