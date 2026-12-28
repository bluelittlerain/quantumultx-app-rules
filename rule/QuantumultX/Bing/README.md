# Microsoft Bing Quantumult X Rules

Microsoft Bing 搜索应用及可选 Copilot AI 服务的分流规则。导入步骤见根目录 [README](../../../README.md)。

## 规则文件

| 文件 (Raw) | 数量 | 更新时间 | 用途 |
| --- | --- | --- | --- |
| [Bing.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Bing/Bing.list) | <!-- BING_MAIN_COUNTS_START -->5 条（HOST 0，HOST-SUFFIX 5）<!-- BING_MAIN_COUNTS_END --> | <!-- BING_MAIN_UPDATED_START -->2026-07-29 04:59:16 UTC<!-- BING_MAIN_UPDATED_END --> | Bing 搜索核心域名与视觉搜索 |
| [Bing-AI.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Bing/Bing-AI.list) | <!-- BING_AI_COUNTS_START -->3 条（HOST 1，HOST-SUFFIX 2）<!-- BING_AI_COUNTS_END --> | <!-- BING_AI_UPDATED_START -->2026-07-29 04:59:16 UTC<!-- BING_AI_UPDATED_END --> | 可选：Copilot Search 与独立 AI 服务 |

## 收录与边界

- **主规则**：收录 `bing.com`、`bing.com.cn`、`bing.net`、`bingapis.com` 与 `bingvisualsearch.com`（`cn.bing.com`、`r.bing.com`、`th.bing.com` 等已由父域覆盖）。
- **可选 AI**：收录 `copilot.com`、`copilot.cloud.microsoft` 及精确主机 `copilot.microsoft.com`。
- **排除项**：不扩大到 `microsoft.com`、`live.com`、`office.com`、`microsoftonline.com`、`azure.com`、`azureedge.net` 等共享根域；排除广告与统计域（`bingads.com`、`bingapistatistics.com`）、活动/历史域及跨产品共用的 `location.microsoft.com`、`dictate.ms`。
- **审核数据**：[bing_manual_domains.txt](../../../data/bing_manual_domains.txt)、[bing_excluded_domains.txt](../../../data/bing_excluded_domains.txt)、[bing_candidates.tsv](../../../data/bing_candidates.tsv)。

## 维护与校验

正式规则由 `data/bing_manual_domains.txt` 离线确定性生成；建议放在 Microsoft 综合规则、`Proxy`、`Final` 之前。

```bash
python3 -m unittest discover -s tests -p "test_bing_rules.py" -v
python3 scripts/update_bing_quantumultx.py --check
python3 scripts/validate_bing_rules.py
```
