# Brainstorms — raw-20261210T082916Z

## 0. 设计意图审计（先于方案）
关键词：upsert_config_toml、write_config_toml、config.toml.example、_toml_quote。命中 `freely_config.py:131-154`。三类分层：当前生效=双写 + dict_to_toml 全量重写；历史局部=raw-20261209T065642Z 只修空-data 分支；权威=模板自述契约「后续 init 只补缺失字段，不动已有值」。矛盾：upsert 永远 ≥1 key，模板播种分支不可达。二元决策：**继续（实现未完成）**，改为原地编辑。
### 0.1 全局适配四问
Q1 治理元数据/配置完整性；Q2 注释真源是模板，key/type 真源是 schema；Q3 无；Q4 不放宽门禁。

## discovery
init 每次抹掉 211 行注释与操作者已改的值；还发现换行值产出非法 TOML。仍相关。

## research
- 证据 1：`:134` 无条件先写一次 dict_to_toml，`:135-144` 再写一次。
- 证据 2：模板 367 行/211 注释 → init 后 64 行/0 注释。
- 证据 3：`dict_to_toml({'K':'a
b'})` 让 tomllib 抛 Illegal character。

## decision
判定实现未完成，design_verdict=实现未完成。修法：write_config_toml 去重；upsert 原地替换/追加单行保留注释；_toml_quote 转义控制字符。证据 URL: https://gitee.com/zhaoquan/freely/issues/IL1WLP 。

Decision: 继续实现（已物化 I-20261210T082916Z-A 并完成）。
