# OKX Quantumult X Rules

OKX 核心交易与可选 Web3 生态服务的分流规则。导入步骤见根目录 [README](../../../README.md)。

## 规则文件

| 文件 (Raw) | 数量 | 更新时间 | 用途 |
| --- | --- | --- | --- |
| [OKX.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/OKX/OKX.list) | <!-- OKX_MAIN_COUNTS_START -->7 条（HOST 0，HOST-SUFFIX 7）<!-- OKX_MAIN_COUNTS_END --> | <!-- OKX_MAIN_UPDATED_START -->2026-07-29 04:58:21 UTC<!-- OKX_MAIN_UPDATED_END --> | 核心交易、账户、API、WebSocket 与专用连接调度域 |
| [OKX-Web3.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/OKX/OKX-Web3.list) | <!-- OKX_WEB3_COUNTS_START -->2 条（HOST 0，HOST-SUFFIX 2）<!-- OKX_WEB3_COUNTS_END --> | <!-- OKX_WEB3_UPDATED_START -->2026-07-29 04:58:21 UTC<!-- OKX_WEB3_UPDATED_END --> | 可选：OKLink 与 X Layer |

## 收录与边界

- **主规则**：收录 `okx.com`、`okex.com`、`okx.ac`、`okx.cab` 与专用连接调度根域 `okx-dns.com`、`okx-dns1.com`、`okx-dns2.com`。`openapi.okx.com`、`ws.okx.com` 及官方地区子域均由 `okx.com` 父域覆盖，未另建重复的地区文件。
- **可选 Web3**：将 `oklink.com` 与 `xlayer.tech` 拆入独立可选文件，不与核心交易混用。
- **排除项**：排除 Cloudflare CNAME 目标 `okx.com.cdn.cloudflare.net` 以及 `cloudflare.net` 等共享 CDN、云平台与公共 IP。
- **审核数据**：[okx_manual_domains.txt](../../../data/okx_manual_domains.txt)、[okx_excluded_domains.txt](../../../data/okx_excluded_domains.txt)、[okx_candidates.tsv](../../../data/okx_candidates.tsv)。

## 维护与校验

正式规则由 `data/okx_manual_domains.txt` 离线确定性生成；建议放在 `Cryptocurrency`、`Proxy`、`Final` 之前。

```bash
python3 -m unittest discover -s tests -p "test_okx_rules.py" -v
python3 scripts/update_okx_quantumultx.py --check
python3 scripts/validate_okx_rules.py
```
