# Implementation Decision Note — I-20261211T141535Z-A
- issue_id: I-20261211T141535Z-A
- issue_path: docs/B2-docs/review/nonpass-trace/raw-20261211T141535Z/issues/I-20261211T141535Z-A.md
## 决策
非 pass verdict 写机器可读文档（含 base_sha 供新鲜度校验）；不改 review-verdict.sh pass-only 语义。
## 理由
#4150 只允许字面 pass 合并——非 pass 文档 verdict 是 manual_required/fail，天然拒合并，留痕不绕过门禁。
## 边界
不改 verdict 解析器；不自动判 dropped（见 141643Z）。
