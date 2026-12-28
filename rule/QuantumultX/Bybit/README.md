# Bybit Quantumult X Rules

Bybit 全球版服务及可选独立地区端点的分流规则。导入步骤见根目录 [README](../../../README.md)。

## 规则文件

| 文件 (Raw) | 数量 | 更新时间 | 用途 |
| --- | --- | --- | --- |
| [Bybit.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Bybit/Bybit.list) | <!-- BYBIT_MAIN_COUNTS_START -->18 条（HOST 2，HOST-SUFFIX 16）<!-- BYBIT_MAIN_COUNTS_END --> | <!-- BYBIT_MAIN_UPDATED_START -->2026-12-28 10:17:56 UTC<!-- BYBIT_MAIN_UPDATED_END --> | 全球版核心交易、API、WebSocket、文档、客服与备用根域 |
| [Bybit-Regional.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Bybit/Bybit-Regional.list) | <!-- BYBIT_REGIONAL_COUNTS_START -->12 条（HOST 4，HOST-SUFFIX 8）<!-- BYBIT_REGIONAL_COUNTS_END --> | <!-- BYBIT_REGIONAL_UPDATED_START -->2026-07-28 00:00:00 UTC<!-- BYBIT_REGIONAL_UPDATED_END --> | 可选：荷兰、土耳其、哈萨克斯坦、阿联酋、EEA、印尼、格鲁吉亚与日本端点 |

## 收录与边界

- **主规则**：由 [MetaCubeX Bybit geosite](https://github.com/MetaCubeX/meta-rules-dat/blob/meta/geo/geosite/bybit.yaml) 与 [bybit_manual_domains.txt](../../../data/bybit_manual_domains.txt)（`main` 范围）合并并应用排除表生成。官方文档直接确认 `bybit.com`、`bytick.com`、`bybick.com` 及 `bybit-exchange.github.io`；其余备用根域（含 `12fa3fa` 起自 `v2fly`/`MetaCubeX` 上游引入的 `bybit.org`）与客服主机 `bybit.ada.support` 来自上游共同维护，并非官方文档逐条背书。
- **可选地区规则**：仅由人工批准的 `regional` 范围生成，包含 8 个地区 `bybit.*` 根域以及日本端点 4 个精确 `*.manepa.jp` 主机（不收录整个 `manepa.jp` 根域）。
- **排除项**：[bybit_excluded_domains.txt](../../../data/bybit_excluded_domains.txt) 排除 AWS/CloudFront/Cloudflare/Akamai/Google/Apple 等共享根域、各独立地区域、历史活动域 `wsot2022.com`，以及在 `v2fly/domain-list-community`（`data/bybit`）中标注为 `@telemetry` 的两个统计与 A/B 测试域（`ffbbbdc6d3c353211fe2ba39c9f744cd.com`、`ffe390afd658c19dcbf707e0597b846d.de`）。

## 维护与校验

Bybit 是本仓库唯一在定时任务中联网合并上游的应用：[update_bybit_quantumultx.py](../../../scripts/update_bybit_quantumultx.py) 按顺序探测 MetaCubeX 候选路径，先过滤排除表再做共享根域校验与数量下限保护。建议放在 `Cryptocurrency`、`Proxy`、`Final` 之前。

```bash
python3 -m unittest discover -s tests -p "test_bybit_rules.py" -v
python3 scripts/update_bybit_quantumultx.py --check --verbose
python3 scripts/validate_bybit_rules.py
```
