---
schema_version: '1'
local_id: raw-20261204T115207Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261204T115207Z-A
platform_ids:
  github:
    issue_id: '4831'
    url: https://github.com/chatterzhao/freely/issues/4831
    synced_at: ''
  gitee:
    issue_id: IL0GRS
    url: https://gitee.com/zhaoquan/freely/issues/IL0GRS
    synced_at: '2026-12-08T11:42:23Z'
primary_platform: github
canonical_issue_path: ''
last_synced_comment_at: {}
hash: ''
created_at: '2026-12-04T11:52:08Z'
updated_at: '2026-12-08T11:51:08Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261204T115207Z-A
source_candidate: ''
completed_at: '2026-12-08T11:45:00Z'
closeout_note: ''
severity: P1
---

# fix: promote-finalize 在 GBK 控制台把非 UTF-8 字节写入 issue.md

## fix: promote-finalize 在 GBK 控制台把非 UTF-8 字节写入 issue.md

| Field | Value |
|-------|-------|
| local_id | `raw-20261204T115207Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-04T11:52:08Z |
| updated | 2026-12-04T11:52:08Z |

---

> **Freely 治理**：这是 raw issue `raw-20261204T115207Z`。实现前请用 `wt-create --raw-key 20261204T115207Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

`python3 docs/system/workspace/scripts/tests/test-command-lifecycle-raw-metadata.py` 在 Windows 非 UTF-8 控制台（本机 `sys.stdout.encoding == gbk`）下**稳定失败**：

```
AssertionError: 1 != 0 : [issue-sync] promote: raw-20260721T223133Z → I-20260721T223133Z-A
[issue-sync] promote complete: ... (raw stays open until all children promoted)
```

`develop`（0db0c5395）与本分支同样失败；加 `PYTHONIOENCODING=utf-8` 后 25/25 通过，不加则 2/2 失败——是确定性编码依赖，不是随机 flake。

## 根因

`bin/issue-sync.d/cmd-promote-finalize.sh:21-28` 用 `python3 -c` 生成中文收口评论：

```bash
children_text=$(python3 -c "
...
lines = ['拆解为以下任务:']
...
print('\n'.join(lines))
" 2>/dev/null || echo "Promoted to: $promoted_json")
```

`python3` 按**进程默认 stdout 编码**输出，GBK 控制台下产出的是 GBK 字节。随后 `:40-48` 用 `cat >> "$raw_file" <<COMMENT` 把 `$children_text` 原样追加进 `issue.md`——而该文档是 strict UTF-8 契约文档。文件因此变成非法 UTF-8。

后续 `:56` 的 `_fm_get "$raw_file" last_synced_comment_at` 走 `frontmatter_contract_cli.py get`（UTF-8 读）直接 `UnicodeDecodeError`，但 `_fm_get` 把失败吞掉（`|| true`），返回空串；`:63` 的 `cmd_close` 里 `[[ "$(_fm_get ... phase_state)" == "absorbed" ]]` 于是拿到空串判假，`set -e` 退出 1。

实测证据（`set -x` 轨迹）：

```
++ _fm_get '.../issue.md' phase_state
++ python3 '.../frontmatter_contract_cli.py' get --file '.../issue.md' --key phase_state
++ true
+ [[ '' == \a\b\s\o\r\b\e\d ]]
```

且 `raw_metadata_contract.read_issue()` 随后报 `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xb2 in position 816`。

## 影响

1. **测试假红**：`test-command-lifecycle-raw-metadata.py` 在任何非 UTF-8 控制台必然失败，掩盖真实回归，也让 `bin/test-all --ci` 结果不可信。
2. **生产数据损坏**：真实 `issue-sync promote-finalize` 同样走这条路径，会把中文评论以 GBK 字节写进真实 raw `issue.md`，破坏 strict UTF-8 frontmatter 文档；之后所有 UTF-8 读取方（`meta check`、`raw-reconciliation-gate`、对账）都会解码失败。
3. **静默失败**：`2>/dev/null || echo ...` 与 `_fm_get` 的 `|| true` 双重吞错，使「文档已损坏」与「状态读取失败」都表现为空值，平台关闭被跳过而无人察觉。

## 修复方案

1. `cmd-promote-finalize.sh` 生成 `children_text` 时显式钉住编码：`PYTHONIOENCODING=utf-8 python3 -c ...`，或改为 `python3 -c "import sys; sys.stdout.reconfigure(encoding='utf-8')"`；更稳妥的是直接用 UTF-8 安全的方式产出（如 `printf` 纯 ASCII，或让 python 写文件而非 stdout 管道）。
2. 追加评论的写入路径统一走 `frontmatter_contract_cli.py`/契约写入口，禁止 `cat >>` 直接拼字节。
3. `_fm_get` 不得静默吞掉解码失败：区分「键不存在」与「文档无法解码」，后者必须非零退出并报出文件路径。
4. 测试侧在 `subprocess.run` 的 `env` 显式设置 `PYTHONIOENCODING=utf-8`，并在断言信息里保留 stderr，避免再次出现「无 stderr 的 rc=1」黑盒。
5. 回归测试：构造 GBK 控制台环境（`PYTHONIOENCODING=gbk`）跑 promote-finalize，断言 `issue.md` 仍为合法 UTF-8 且 `phase_state=absorbed`。

## 复现

```bash
# 失败（默认 GBK 控制台）
python3 docs/system/workspace/scripts/tests/test-command-lifecycle-raw-metadata.py

# 通过
PYTHONIOENCODING=utf-8 python3 docs/system/workspace/scripts/tests/test-command-lifecycle-raw-metadata.py
```
