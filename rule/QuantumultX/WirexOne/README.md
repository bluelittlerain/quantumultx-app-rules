# Wirex One Quantumult X Rules

Wirex One（iOS App Store `6762381032` / Bundle ID & Android 包名 `com.wirexapp.one`）的分流规则。导入步骤见根目录 [README](../../../README.md)。

## 规则文件

| 文件 (Raw) | 数量 | 更新时间 | 用途 |
| --- | --- | --- | --- |
| [WirexOne.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/WirexOne/WirexOne.list) | <!-- WIREXONE_MAIN_COUNTS_START -->2 条（HOST 1，HOST-SUFFIX 1）<!-- WIREXONE_MAIN_COUNTS_END --> | <!-- WIREXONE_MAIN_UPDATED_START -->2026-08-02 00:24:14 UTC<!-- WIREXONE_MAIN_UPDATED_END --> | Wirex 第一方核心根域与 Wirex One 专用帮助中心 |

## 收录与边界

- **主规则（`wirexone-core`）**：收录 `wirexapp.com`（覆盖 `one`、`api-baas`、`resourses`、`cdn`、`wx-acquiring-card-manager`、`help`、`status`、`img` 等同根服务）与精确主机 `wirexone.freshdesk.com`（不收录共享 `freshdesk.com` 根域）。
- **与 Classic Wirex 的边界**：`wirexapp.com` 由 Wirex One、Classic Wirex（`com.wirex`）与 Wirex Business 共同使用，父域规则会一并命中同品牌子域，但不代表完整支持 Classic Wirex；旧品牌深链 `wirex.app.link` 暂不纳入。
- **排除项**：排除 Privy、Sumsub、Visa/Mastercard/Stripe/PayPal、WalletConnect、公共 RPC 与区块浏览器、CDN/云平台、统计与系统服务，以及未确认核心归属的 `wirex.com`、`wirexapp.tech`、`wirexpaychain.com`。未建 Web3 或地区附加文件。
- **审核数据**：[wirexone_manual_domains.txt](../../../data/wirexone_manual_domains.txt)、[wirexone_excluded_domains.txt](../../../data/wirexone_excluded_domains.txt)、[wirexone_candidates.tsv](../../../data/wirexone_candidates.tsv)。

## 维护与校验

正式规则由 `data/wirexone_manual_domains.txt` 离线确定性生成；维护时建议定期复核 `wirexone.freshdesk.com` 帮助中心租户是否变更。

```bash
python3 -m unittest discover -s tests -p "test_wirexone_rules.py" -v
python3 scripts/update_wirexone_quantumultx.py --check
python3 scripts/validate_wirexone_rules.py
```
