# PRD — I-20261202T095732Z-A

## 目标

把 054157Z/060341Z 事后发现的跨平台反模式变成 commit/PR 阶段可机检的前置门禁，缩短反馈周期，防止回归。

## 方案

- `docs/system/workspace/scripts/quality/cross-platform-gate.py`：纯 Python 静态扫描，无第三方依赖；扫描 `bin/`、`docs/system/workspace/scripts/`、`*.sh` 中的 shell/Python 源。
- 规则：mktemp/TMPDIR 盘符路径、PYTHONPATH 冒号拼接缺 OS 分支、裸 `import fcntl` 缺回退、裸 `os.kill(pid,0)` 判 MSYS pid、`subprocess.run([...sh])` 直接执行、解码缺 `errors=`。
- 输出：每条违规给出 `文件:行号`、规则 ID、正确写法；退出码 0=clean / 1=发现违规 / 2=用法错误。
- 挂载：pre-commit hook 与 CI 独立 lane；不加入 CI_CORE（69 不变）。

## 非目标

- 不修改运行时实现、不改测试判据、不删 CI_CORE 成员。
- 不做跨平台真机执行验证（那是 test-gate 的职责）。
- 不对文档正文做自然语言扫描（只扫代码与脚本）。
