---
b1_id: B1-20261207T095011Z
phase_state: completed
source_raw: raw-20261207T095011Z
created_at: 2026-12-07
---

# B1_IBM: 测试裸 bash 命中 WSL 启动器

## 根因
Windows 上 `CreateProcess` 解析裸 `bash` 时先查 System32（在 PATH 之前），命中 WSL 启动器 `C:\Windows\System32\bash.exe`。WSL 本机不可用时输出 UTF-16 报错、rc=1，测试断言中文提示全部失败。项目已有 `windows_test_support.bash()` 显式跳过 system32/windowsapps，但至少 20 个测试仍用裸 `subprocess.run(["bash", ...])`。

## 影响面
- 23 处裸 bash 调用，分布 19 个测试文件
- `bin/test-all --ci` 全量因此失败（与代码无关）
- 阻塞 142407Z 等工位的收口验证

## 方案评估
- A：全局 PATH 前置 Git Bash —— Windows CreateProcess 先查 System32，无效（已实测）。
- B：全部改用 `windows_test_support.bash()/bash_args()/posix_path()` + CI 源码守卫 —— 结构性修复，选 B。
- C：仅修单个失败测试 —— 同类问题散落 23 处，不可持续。

## Decision: B
一次性替换全部裸调用；新增 `test-no-bare-bash-subprocess.py` 进 CORE/CI_CORE 防回归。不降低任何断言。

## 边界
不改产品运行时代码；只改测试调用方式与门禁注册。
