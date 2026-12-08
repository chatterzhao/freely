---
schema_version: '1'
local_id: raw-20261204T115635Z
kind: raw
phase_state: absorbed
absorbed_into: I-20261204T115635Z-A
platform_ids:
  gitee:
    issue_id: IL0GSM
    url: https://gitee.com/zhaoquan/freely/issues/IL0GSM
    synced_at: ''
  github:
    issue_id: '4832'
    url: https://github.com/chatterzhao/freely/issues/4832
    synced_at: ''
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/deploy-skills-msys-path/raw-20261204T115635Z/issues/I-20261204T115635Z-A.md
last_synced_comment_at:
  github: '2026-12-08T05:23:23Z'
  gitee: '2026-12-08T05:03:55Z'
hash: ''
created_at: '2026-12-04T11:56:36Z'
updated_at: '2026-12-08T05:23:23Z'
intake_id: ''
author: platform
channel: github
session_refs: []
platform_state: closed
promoted_children:
- I-20261204T115635Z-A
source_candidate: docs/B1-docs/raw-20261204T115635Z/candidates.md#C-20261204T115635Z-A
completed_at: '2026-12-08T05:10:00Z'
closeout_note: ''
severity: P1
---

# fix: deploy-skills 在 Windows 把 MSYS 路径传给原生 python3，33 个 skill 全部部署失败

## fix: deploy-skills 在 Windows 把 MSYS 路径传给原生 python3，33 个 skill 全部部署失败

| Field | Value |
|-------|-------|
| local_id | `raw-20261204T115635Z` |
| kind | `raw` |
| phase_state | `proposed` |
| canonical | `none` |
| created | 2026-12-04T11:56:36Z |
| updated | 2026-12-04T11:56:36Z |

---

> **Freely 治理**：这是 raw issue `raw-20261204T115635Z`。实现前请用 `wt-create --raw-key 20261204T115635Z` 创建专属工位，确保代码修改在包含此 raw-key 的分支上进行。

## 现象

在 Windows（Git Bash / MSYS）下执行 `bash bin/deploy-skills`（或 `freely deploy-skills`），**全部 33 个 skill 部署失败**：

```
SKIP /d/code/my-freely/freely/docs/system/workspace/skills/freely-worktree-maintenance-governance/: invalid frontmatter YAML
  deployed=0  updated=0  skipped=0  failed=33
```

`develop`（0db0c5395）与任意分支同样失败，与本次改动无关（SKILL.md 正文改动不涉及 frontmatter）。

## 根因

`docs/system/workspace/scripts/skills/deploy-skills:140-146` 的 frontmatter 校验把 **MSYS 风格绝对路径**直接拼进 `python3 -c` 的字符串字面量：

```bash
if ! python3 -c "
import sys, yaml, re
text = open('$skill_md', encoding='utf-8').read()
...
" 2>/dev/null; then
  echo "SKIP ${skill_dir}: invalid frontmatter YAML" >&2
```

`$skill_md` 来自 shell 的 `SRC` 变量，是 `/d/code/my-freely/...` 形式。而本机 `python3` 是**原生 Windows Python**（`D:\Scoop_Installed_App\...\python.exe`），它把 `/d/code/...` 解析为当前盘符下的 `\d\code\...`，文件不存在：

```
FileNotFoundError: [Errno 2] No such file or directory: '/d/code/my-freely/freely/docs/system/workspace/skills/freely-doc-B2_IBM-execution/SKILL.md'
```

`2>/dev/null` 吞掉了真实异常，失败被统一伪装成 `invalid frontmatter YAML`——与 frontmatter 本身毫无关系（用相对路径手工执行同一段 python 是 `OK`）。

## 影响

1. **skill 部署能力在 Windows 上完全失效**：`AGENTS.md` 要求「修改任何 skill 后必须立即执行 `freely deploy-skills`」，但该命令在 MSYS 下永远 `deployed=0 failed=33`，改动不会生效，且命令**返回成功假象**（无明显非零退出）。
2. **误导性诊断**：真实原因是路径不可解析，却报 `invalid frontmatter YAML`，会让人去改 33 个 SKILL.md 的 frontmatter，方向完全错误。
3. **静默吞错**：`2>/dev/null` 掩盖 `FileNotFoundError`，任何同类「路径/编码/权限」问题都会退化成同一句话。

## 修复方案

1. 传给 python 的路径必须先归一为原生形式：使用 `cygpath -w`（MSYS）或改用 `python3 - "$skill_md" <<'PY'` 通过 `sys.argv[1]` 传参，避免字符串拼接与路径风格双重问题。
2. 不要用 `2>/dev/null` 吞掉异常：区分「frontmatter 非法」与「文件不可读」，后者输出真实异常类型与路径。
3. 退出码语义修正：存在 `failed > 0` 时应非零退出，避免「全部失败却看起来成功」。
4. 回归测试：在 MSYS 环境下断言 `deploy-skills` 至少成功部署一个 skill，并断言错误信息不把 `FileNotFoundError` 报成 `invalid frontmatter YAML`。

## 复现

```bash
bash bin/deploy-skills            # failed=33
python3 -c "open('/d/code/my-freely/freely/docs/system/workspace/skills/freely-doc-B2_IBM-execution/SKILL.md')"   # FileNotFoundError
```

### comment-platform-1
- source: platform
- event: mirrored

## 补充证据（2026-12-05，MSYS 大环境同族现象）

`test-contract-single-source.py` 在 develop `ed067448f` 上 11 ok / 2 failed：

- `registry present: registry tools are read (cline detected)` FAIL
- `explicit --tools still works` FAIL

最小复现：`bash bin/deploy-skills --dry-run` 在注入超长环境变量（本会话 `CODEBUDDY_MCP_CONFIG` 约 15KB）时输出 `xargs: environment is too large for exec` 并 rc=1；去掉该变量后 13 ok / 0 failed。这与 raw-20261205T094556Z 的 `find -exec +` 是同一类 MSYS 批量 exec 限制，但发生在 deploy-skills，归属本 raw。修复时建议避免大环境依赖的 `xargs` 批量调用，并让错误可见，不放宽测试断言。


### comment-20261208T050355Z
- source: system
- event: promote_finalized
- children: ["I-20261204T115635Z-A"]

拆解为以下任务:
1. [I-20261204T115635Z-A](will-be-updated)

#### resolution-20261208T052300Z
- status: adopted
- reason: 平台补充证据（MSYS 大环境 xargs 失败）已纳入本 lane 修复——去掉 xargs 批量调用、argv 传路径、错误可见、失败非零退出；不放宽测试断言。
- resolved_by: codebuddy
