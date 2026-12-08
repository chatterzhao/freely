---
b1_id: B1-20261204T115207Z
phase_state: completed
source_raw: raw-20261204T115207Z
produced_candidate: C-20261204T115207Z-A
created_at: 2026-12-04
---
# B1_IBM: promote-finalize GBK 控制台写坏 UTF-8 文档

## 0. 设计意图审计
关键词：`PYTHONIOENCODING` / `sys.stdout.encoding` → `cmd-promote-finalize.sh:54`；`strict UTF-8` → `raw_metadata_contract`；GBK → Windows 控制台。
锚点：raw 正文「加 PYTHONIOENCODING=utf-8 后 25/25 通过，不加则 2/2 失败」；`frontmatter_contract_cli.py` UTF-8 读取。
判定：实现不完整（子进程编码未固定）。冲突：无；影响面仅收口评论生成。
- 二元决策：继续（fix：固定 PYTHONIOENCODING=utf-8）。证据：raw 正文复现「加 PYTHONIOENCODING=utf-8 后 25/25 通过，不加则 2/2 失败」；平台原文 https://gitee.com/zhaoquan/freely/issues/IL0GRS 与 https://github.com/chatterzhao/freely/issues/4831。无其它 issue 覆盖此编码修复。
## 0.1 四问
Q1 治理元数据修复；Q2 promote-finalize 拥有写入职责；Q3 无反设计；Q4 门禁维度为文档编码，现有测试未覆盖。
## Decision: 固定子进程 PYTHONIOENCODING=utf-8
## Candidate
- candidate_id: C-20261204T115207Z-A
- status: promoted
- milestone: M-20261204T115207Z-A
