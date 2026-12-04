# Brainstorms — raw-20261202T130058Z

## 0. 设计意图审计（先于方案）

- 外部锚点（原文）: 平台 issue #4812 / IKZW6E 正文「fallback 必须是运行时自动探测可用凭据/通道并降级到成功，调用方无感；不同用户 token 配置位置不同，弱令牌会静默压过有权限令牌」；`docs/system/workspace/scripts/runtime/freely_user_env.py:28-45` 已承认多凭据位置（env / credentials.env / keyring）；060341Z 收口实证 `gh` 默认 keyring 细粒度 PAT 对 GraphQL `createPullRequest` 与 REST `POST /pulls` 均 403，而 `%APPDATA%\Freely\credentials.env` 的 `GITHUB_ACCESS_TOKEN` 可写。
- 判定：实现不完整——已有配置 token，但写路径不做候选探测，弱令牌遮蔽强令牌；且 GraphQL 403 直接抛给调用方。
- 冲突：无。不删断言、不改 CI_CORE、不放宽门禁；只增加写路径的候选与通道。
- 影响面：新增一个 `github_credential` 模块；`platform-adapter.py` 的 GitHub 写方法改走该模块；Gitee 语义不变。

## 根因

凭据散落在 GH_TOKEN/GITHUB_TOKEN 环境变量、`credentials.env`、keyring 三处。`gh` 只按自身优先级选一个（env 或 keyring），不比较能力；弱 token 静默压过强 token，写操作 403 后调用方收到 PARTIAL，必须人工换工位补副本，fallback 并非无感。

## 方案

- A（采用）：新增 `github_credential.write()`，按 env → credentials.env → keyring 顺序探测候选，对每个候选先 GraphQL、权限/超时失败自动降级 REST；首个成功返回并附 `credential_source`/`strategy` 回执；全失败时逐候选逐通道列诊断，区分 permission 与 missing。
- B（否决）：只把 `GITHUB_ACCESS_TOKEN` 钉成 `GH_TOKEN`（093053Z 做法）——单一来源，无法处理用户把强 token 放在 env 或 keyring 的场景，仍不满足「自动探测可用凭据」。
- C（否决）：让调用方捕获 403 后手工重试——违反无感要求。

## 决策

采用 A；GitHub 全部写方法（issue create/update/close/comment、PR create/edit/merge/close）统一走该模块，Gitee 保持原语义；诊断只记录来源标签，绝不记录 token 值。
