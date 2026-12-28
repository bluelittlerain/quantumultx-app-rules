# Ether.fi Quantumult X Rules

Ether.fi（iOS App Store `6670338367` / Android `etherfi.app`）第一方核心服务的分流规则。导入步骤见根目录 [README](../../../README.md)。

## 规则文件

| 文件 (Raw) | 数量 | 更新时间 | 用途 |
| --- | --- | --- | --- |
| [EtherFi.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/EtherFi/EtherFi.list) | <!-- ETHERFI_MAIN_COUNTS_START -->1 条（HOST 0，HOST-SUFFIX 1）<!-- ETHERFI_MAIN_COUNTS_END --> | <!-- ETHERFI_MAIN_UPDATED_START -->2026-07-29 06:31:42 UTC<!-- ETHERFI_MAIN_UPDATED_END --> | Ether.fi 第一方根域（覆盖主站、帮助、治理及同根 API） |

## 收录与边界

- **主规则**：仅保留单条 `HOST-SUFFIX,ether.fi,EtherFi` 是刻意收敛的结果，已自然覆盖 `www.ether.fi`、`help.ether.fi`、`governance.ether.fi` 及 Cash、Stake、Liquid、ETHFI 等同根子域，无需重复精确 `HOST`。
- **排除项**：排除第三方文档与深链主机（`etherfi.gitbook.io`、`etherfi.onelink.me`）、共享钱包与签名服务（WalletConnect/Reown、Safe、Turnkey）、公共链 RPC 与区块浏览器、CDN、云平台、统计与系统服务。未确认独立第一方 Web3 根域，因此不创建 `EtherFi-Web3.list`。
- **审核数据**：[etherfi_manual_domains.txt](../../../data/etherfi_manual_domains.txt)、[etherfi_excluded_domains.txt](../../../data/etherfi_excluded_domains.txt)、[etherfi_candidates.tsv](../../../data/etherfi_candidates.tsv)。

## 维护与校验

正式规则由 `data/etherfi_manual_domains.txt` 离线确定性生成，不在定时构建中抓取容易触发 429 的官网页面。

```bash
python3 -m unittest discover -s tests -p "test_etherfi_rules.py" -v
python3 scripts/update_etherfi_quantumultx.py --check
python3 scripts/validate_etherfi_rules.py
```
