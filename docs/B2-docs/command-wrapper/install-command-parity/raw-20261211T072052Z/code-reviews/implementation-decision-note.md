# Review: I-20261211T072052Z-A

- issue_id: `I-20261211T072052Z-A`

## Implementation Decision Note

- decision: `在 package-runtime-file-parity 的 _runtime_text 中过滤 # 整行注释，而不是把 doc-only 文件加入 allowlist 或删除注释。`
- why_this: `checker 自身声明只检查 runtime code 引用，commands.md 经 raw-20261106T100938Z 评审明确不随包发布；把注释当引用与既有评审冲突，且治标不治本。`
- alternatives_considered: `加入 allowlist（违背评审、扩大包体，否）；删注释（治标，下次复发，否）；过滤整行注释（采纳）。`
- boundary_non_goals: `不改 package-allowlist.txt；不删除任何既有引用；不削弱对非注释真实引用的 fail-closed 检测。`
- residual_risk: `内联注释中的路径仍可能被匹配；本轮未发现此类真实引用，后续如出现可按同一原则扩展过滤。`
