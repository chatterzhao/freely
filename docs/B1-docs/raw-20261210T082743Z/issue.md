---
schema_version: '1'
local_id: raw-20261210T082743Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261210T082743Z-A
platform_ids:
  gitee:
    issue_id: IL1WJY
    url: https://gitee.com/zhaoquan/freely/issues/IL1WJY
    synced_at: ''
  github:
    issue_id: '5268'
    url: https://github.com/chatterzhao/freely/issues/5268
    synced_at: ''
primary_platform: gitee
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-10T08:27:44Z'
updated_at: '2026-12-11T18:00:28+08:00'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: open
promoted_children:
- I-20261210T082743Z-A
source_candidate: docs/B1-docs/raw-20261210T082743Z/candidates.md#C-20261210T082743Z-A
completed_at: '2026-12-11T18:10:00Z'
closeout_note: ''
severity: P1
---

# fix: requirements.txt 不在任何打包清单里，安装态 freely 无依赖声明（uvicorn 归属待复核）

## 复盘说明

本 issue 初版未检索项目设计记录即提交，现已按 `docs/B1-docs`、`docs/B2-docs`、git 历史与 HEAD `99444fe81` 复核后重写。

## 结论（复盘后）

**打包缺口 = valid-bug（成立）；「uvicorn 未声明」= 与项目自身记录冲突，需先复核再定。**

## 打包缺口（成立，且是本 issue 的主要价值）

- `grep requirements` 扫 `docs/system/workspace/package-allowlist.txt`、`install-lifecycle-allowlist.txt`、`release-build-allowlist.txt` —— **零命中**。
- `scripts/commands/check_python_deps.py:10` 读 `ROOT/"requirements.txt"`（`ROOT = parents[5]`），文件缺失时 `declared()` 返回 `[]` → `ok:false`。
- 因此安装态 freely 没有任何依赖清单，`freely check-python-deps` 报 `declared: []`。

## uvicorn 归属：与项目记录冲突，必须先复核

`docs/B1-docs/raw-20261208T152209Z/issue.md`（GH #5118，absorbed 为 `I-20261208T152209Z-A` / GH #5122）基于一次**干净 linux 实测**给出相反结论：

> 隐含依赖全部未声明：`a2a-sdk[http-server]`（**含 starlette、uvicorn**、protobuf、sse-starlette）+ `PyYAML`。经实测：依次补 `a2a-sdk[http-server]` + `PyYAML` 后 A2A 可正常起在 unix socket

本次 Windows 侧 `pip show a2a-sdk` 列出的 `Requires` 为 `culsans, google-api-core, googleapis-common-protos, httpx, json-rpc, packaging, protobuf, pydantic`（无 uvicorn），但 `Requires` 只列硬依赖，extra 带来的传递依赖不一定出现在其中。**在按「uvicorn 未声明」定级之前，必须先在干净环境用 `pip install 'a2a-sdk[http-server]'` 后 `python -c "import uvicorn"` 实测确认。**

## 仍然成立的确定事实

- `requirements.txt:1-4` 只声明 `a2a-sdk[http-server]` 与 `PyYAML`。
- `scripts/runtime/a2a/a2a_server.py:40` 无条件 `import uvicorn`；且 TCP listen mode（`:844`）同样需要它 —— 所以 uvicorn 不是 Unix-only 关注点。

## 修复方向

1. 把依赖清单纳入打包产物（或提供安装态可读的等价真源），让 `check-python-deps` 在安装态有意义。
2. 复核 `a2a-sdk[http-server]` 是否带 uvicorn；若不带则显式声明，若带则在 issue 中撤回该论断。

## 建议 severity

初版 P1 偏高。打包缺口本身不阻断运行（用户按 README 手动装即可），建议降为 P2；uvicorn 结论待复核后再定。

> **Freely 治理**：这是 raw issue `raw-20261210T082743Z`。实现前请用 `wt-create --raw-key 20261210T082743Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。
