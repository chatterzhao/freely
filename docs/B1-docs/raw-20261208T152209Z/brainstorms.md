---
b1_id: B1-20261208T152209Z
phase_state: completed
source_raw: raw-20261208T152209Z
produced_candidate: C-20261208T152209Z-A
created_at: 2026-12-08
---
# B1_IBM: 声明 Python 运行时依赖
## 0. 设计意图审计
- 关键词族：requirements.txt / a2a-sdk / PyYAML / check_python_deps.py。
- 三类分层：当前实现（无依赖清单，init 报 ModuleNotFoundError）/ 历史局部（手工 pip install）/ 权威（requirements.txt + checker）。
- 二元决策：继续——证据 https://gitee.com/zhaoquan/freely/issues/IL037O ：干净机器 init 后 A2A server 起不来。
- 外部锚点：issue 原文「依次补 a2a-sdk[http-server] + PyYAML 后 A2A 可正常起」；仓库无 requirements。
- 判定：实现未完成。
## 0.1 四问
Q1 流程能力；Q2 init/doctor 拥有启动判定，清单拥有依赖真源；Q3 无反设计；Q4 不绕过门禁，新增可检测维度。
## Decision: requirements.txt 声明依赖 + freely check-python-deps 检测缺失。
## Candidate
- candidate_id: C-20261208T152209Z-A
- status: promoted
- milestone: M-20261208T152209Z-A
