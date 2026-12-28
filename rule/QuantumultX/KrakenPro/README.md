# Kraken Pro Quantumult X Rules

Kraken Pro（iOS App Store `1473024338` / Android `com.kraken.trade`）交易、API、WebSocket 与深链的分流规则。导入步骤见根目录 [README](../../../README.md)。

## 规则文件

| 文件 (Raw) | 数量 | 更新时间 | 用途 |
| --- | --- | --- | --- |
| [KrakenPro.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/KrakenPro/KrakenPro.list) | <!-- KRAKENPRO_MAIN_COUNTS_START -->3 条（HOST 0，HOST-SUFFIX 3）<!-- KRAKENPRO_MAIN_COUNTS_END --> | <!-- KRAKENPRO_MAIN_UPDATED_START -->2026-07-31 15:48:14 UTC<!-- KRAKENPRO_MAIN_UPDATED_END --> | Kraken 核心域与官方移动深链根域 |

## 收录与边界

- **主规则**：收录 `kraken.com`（覆盖 `api`、`id`、`pro`、`futures`、`ws*`、`assets`、`docs`、`status`、`support` 等全部官方子域）、`kraken.onl`（`v2fly` 与 `MetaCubeX` 共同维护）和 `krakenpro.onl`（Kraken 官方移动应用页使用的 Pro 深链根域）。
- **排除项**：排除同名无关或未确认品牌域（`kraken.io`、`kraken.tech`、`kraken.pro`、`kraken.zone`）、独立产品/生态域（`krak.app`、`inkonchain.com`、`xstocks.fi`、`breakoutprop.com`），以及 CDN、云平台、统计、Zendesk、OneLink 与 WalletConnect 等共享根域。未建 Web3 或地区附加文件。
- **审核数据**：[krakenpro_manual_domains.txt](../../../data/krakenpro_manual_domains.txt)、[krakenpro_excluded_domains.txt](../../../data/krakenpro_excluded_domains.txt)、[krakenpro_candidates.tsv](../../../data/krakenpro_candidates.tsv)。

## 维护与校验

正式规则由 `data/krakenpro_manual_domains.txt` 离线确定性生成；建议放在 `Cryptocurrency`、`Proxy`、`Final` 之前。

```bash
python3 -m unittest discover -s tests -p "test_krakenpro_rules.py" -v
python3 scripts/update_krakenpro_quantumultx.py --check
python3 scripts/validate_krakenpro_rules.py
```
