# Implementation Decision Note — I-20261212T055405Z-A
- issue_id: I-20261212T055405Z-A
- issue_path: docs/B2-docs/review/helper-order/raw-20261212T055405Z/issues/I-20261212T055405Z-A.md
- verdict: pass
## 决策
只移动现有 helper 函数定义到调用前；不改门禁语义。
## 理由
bash 先定义后调用；这是纯顺序修复，零行为变化（除修复崩溃）。
## 边界
不改 review-verdict.sh；不改 ACP 回退策略。
