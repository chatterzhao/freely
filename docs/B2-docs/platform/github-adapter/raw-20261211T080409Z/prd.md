---
issue_id: I-20261211T080409Z-A
phase_state: completed
---

# PRD: github 评论 id 形状对齐

## 问题
node id 无法用于 comment-delete。

## 需求
1. 读取走 REST comments 端点。
2. 只返回 numeric id。
3. 不改删除契约与 Gitee 路径。

## 验收
AT-001/AT-002 GREEN。
