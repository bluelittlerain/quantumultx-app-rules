# Club Sim Quantumult X Rules

Club Sim 储值卡 App（iOS App Store `1286595675` / Android `com.pccw.clubsim`，CSL Mobile Limited）的分流规则，按 App 业务与可选网络服务拆分。导入步骤见根目录 [README](../../../README.md)。

## 规则文件

| 文件 (Raw) | 数量 | 更新时间 | 用途 |
| --- | --- | --- | --- |
| [ClubSim.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/ClubSim/ClubSim.list) | <!-- CLUBSIM_MAIN_COUNTS_START -->2 条（HOST 1，HOST-SUFFIX 1）<!-- CLUBSIM_MAIN_COUNTS_END --> | <!-- CLUBSIM_MAIN_UPDATED_START -->2026-07-28 14:36:07 UTC<!-- CLUBSIM_MAIN_UPDATED_END --> | 储值卡 App 同源业务与专用动态链接 |
| [ClubSim-Network.list](https://raw.githubusercontent.com/bluelittlerain/quantumultx-app-rules/main/rule/QuantumultX/ClubSim/ClubSim-Network.list) | <!-- CLUBSIM_NETWORK_COUNTS_START -->5 条（HOST 5，HOST-SUFFIX 0）<!-- CLUBSIM_NETWORK_COUNTS_END --> | <!-- CLUBSIM_NETWORK_UPDATED_START -->2026-07-28 14:36:07 UTC<!-- CLUBSIM_NETWORK_UPDATED_END --> | 可选：eSIM Profile Provisioning、ePDG 等网络服务精确主机 |

## 收录与边界

- **主规则（`prepaid-app`）**：收录 `clubsim.com.hk`（覆盖同源 `/api`、`/ecommfe`、`/clsmw` 接口）与精确主机 `clubsim.page.link`（不收录共享 `page.link` 根域）。月费 App（`com.hkt.clubsim.postpaid`）缺乏独立专用域名证据，未单设 `ClubSim-Monthly.list`。
- **可选网络规则（`network`）**：收录 2 个 Thales On-Demand Connectivity 精确主机与 3 个 CSL/HKT（MCC 454 / MNC 00）ePDG 精确主机，由多份社区规则交叉佐证后人工批准，非官方页面直接公布；系统级 Wi-Fi Calling / IPsec 流量不一定受应用层分流完全接管。
- **排除项**：排除 `hkt.com`、`pccw.com`、`hkcsl.com`、`theclub.com.hk` 等集团共享根域（仅按路径区分的共享主机不收录），以及 Apple/Google/Facebook/支付/CDN/推送等第三方服务。
- **审核数据**：[clubsim_manual_domains.txt](../../../data/clubsim_manual_domains.txt)、[clubsim_excluded_domains.txt](../../../data/clubsim_excluded_domains.txt)、[clubsim_candidates.tsv](../../../data/clubsim_candidates.tsv)。

## 维护与校验

正式规则由 `data/clubsim_manual_domains.txt` 离线确定性生成；每周定时工作流仅运行测试、生成与验证，不调用发现脚本。[discover_clubsim_domains.py](../../../scripts/discover_clubsim_domains.py) 保留为按需手动发现工具（日常加 `--no-apk`，避免下载官方 APK）。

```bash
python3 -m unittest discover -s tests -p "test_clubsim_rules.py" -v
python3 scripts/update_clubsim_quantumultx.py --check
python3 scripts/validate_clubsim_rules.py
# 按需手动发现（不写文件、不下载 APK）：
python3 scripts/discover_clubsim_domains.py --check --no-apk --verbose
```
