# Brainstorms: raw-20261201T042749Z

## 现象

UTF-8 分支已通过 pr-merge-guarded 合并到 develop 后，执行
`freely wt-close --raw-key 20261130T095609Z` 报：

```
wt-close: phase_state='<empty>' ...
[wt-close] raw-20261130T095609Z 的 phase_state='<empty>'，不满足 wt-close 要求的 'completed' / 'absorbed' / 'dropped'
```

但工位 `docs/B1-docs/raw-20261130T095609Z/issue.md` frontmatter 明确为
`phase_state: absorbed`。同一收尾链路的 install-state 刷新也报：

```
[ERROR] output outside C:\Users\chatterzhao\.freely/versions: /c/Users/chatterzhao/.freely/versions/20261201T0420Z-nightly
```

## 根因分析

- `wt-close` 的 `_fm_get` 由 `PROJECT_WORKTREE_PATH`（Git Bash `pwd -P`）得到
  `/d/code/.../issue.md`，直接传给原生 Windows python3 的 `open()`：
  native Python 不识别 MSYS 挂载点，抛 `FileNotFoundError`，被 `2>/dev/null` 吞掉，
  返回空串 → 被判为未完成。
- `bin/freely-package` 的 `refuse_dangerous_output` 用 shell 字符串前缀比较：
  `$HOME_DIR` 解析为 `C:/Users/...`，输出路径来自 `pwd` 为 `/c/Users/...`，
  前缀永远不匹配 → 假的 `output outside` 错误。
- 二者同族：MSYS 路径表示进入原生工具/字符串比较边界，未先规范化。
- `runtime/freely abs_path_or_fail` 已在 UTF-8 分支接受盘符绝对路径，说明
  “原生路径也是合法输入”的方向已经被门禁认可；本 raw 补齐读写与比较两端。

## 方案对比

1. 让所有入口手工 `cd` 到原生路径 —— 不可持续，用户/CI 都要记规则，且
   worktree 内部子进程仍会生成 MSYS 路径。
2. 用 `cygpath -m` 在边界规范化一次（选择）：`-m` 输出 `C:/...` 混合形式，
   Python 与 shell 都可直接使用；POSIX 无 cygpath 时透传原值，单一策略。
3. 把 frontmatter 读取改成纯 shell/awk —— frontmatter 含 JSON 嵌套，shell
   解析不可靠；改为“stdin 喂字节 + 显式 utf-8 解码”最稳。

## 修复落点

- `docs/system/workspace/scripts/worktree/wt-close::_fm_get`：文件内容经 stdin
  进入 python3，`sys.stdin.buffer.read().decode('utf-8')`，不再让 native python
  打开 MSYS 路径，也不再让宿主代码页（cp936）决定解码。
- `bin/freely-package`：新增 `_as_native_path()`（`cygpath -m`，缺失则透传），
  containment 判定与 `OUTPUT` 赋值统一使用规范化路径。

## 证据策略

- AT-001：抽取修复前/后的 `_fm_get` 函数体，对同一份 MSYS 路径 issue.md 运行，
  修复前输出空、修复后输出 `absorbed` + platform_ids JSON（acceptance-1.log）。
- AT-002：抽取修复前/后的 containment 容器运行 `/c/Users/.../versions/__pathprobe`，
  修复前 rc=1，修复后 `OUTPUT=C:/Users/.../versions/__pathprobe` rc=0（acceptance-2.log）。
- AT-003：真实现场 RED/GREEN（acceptance-3.log）。
- Unit 章节：函数级 RED→GREEN 抽取运行；Integration：真实 wt-close 与合并收尾；
  Real-Environment：Windows Git Bash 真机复跑。
