# PRD: meta scaffold --output
## Goal
让 B2 物化 I-* 可直接写文件，不依赖 stdout 重定向。
## 方案
scaffold 子命令增加 --output；emit helper 统一处理。
## Dev-Loop Handoff
- 改动面：meta_scaffold.py。
- pre-tests：--output 产物首行为 ---。
