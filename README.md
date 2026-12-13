# Quantumult X App Rules

自用向的 Quantumult X 应用分流规则集合，原则很单一：**只收官方第一方域名和少量应用专用主机**，刻意避开公共 CDN、云平台、广告、统计、支付、KYC 和共享第三方，尽量减少误杀。

各应用分目录维护，按需单独导入对应 `.list` 的 Raw 链接即可。

## 规则列表

| 应用 | 主规则 (Raw) | 可选规则 (Raw) | 说明 |
| --- | --- | --- | --- |
| [Binance](rule/QuantumultX/Binance/README.md) | [Binance.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Binance/Binance.list) (<!-- BINANCE_MAIN_TOTAL_START -->11<!-- BINANCE_MAIN_TOTAL_END -->) | [Ecosystem](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Binance/Binance-Ecosystem.list) (<!-- BINANCE_ECOSYSTEM_TOTAL_START -->4<!-- BINANCE_ECOSYSTEM_TOTAL_END -->)、[Regional](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Binance/Binance-Regional.list) (<!-- BINANCE_REGIONAL_TOTAL_START -->1<!-- BINANCE_REGIONAL_TOTAL_END -->) | 核心交易与官方服务 |
| [Bing](rule/QuantumultX/Bing/README.md) | [Bing.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Bing/Bing.list) (<!-- BING_MAIN_TOTAL_START -->5<!-- BING_MAIN_TOTAL_END -->) | [AI](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Bing/Bing-AI.list) (<!-- BING_AI_TOTAL_START -->3<!-- BING_AI_TOTAL_END -->) | 搜索与可选 Copilot |
| [Bybit](rule/QuantumultX/Bybit/README.md) | [Bybit.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Bybit/Bybit.list) (<!-- BYBIT_MAIN_TOTAL_START -->20<!-- BYBIT_MAIN_TOTAL_END -->) | [Regional](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/Bybit/Bybit-Regional.list) (<!-- BYBIT_REGIONAL_TOTAL_START -->12<!-- BYBIT_REGIONAL_TOTAL_END -->) | 核心服务与可选地区域 |
| [Club Sim](rule/QuantumultX/ClubSim/README.md) | [ClubSim.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/ClubSim/ClubSim.list) (<!-- CLUBSIM_MAIN_TOTAL_START -->2<!-- CLUBSIM_MAIN_TOTAL_END -->) | [Network](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/ClubSim/ClubSim-Network.list) (<!-- CLUBSIM_NETWORK_TOTAL_START -->5<!-- CLUBSIM_NETWORK_TOTAL_END -->) | 储值卡 App 与可选网络域 |
| [COCA](rule/QuantumultX/COCA/README.md) | [COCA.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/COCA/COCA.list) (<!-- COCA_MAIN_TOTAL_START -->2<!-- COCA_MAIN_TOTAL_END -->) | — | 钱包、卡片与专用深链 |
| [Ether.fi](rule/QuantumultX/EtherFi/README.md) | [EtherFi.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/EtherFi/EtherFi.list) (<!-- ETHERFI_MAIN_TOTAL_START -->1<!-- ETHERFI_MAIN_TOTAL_END -->) | — | 官方 App 与第一方服务 |
| [Kraken Pro](rule/QuantumultX/KrakenPro/README.md) | [KrakenPro.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/KrakenPro/KrakenPro.list) (<!-- KRAKENPRO_MAIN_TOTAL_START -->3<!-- KRAKENPRO_MAIN_TOTAL_END -->) | — | 交易、API 与深链域名 |
| [OKX](rule/QuantumultX/OKX/README.md) | [OKX.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/OKX/OKX.list) (<!-- OKX_MAIN_TOTAL_START -->7<!-- OKX_MAIN_TOTAL_END -->) | [Web3](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/OKX/OKX-Web3.list) (<!-- OKX_WEB3_TOTAL_START -->2<!-- OKX_WEB3_TOTAL_END -->) | 核心交易与可选 Web3 |
| [Wirex One](rule/QuantumultX/WirexOne/README.md) | [WirexOne.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/WirexOne/WirexOne.list) (<!-- WIREXONE_MAIN_TOTAL_START -->2<!-- WIREXONE_MAIN_TOTAL_END -->) | — | 官方服务与专用帮助中心 |

> 括号内为当前规则条数，具体域名、排除理由和更新时间见对应应用说明及 `.list` 文件头。

## 使用方法

1. 在 Quantumult X 中进入 **Filter Resources**，新增远程资源并粘贴对应 `.list` 的 Raw 链接。
2. 将资源绑定到目标策略组（规则文件第三列仅作占位名，实际以导入时选择的策略为准）。
3. 把应用专用规则放在 `Proxy`、`Final` 等宽泛规则之前，更新资源后重启对应 App 即可。

## 说明

- Quantumult X 分流基于请求域名/IP 匹配，而非按 App 进程隔离；其他应用访问同一域名也会命中，服务新增未收录域名则会落入后续策略。
- 规则仅调整网络出口，不包含任何节点、订阅或个人配置信息。
- 除 Bybit 由 GitHub Actions 定期合并 MetaCubeX 上游并过滤排除表外，其余规则均由 `data/*_manual_domains.txt` 人工维护并自动校验生成。

<details>
<summary>本地测试与校验命令</summary>

```bash
python3 -m unittest discover -s tests -v
for f in scripts/validate_*_rules.py; do python3 "$f"; done
```

</details>

## License

[MIT](LICENSE)
