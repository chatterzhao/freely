---
local_id: raw-20261208T163522Z
kind: raw
phase_state: absorbed
platform_ids:
  gitee:
    issue_id: IL05A4
    url: https://gitee.com/zhaoquan/freely/issues/IL05A4
    synced_at: ''
  github:
    issue_id: '5163'
    url: https://github.com/chatterzhao/freely/issues/5163
    synced_at: '2026-12-08T16:36:23Z'
primary_platform: gitee
canonical_issue_path: docs/B2-docs/platform/auth-discovery/raw-20261208T163522Z/issues/I-20261208T163522Z-A.md
last_synced_comment_at:
  github: '2026-12-08T16:37:58Z'
hash: ''
created_at: '2026-12-03T18:10:29+08:00'
updated_at: '2026-12-08T16:37:58Z'
intake_id: ''
author: platform
channel: gitee
session_refs: []
platform_state: closed
---

# feat: [平台权限] 多平台授权自动化：token/OAuth 双凭据自动探测 + 多平台并行

## 背景（现状核实）

freely 目前对 Gitee/GitHub 的对接是「手工 access token + 各平台各自为政」，缺统一授权抽象：

- `docs/system/workspace/scripts/runtime/gitee-issue.py` 的 `access_token()` 只读 `GITEE_ACCESS_TOKEN`/`GITEE_TOKEN`（env 或 credentials 文件），无 keyring/OAuth/多来源发现。
- `docs/system/workspace/scripts/sync/github_credential.py` 已有「候选探测（env → credentials.env → gh keyring）+ 只报来源不打印 token」，但仅限 GitHub。
- `platform-adapter.py` 已是 Handler 注册表（`register(GitHubHandler())`/`register(GiteeHandler())`），`configured_platforms()` 读 `FREELY_REPO_PLATFORMS` 并让 `create_issue/close_issue/...` 遍历所有平台——**多平台并行写骨架已存在**，但各 Handler 各自取凭据、无「分平台凭据就绪校验」。
- `freely init` 对平台只做 SSH 连通性检查（见 #IL03O7、#IL037W），**不检查 token**，也无「如何创建/安全填写 token」的引导。
- `templates/config.toml.example`  的 `FREELY_REPO_PLATFORMS` 配置注释应该提示可配置的平台，就是代码已经支持的平台，并且提示配置多个平台会保证 issue 等多个平台强一致，会影响性能，建议最多两个。
- 无 `freely auth` 命令**，当新增或者修改平台后，想通过 oauth 授权时无法做到。

用户痛点：手工建 access token 重；不知道要哪些 scope，怕权限多，也怕权限少；headless（无浏览器）机器无引导；多平台凭据分散难维护。

## 目标

1. **多平台授权自动化**：支持 gitee/github（未来扩展 gitcode/gitlab），一套流程、多平台并行。
2. **双凭据方式**：
   - A. 手工 access token：放到「指定位置」即可被自动发现，可以是环境变量文件如 macos 的 .zshrc，或者项目根目录下的 .env，注意禁止git 跟踪 .env；
   - B. OAuth 浏览器授权：`freely auth <平台>`，如 `freely auth gitee`。
3. **自动判断**：哪种凭据可用就用哪种（探测 → 首个可用即用 → 记录来源）。
4. **多平台并行**：配置多个平台时，issue/PR/评论/push 同时写所有平台，且**分平台校验凭据与同步**，某平台不可用不连累其它。
5. **免重复授权**：token 按 (平台, 账号) 存 OS keychain，项目只记账号；新项目 init 若账号有权限则直接复用。
6. 用户**不需要勾选 scope**：scope 由 OAuth App 固定，用户只点一次「同意」。

## 方案

### 方式 A — 手工 access token（指定位置，任一处即可被发现）
- github：`GH_TOKEN`/`GITHUB_TOKEN`，或 `gh auth login` 写入的 keyring / `~/.config/gh/hosts.yml`
- gitee：`GITEE_ACCESS_TOKEN`/`GITEE_TOKEN`（也可写入 credentials env 文件）
- gitcode：`GITCODE_TOKEN`
- 探测后做只读 API + scope 校验，权限不足给出明确提示。

### 方式 B — OAuth 浏览器授权（`freely auth`）
- `freely auth gitee | github | gitcode`
- 有浏览器：本地回环 `127.0.0.1` 拉起浏览器（RFC 8252）
- 无浏览器/headless：device flow，手机或另一台设备打开 URL 输入短码授权（RFC 8628）——**headless linux 的标准解法**
- 成功后 token 存入 OS keychain，本项目自动绑定账号
- 前置：各平台需注册 OAuth App（public client 用 PKCE）；GitHub 需在 OAuth App 开启 device flow；**Gitee 是否支持 device flow 待核实**

### 统一抽象：CredentialProvider
- 接口：`resolve(platform) / probe(platform) / store() / clear()`
- 实现：`TokenProvider`（泛化现有 github_credential 候选探测到全平台）、`OAuthProvider`
- 解析顺序：host/keychain → 已存 token → 发现的 token → OAuth；首个可用即用，打印来源；全不可用才提示 `freely auth` 或手工 token。

### 多平台并行
- 保留 `platform-adapter.py` 注册表；补齐「每个平台单独凭据校验 + 状态」，某平台不可用标记跳过（不静默失败）。
- `register(GitCodeHandler())` / `GitLabHandler()` 位置已预留，按需接入。

## 影响面 / 重构点

| 文件 | 现状 | 改动 |
|---|---|---|
| `sync/github_credential.py` | GitHub 候选探测 | 泛化为跨平台 `CredentialProvider`（TokenProvider） |
| 新增 `OAuthProvider` | 无 | loopback + device flow，存 keychain |
| `runtime/gitee-issue.py` | 只读 env/文件 token | 改调共享 `CredentialProvider.resolve("gitee")` |
| `sync/platform-adapter.py` | Handler 各自取凭据 | Handler 统一取「已鉴权客户端」+ 增凭据就绪状态 |
| `runtime/freely` | 无 auth 命令 | 新增 `cmd_auth`：`freely auth <p> [--token|--headless|status|logout|whoami]` |
| `freely init` / `freely_config.py` | 只做 SSH 检查 | 逐平台 probe，缺凭据则引导/触发 auth（非交互 fail-fast） |
| `contracts/config/schema.yaml` | 仅 FREELY_REPO_PLATFORMS | 增 auth 相关字段 |
| `templates/config.toml.example` | 平台段注释简陋 | 补多平台+授权注释（见下） |
| `.env.example` | token 位置未登记 | 文档化各平台 token 位置 |
| tests | — | CredentialProvider 解析顺序 + auth 流程测试 |

## templates/config.toml.example「仓库平台」段（拟）

```toml
# 支持平台: gitee / github（已支持）；gitcode / gitlab（预留 register() 位置）
# 可配置一个或多个（逗号分隔）:
#   FREELY_REPO_PLATFORMS = "github"          # 单平台
#   FREELY_REPO_PLATFORMS = "github,gitee"    # 多平台并行
# 多平台: issue/评论/关闭/PR 同时写所有平台；frontmatter.platform_ids.{github,gitee} 分别记 id/url；
#         每个平台单独校验凭据，某平台不可用标记跳过，不连累其它；scan 取并集。
# 授权（自动探测，哪种可用用哪种）:
#   A 手工 token: GH_TOKEN/GITHUB_TOKEN/gh keyring; GITEE_ACCESS_TOKEN/GITEE_TOKEN; GITCODE_TOKEN
#   B OAuth: freely auth gitee|github|gitcode（有浏览器 loopback；headless device flow；token 存 keychain）
FREELY_REPO_PLATFORMS = ""
```

## 验收标准

- [ ] `freely init` 填平台后能探测 token/OAuth 并给出每平台明确状态；
- [ ] 手工 token 与 OAuth 二选一即可用，且自动选择「哪种可用用哪种」；
- [ ] 多平台配置时 issue 同时写入各平台，某平台凭据不可用不影响其它；
- [ ] headless 无浏览器可走 device flow 完成授权；
- [ ] token 不落明文、不进 git，存 OS keychain。

## 环境 / 关联

- 环境：linux/arm64
- 关联：#IL03O7、#IL037W（init 平台检查）、#IL02KN（能力面文档）

## 备注

- 按「吃自己狗粮」，本 issue 期望由 freely 自身 SDD/TDD 流程落地，不做外部直接改码。
- 分阶段建议：先做「手工 token 统一抽象 + 多平台分平台校验」（不依赖 OAuth，可立即跑通），再做 OAuth/`freely auth`（含 device flow）。

### comment-platform-1
- source: platform
- event: mirrored

收养为 raw-20261208T163522Z，已进入 B1 生命周期：docs/B1-docs/raw-20261208T163522Z/issue.md


#### resolution-20261208T171500Z
- status: adopted
- reason: 平台收养镜像评论，仅记录 raw-key 铸造与 B1 归属；无待决内容。
- resolved_by: codebuddy
