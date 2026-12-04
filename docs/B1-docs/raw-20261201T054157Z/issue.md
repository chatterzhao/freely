---
schema_version: '1'
local_id: raw-20261201T054157Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261201T054157Z-A
platform_ids:
  github:
    issue_id: '4785'
    url: https://github.com/chatterzhao/freely/issues/4785
    synced_at: ''
  gitee:
    issue_id: IKZ9QB
    url: https://gitee.com/zhaoquan/freely/issues/IKZ9QB
    synced_at: ''
primary_platform: github
canonical_issue_path: docs/B2-docs/platform/windows-test-lane/raw-20261201T054157Z/issues/I-20261201T054157Z-A.md
last_synced_comment_at:
  github: '2026-12-01T12:46:17Z'
  gitee: '2026-12-01T12:46:17Z'
hash: ''
created_at: '2026-12-01T05:41:59Z'
updated_at: '2026-12-01T12:46:48Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261201T054157Z-A
source_candidate: ''
completed_at: '2026-12-01T12:46:00Z'
closeout_note: ''
severity: P1
---

# fix: Windows 下 bin/test-all --ci 无法全绿，test-gate 证据不可得

workflow_kind: fix



## fix: Windows 下 bin/test-all --ci 无法全绿，test-gate 证据不可得



| Field | Value |

|-------|-------|

| local_id | `raw-20261201T054157Z` |

| kind | `raw` |

| phase_state | `proposed` |

| canonical | `none` |

| created | 2026-12-01T05:41:59Z |

| updated | 2026-12-01T05:53:12Z |



---



> **Freely 治理**：这是 raw issue `raw-20261201T054157Z`。实现前请用 `wt-create --raw-key 20261201T054157Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。



## 现象



Windows 10 + Git Bash（MSYS）上，develop 主树与 test-pre-merge 工位执行 `bin/test-all --ci` 大面积失败（69 个 CI_CORE 用例：37 ok / 32 failed），`freely test-gate run` 只能记录 TEST_STATUS=failed；wt-close 终态门禁因此拿不到机器证据。UTF-8 分支（raw-20261130T095609Z）当时以“对照 develop 基线 35=35、0 新增”人工放行，机器门禁并未真正通过。



## 根因



1. 测试把 Windows 反斜杠路径直接拼进 bash 命令：单引号内 `D:\...` 在 MSYS 下不可执行；双引号内反斜杠被吞成 `D:codemy-freely...`。

2. 部分测试直接 `subprocess.run([str(script), ...])` 执行 .sh/无扩展名 bash 脚本，Windows CreateProcess 报 WinError 193。

3. 父进程按 UTF-8 解码子进程输出，但 MSYS bash 子进程（受限 env，无 locale/UTF-8 变量）输出 GBK 字节，触发 UnicodeDecodeError 并把 stdout 置空。

4. `bin/test-all` 未启用仓库已有 UTF-8 入口约定（`runtime/utf8-env.sh`）；`run-utf8-regression.sh` 另有手写 export，形成第二 owner。

5. 测试自身平台缺陷：WinError 183（rename 到已存在目标）、WinError 32（子进程仍持有临时目录）、bash -c 引号不平衡、TOML 中以未转义反斜杠写 PROJECT_ROOT、`relative_to()` 产生 `docs\...` 与白名单 `/` 不匹配。

6. 产品级 POSIX 依赖：`freely_db_manager.py` 顶部无条件 `import fcntl`，Windows 无法导入（ModuleNotFoundError），db 守护与探针直接崩溃；`runtime/freely` 的 lifecycle trace 亦用 fcntl。既有断言 `test-concurrency-singletons.py:71` 以 `fcntl.flock` 文本为锚点，改造必须保留 POSIX 分支。



## 影响



Windows 是本项目当前主力开发环境。test-gate 永远 failed 意味着“合并前必须验证”的链路只能人工豁免或伪造证据，违反“gate 不得把环境失败翻译成通过”。任何在 Windows 上开发或打包 Freely 的用户都会遇到同一套失败；db-manager 的 fcntl 会让 Windows 用户启动守护时直接崩溃。



## 修复方案



1. `bin/test-all` 与 `run-utf8-regression.sh` 在首个 python3 前 source `runtime/utf8-env.sh`，收敛为单一 owner。

2. 新增测试支撑模块（路径规范化 drive→`/c/...`、一律 `bash <posix-path>` 执行、UTF-8+宽松解码），迁移失败用例并修测试自身平台缺陷（183/32/quoting/TOML/as_posix）。

3. 子进程捕获统一显式编码；断言不依赖 GBK 字节。

4. `freely_db_manager.py` 与 `runtime/freely` 的锁改为 POSIX `fcntl.flock` / Windows `msvcrt.locking`；两者都不可用时 fail-closed 抛错，不静默降级。

5. test-pre-merge 工位以 `freely test-gate run --worktree <station> --command "bin/test-all --ci"` 取得 rc=0 机器证据；WSL/Linux 复跑同一套件确认 POSIX 无回退。



## 验收



- Windows test-pre-merge：`bin/test-all --ci` rc=0，`verified subset: 69 tests` 且 SUMMARY 为 `69 ok, 0 failed, known-broken=598`（本机实测），CI_CORE 名单不变（不得删除用例）。

- 平台确实不支持的用例必须显式 SKIP 并给出原因，SKIP 清单写入 I-issue 证据文档；不得放宽断言。

- `freely test-gate run` 记录 TEST_STATUS=completed / TEST_EXIT_CODE=0，证据 sha256 绑定 test station HEAD。

- 修复前同一方法为 32 failed（证据留档）；WSL/Linux 同一套件 rc=0，产品行为不变。

### comment-20261201T124605Z
- source: system
- event: promote_finalized
- children: ["I-20261201T054157Z-A"]

拆解为以下任务:
1. [I-20261201T054157Z-A](will-be-updated)
