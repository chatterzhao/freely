# PRD: 平台能力角色在 shell 侧真实生效（根路径修正 + 平台名→git remote 名解析）

## Goal
让 shell 侧 `docs/system/workspace/scripts/runtime/platform-roles.sh` 的角色解析在真实多 remote 仓库下真正可用：修正根路径 off-by-one，并把 helper 返回的平台名解析为真实 git remote 名；intake 平台永不作 code remote；未配置 primary 的 legacy 语义逐字节不变。

## 实现方案
见 `issues/I-20261210T133154Z-A.md`。核心：
- `platform-roles.sh:13` 根路径 `../../../..` → `../../../../..`（4→5 级，定位到 `<project>/bin/toml2env`）。
- 新增 `_freely_platform_resolve_remote <project> <platform>`，镜像 `sync/platform-adapter.py:268-284 remote_name()`：遍历 `git remote`，platform 命中 remote 名或 `git remote get-url` URL（小写化）则返回该 remote；无命中时若恰有一个非 `all` remote 则回退，否则空。
- `freely_platform_primary` / `freely_platform_ci` 返回解析后的**真实 git remote 名**；`freely_platform_code_remotes` 角色模式只输出 primary 的真实 remote（intake 永不进入）。
- 消费者 `worktree/pr-merge-guarded`、`worktree/wt-close` 零改动即可正确 `git push` / `git rev-parse`。

## Dev-Loop Handoff
- 测试：`docs/system/workspace/scripts/tests/test-platform-capability-roles.py`
  - AT-014：配置 `PRIMARY=gitee` / `INTAKE=github` 时，真 source `platform-roles.sh`，断言 `freely_platform_primary` 解析出真实 gitee remote `origin`、`freely_platform_code_remotes` == `origin` 且不含 `github`。
  - AT-015：legacy（未配置 primary）回归——primary 空、code_remotes == 全部非 `all` remote、ci 空。
- 改动文件：`docs/system/workspace/scripts/runtime/platform-roles.sh`（唯一实现改动）+ 测试文件。
- shell 运行时用 `source` + 真调用 helper 的端到端断言，替代纯文本 grep 静态守卫（旧 AT-012/AT-013 只看文本，掩盖了运行时空值）。
