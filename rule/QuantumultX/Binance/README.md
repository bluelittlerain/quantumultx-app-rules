# Binance Quantumult X Rules

Binance 官方应用与交易服务的分流规则，按核心业务、生态和独立地区服务拆分，按需分别导入。导入步骤见根目录 [README](../../../README.md)。

## 规则文件

| 文件 (Raw) | 数量 | 更新时间 | 用途 |
| --- | --- | --- | --- |
| [Binance.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Binance/Binance.list) | <!-- BINANCE_MAIN_COUNTS_START -->11 条（HOST 0，HOST-SUFFIX 11）<!-- BINANCE_MAIN_COUNTS_END --> | <!-- BINANCE_MAIN_UPDATED_START -->2026-12-12 17:40:46 UTC<!-- BINANCE_MAIN_UPDATED_END --> | 全球版核心交易、API、WebSocket 与专用静态资源 |
| [Binance-Ecosystem.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Binance/Binance-Ecosystem.list) | <!-- BINANCE_ECOSYSTEM_COUNTS_START -->4 条（HOST 0，HOST-SUFFIX 4）<!-- BINANCE_ECOSYSTEM_COUNTS_END --> | <!-- BINANCE_ECOSYSTEM_UPDATED_START -->2026-07-29 04:58:19 UTC<!-- BINANCE_ECOSYSTEM_UPDATED_END --> | 可选：BNB Chain、Binance Charity 与 NFT 静态资源 |
| [Binance-Regional.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Binance/Binance-Regional.list) | <!-- BINANCE_REGIONAL_COUNTS_START -->1 条（HOST 0，HOST-SUFFIX 1）<!-- BINANCE_REGIONAL_COUNTS_END --> | <!-- BINANCE_REGIONAL_UPDATED_START -->2026-07-29 04:58:19 UTC<!-- BINANCE_REGIONAL_UPDATED_END --> | 可选：Binance.US 独立地区服务 |

## 收录与边界

- **主规则**：收录 `binance.com`、`binance.cloud`、`binance.me`、`binance.vision`、`binanceapi.com`、`binancecnt.com`、`bnbstatic.com`、`bntrace.com`、`bsappapi.com`、`bsappapi.cc` 与 `bscdnweb.com`。`api*.binance.com`、`stream.binance.com`、`data-api.binance.vision` 等子域已由父域覆盖，不重复写精确 `HOST`。
- **排除项**：不收录历史镜像（`binancezh.*`、`bnappzh.co`、`bnbzh.ac`）、拼写存疑的 `appsflayer.com`、归属不明确的 `saasexch.*` / `bmwweb.solutions` / `bnappweb.black`，以及 AppsFlyer 归因主机（含 `zftksc.*.appsflyersdk.com`）、公共 CDN、云平台与公共 IP。
- **审核数据**：[binance_manual_domains.txt](../../../data/binance_manual_domains.txt)、[binance_excluded_domains.txt](../../../data/binance_excluded_domains.txt)、[binance_candidates.tsv](../../../data/binance_candidates.tsv)。

## 维护与校验

正式规则由 `data/binance_manual_domains.txt` 离线确定性生成，候选项不自动提升；建议在 Quantumult X 中放在 `Cryptocurrency`、`Proxy`、`Final` 之前。

```bash
python3 -m unittest discover -s tests -p "test_binance_rules.py" -v
python3 scripts/update_binance_quantumultx.py --check
python3 scripts/validate_binance_rules.py
```
