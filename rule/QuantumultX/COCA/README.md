# COCA Quantumult X Rules

COCA: Crypto Card & Wallet（iOS App Store `1594165139` / Bundle ID & Android 包名 `com.wirex.wallet`，CCA LABS）的分流规则。导入步骤见根目录 [README](../../../README.md)。

## 规则文件

| 文件 (Raw) | 数量 | 更新时间 | 用途 |
| --- | --- | --- | --- |
| [COCA.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/COCA/COCA.list) | <!-- COCA_MAIN_COUNTS_START -->2 条（HOST 1，HOST-SUFFIX 1）<!-- COCA_MAIN_COUNTS_END --> | <!-- COCA_MAIN_UPDATED_START -->2026-08-02 03:04:04 UTC<!-- COCA_MAIN_UPDATED_END --> | COCA 第一方根域与专用 Branch 深链租户 |

## 收录与边界

- **主规则（`coca-core`）**：收录 `coca.xyz`（覆盖官网、文档、帮助中心等第一方子域）与精确主机 `wwallet.app.link`（其公开 Apple/Android 应用关联文件明确绑定 `com.wirex.wallet`；不收录共享 `app.link` 根域）。
- **产品隔离**：与 Coca-Cola 同名品牌无关，明确排除 `coca-cola.com`、`coca-colacompany.com`、`coca.com`。虽然包名含 `wirex` 且卡片业务与 Wirex 合作，但 `wirexapp.com` 属于共享/其他产品基础设施，不并入 COCA（Wirex One 见 [WirexOne](../WirexOne/README.md)）。
- **排除项**：不收录 Privy、Sumsub、WalletConnect、卡组织、银行、公共 RPC、状态页/客服/建站/CDN/云平台根域；因无独立专用 Web3 或地区根域，不建可选附加文件。原 `status.coca.xyz` 跳转至停用页 `cocaxyz.statuspage.io/inactive`，不纳入 `statuspage.io`。
- **审核数据**：[coca_manual_domains.txt](../../../data/coca_manual_domains.txt)、[coca_excluded_domains.txt](../../../data/coca_excluded_domains.txt)、[coca_candidates.tsv](../../../data/coca_candidates.tsv)。

## 维护与校验

正式规则由 `data/coca_manual_domains.txt` 离线确定性生成；维护时建议定期复核 `wwallet.app.link` 的公开应用关联文件。

```bash
python3 -m unittest discover -s tests -p "test_coca_rules.py" -v
python3 scripts/update_coca_quantumultx.py --check
python3 scripts/validate_coca_rules.py
```
