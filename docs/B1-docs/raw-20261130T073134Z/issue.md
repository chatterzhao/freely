---
schema_version: '1'
local_id: raw-20261130T073134Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261130T073134Z-A
platform_ids:
  gitee:
    issue_id: IKYZ5R
    url: https://gitee.com/zhaoquan/freely/issues/IKYZ5R
    synced_at: ''
  github:
    issue_id: '4797'
    url: https://github.com/chatterzhao/freely/issues/4797
    synced_at: '2026-12-01T08:08:39Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/issues/I-20261130T073134Z-A.md
last_synced_comment_at:
  gitee: '2026-12-01T07:52:22Z'
  github: '2026-12-01T08:11:49Z'
hash: ''
created_at: '2026-11-30T07:31:35Z'
updated_at: '2026-12-01T08:15:36Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261130T073134Z-A
source_candidate: ''
completed_at: '2026-12-01T07:52:12Z'
closeout_note: ''
severity: P1
---
# fix: Windows Git Bash fresh-clone bootstrap fails

workflow_kind: fix

## fix: Windows Git Bash fresh-clone bootstrap fails

| Field | Value |
|-------|-------|
| local_id | `raw-20261130T073134Z` |
| kind | `raw` |
| phase_state | `absorbed` |
| canonical | `docs/B2-docs/command-wrapper/install-command-parity/raw-20261130T073134Z/issues/I-20261130T073134Z-A.md` |
| created | 2026-11-30T07:31:35Z |
| updated | 2026-12-01T07:57:53Z |

---

> **Freely 治理**：这是 raw issue `raw-20261130T073134Z`。实现前请用 `wt-create --raw-key 20261130T073134Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 根因

在 Windows 10 + Git Bash 5.2 + Python 3.13 的全新克隆中，Freely 的标准初始化链路存在多个相互阻断的缺陷：

1. freely init 在创建 .freely/config.toml 前没有创建 .freely 目录，直接报 cp: No such file or directory。
2. 未初始化仓库执行 freely doctor 且不传 --project 时，resolve_project_or_fail 在 set -u 下读取未赋值的 candidate，报 candidate: unbound variable。
3. init 将 PROJECT_ROOT 写成 D:/code/my-freely/freely，但 load_config 只接受以 / 开头的路径，随后报 PROJECT_ROOT must be an absolute path in config。
4. init 生成的 skip_ibm_gate.allowed_paths 被序列化为字符串，config_schema 报告 expected list[str], got str。
5. freely-package --version auto --activate 将 Python 生成的 Windows 绝对路径直接交给 Bash 路径守卫，误报 output outside C:\Users\...\versions，无法完成安装激活。
6. README 未声明 PyYAML，feedback 构造 raw metadata 时直接 ModuleNotFoundError: No module named yaml，doctor/init 也没有依赖预检。
7. Windows 默认 GBK 使 Gitee 子进程输出解码失败，raw 正文出现乱码；PYTHONUTF8=1 与 PYTHONIOENCODING=utf-8 可恢复。
8. 新工位 sync-tooling 静默失败后缺少 .freely/config.toml；test seed 又要求 agent-table 与符号链接，未启用 Developer Mode 时 wt-create 无法完成。

## 影响

新 Windows 用户按 README 快速开始无法完成 init、doctor、安装和后续自治开发；必须手工创建目录、修改配置、安装未声明依赖、启用系统开发模式或设置环境变量，违背 Freely 的规范化狗粮开发要求。

## 复现

在 D:/code/my-freely/freely 全新克隆且不存在 .freely 时：

- freely doctor --project /d/code/my-freely/freely → candidate: unbound variable（不传 project 时）
- freely init --project /d/code/my-freely/freely --intent /d/code/my-freely/freely/docs/PROJECT_INTENT.md --constitution /d/code/my-freely/freely/docs/CONSTITUTION.md → cp: cannot create regular file .../.freely/config.toml: No such file or directory
- 手工创建 .freely 后重跑 init → 平台配置门禁；配置 github 后 doctor → PROJECT_ROOT must be an absolute path in config，同时 config_schema INVALID。
- freely-package --version auto --activate --bin C:/Users/chatterzhao/bin/freely → output outside C:\Users\chatterzhao\.freely/versions: /20261130T0333Z-nightly
- 未安装 PyYAML 时 freely feedback → ModuleNotFoundError: No module named yaml。
- 未设置 Python UTF-8 模式时 Gitee raw 搜索/创建输出出现 UnicodeDecodeError 或 UnicodeEncodeError。
- 未启用 Windows Developer Mode 时 worktree seed 创建 agent-table 符号链接报 WinError 1314。

## 修复方案

在 Bash/Python 边界建立统一的 Windows/Git Bash 路径与编码约定；init 先创建状态目录并正确初始化局部变量；配置写入保留 TOML 类型；package 的 HOME、OUTPUT、BIN_LINK 在同一路径表示体系中比较；声明并预检 PyYAML 等运行依赖；为 Windows 输出强制 UTF-8；sync-tooling 失败必须显式告警；worktree seed 在 Windows 无符号链接权限时给出可执行修复指引或使用安全回退。补充 fresh-clone Windows 端到端测试，覆盖 init、doctor、feedback、wt-create 和 package activate，确保 macOS/Linux 行为不回退。

## 验收

- 全新 Windows 克隆无需手工建目录或改配置即可完成 init 与 doctor。
- PROJECT_ROOT 同时满足 Bash 绝对路径校验和 Python/Windows 文件访问。
- config_schema 对 init 产物为 VALID，allowed_paths 保持 list[str]。
- freely-package 在 Windows Git Bash 下正确激活到 PATH 中的 freely，且 install-state-check 为 ok。
- 缺少 PyYAML 时 doctor/init 给出可执行的依赖修复指引；依赖齐全时 feedback 可创建 raw issue。
- Windows 下 Gitee/平台适配器统一按 UTF-8 编解码，raw 正文与搜索无乱码。
- wt-create 在 Windows 下能完成 dev/test seed；缺少 symlink 权限时错误信息明确指向 Developer Mode 或安全回退。
- 现有 macOS/Linux 初始化、配置、编码和打包测试全部通过。

### comment-20261201T075217Z
- source: system
- event: promote_finalized
- children: ["I-20261130T073134Z-A"]

拆解为以下任务:
1. [I-20261130T073134Z-A](will-be-updated)
