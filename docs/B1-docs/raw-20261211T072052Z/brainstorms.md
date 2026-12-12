# Brainstorms: raw-20261211T072052Z

## 0. 设计意图审计（先于方案）

- 外部锚点：`docs/system/workspace/package-allowlist.txt` 原文「3 个纯文档/测试资料（commands.md / ...）经评审不随包发布，见 raw-20261106T100938Z」；`test-package-runtime-allowlist-parity` 断言 `commands.md` 是 doc-only 且不在 allowlist；`package-runtime-file-parity.py` 文档头声明「Runtime code directories only. Tests and B1/B2 governance docs are NOT runtime consumers」。
- 判定：**实现 bug**——checker 的 `_runtime_text` 把整文件文本（含注释）当运行时引用，与自身声明的「referenced by a literal path in runtime code」矛盾。
- 冲突：与 raw-20261106T100938Z 的评审结论冲突；必须修 checker，不能改 allowlist。
- 影响面：`package-runtime-file-parity.py`、`pr-create/pr-merge` 后的安装态刷新。
- Decision: 继续（修 checker 忽略整行注释），后继 PR：https://github.com/chatterzhao/freely/pull/5386 ；证伪依据：checker 原始输出「runtime-referenced file missing from package allowlist: docs/system/workspace/commands.md」而 allowlist 明确记录该文件为 doc-only。

## 发散→收敛

- 方案 A（选）：`_runtime_text` 过滤 `#` 整行注释后再匹配。
- 方案 B（否）：把 commands.md 加入 allowlist——违背既有评审，扩大包体。
- 方案 C（否）：删除 pr-create-guarded 注释——治标，下次注释仍会触发。

## 决策

选 A。继续（candidate promoted）。
