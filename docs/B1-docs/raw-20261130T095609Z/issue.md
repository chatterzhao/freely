---
schema_version: '1'
local_id: raw-20261130T095609Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261130T095609Z-A
platform_ids:
  gitee:
    issue_id: IKZ2BK
    url: https://gitee.com/zhaoquan/freely/issues/IKZ2BK
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/utf8-text-io/raw-20261130T095609Z/issues/I-20261130T095609Z-A.md
last_synced_comment_at: {}
hash: ''
created_at: '2026-11-30T09:56:15Z'
updated_at: '2026-12-01T04:17:35Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children: []
source_candidate: ''
completed_at: '2026-11-30T15:23:58Z'
closeout_note: ''
severity: P1
---

# fix: enforce UTF-8 text I/O across all platforms

workflow_kind: fix



## fix: enforce UTF-8 text I/O across all platforms



| Field | Value |

|-------|-------|

| local_id | `raw-20261130T095609Z` |

| kind | `raw` |

| phase_state | `proposed` |

| canonical | `none` |

| created | 2026-11-30T09:56:15Z |

| updated | 2026-11-30T09:56:15Z |



---



> **Freely 治理**：这是 raw issue `raw-20261130T095609Z`。实现前请用 `wt-create --raw-key 20261130T095609Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。



## 根因



Freely 支持 Python 3.11+，但 Windows 上 Python 默认文本编码仍可能是 GBK。当前多个边界没有显式指定 UTF-8：



1. platform-adapter 的 subprocess 使用 text=True，却未传 encoding，按宿主 locale 解码 Gitee/GitHub 输出。

2. gitee-issue.py 使用 json.dump(..., ensure_ascii=False) 写 stdout，但 stdout 在 Windows 上是 GBK，遇到中文/emoji 会 UnicodeEncodeError。

3. bin/freely 与 bin/freely-package 没有在启动 Python 前设置 PYTHONUTF8/PYTHONIOENCODING，也没有统一配置 sys.stdout/sys.stderr。

4. 文件、issue 正文、raw 物化、日志和测试产物缺少统一的 UTF-8 读写契约。

5. 没有在 LC_ALL=C、PYTHONUTF8=0 等非 UTF-8 默认环境下运行三平台回归测试。



现场已证明：同一 Gitee raw 在默认 Windows 编码下搜索出现 UnicodeDecodeError、创建后输出 UnicodeEncodeError，本地 issue.md 正文乱码；设置 PYTHONUTF8=1 与 PYTHONIOENCODING=utf-8 后恢复。



## 影响



feedback、raw-issue-pull、issue-sync、评论、PR 描述、日志与 verification artifacts 都可能出现乱码或假失败；非 ASCII 内容无法可靠跨 GitHub/Gitee/macOS/Linux/Windows 流转。该问题与路径表示无关，应独立修复，不能依赖 Python 3.15 的未来默认行为。



## 复现



1. Windows 10 + Git Bash + Python 3.13，保持默认 locale/GBK。

2. Gitee 仓库存在包含中文与 emoji 的 issue。

3. 执行 platform-adapter search 或 gitee-issue.py list --per-page 100。

4. 观察 UnicodeDecodeError/UnicodeEncodeError，以及 raw-issue-pull 物化出的 issue.md 乱码。

5. 作为对照，仅设置 PYTHONUTF8=1 PYTHONIOENCODING=utf-8 后，同一链路恢复。



## 修复方案



1. 新增统一的 Python 文本 I/O helper：UTF-8 文件读写、UTF-8 subprocess、UTF-8 stdio 配置；机器数据使用 errors=strict，只有终端展示层允许 replace。

2. bin/freely、bin/freely-package 在启动 Python 前设置 PYTHONUTF8=1 与 PYTHONIOENCODING=utf-8；Python 内部仍对文件与 subprocess 显式指定 encoding=utf-8。

3. platform-adapter 的所有 subprocess 调用显式 UTF-8；gitee-issue.py 的 stdout/stderr 明确 UTF-8，JSON ensure_ascii=False 不再受 locale 影响。

4. 仓库文本、issue 正文、日志、测试产物统一 UTF-8 无 BOM；外部带 BOM 输入仅在边界用 utf-8-sig。

5. Git commit message 统一 UTF-8，文档说明 i18n.commitEncoding/i18n.logOutputEncoding；core.quotepath 仅作为显示优化。

6. 增加三平台编码矩阵测试，覆盖中文、emoji、组合字符，并在 Windows 设置 PYTHONUTF8=0、在 POSIX 设置 LC_ALL=C，证明不依赖默认 UTF-8 模式。

7. package allowlist 与安装态测试覆盖新 helper，确保安装后的 freely 与源码行为一致。



## 验收



- GitHub/Gitee issue 正文、评论、PR 描述包含中文与 emoji 时，三平台 round-trip 无乱码。

- platform-adapter 与 gitee-issue.py 在 Windows 默认 GBK 环境下无需手工设置环境变量即可正常工作。

- LC_ALL=C 与 PYTHONUTF8=0 的回归测试全部通过。

- 文件、JSON、日志、raw issue.md 均按 UTF-8 无 BOM 读写；坏字节在机器数据边界明确失败。

- 安装态 package 后重复同一编码链路，结果与源码一致。

- 现有 macOS/Linux/Windows 功能测试不回退。
