# mihomo-rules

面向 Mac（ClashX.Meta）、Android（ClashMetaForAndroid）、Windows（ClashMetaWin）三端共用的纯分流规则仓库，基于 Mihomo 原生的 `rule-providers` 机制订阅。

本仓库**不包含任何代理节点、服务器 IP、端口、密码、UUID、订阅链接或密钥**，只存放公开、纯粹的域名与公开网段分流规则，因此可以安全设为公开仓库（Public），三端免 Token 直接拉取，每 24 小时自动同步，也可随时手动一键刷新。

---

## 规则文件与匹配优先级

四份规则集均为 Mihomo `classical` 格式（`payload:` 下直接写规则，**不要**在行尾写 `,DIRECT` 或 `,PROXY`）。客户端按以下顺序从上到下匹配，命中即止：

| 顺序 | 客户端规则来源 | 策略 | 用途与常见维护场景 |
| :---: | :--- | :---: | :--- |
| 0 | 本地内置安全底座（不走远程） | `DIRECT` | 局域网私有网段（`192.168.0.0/16` 等）、`.local`/`.lan`/`localhost` 与国内 DoH（`alidns.com`/`doh.pub`），保证断网或首次启动时局域网与基础解析不断开 |
| 1 | [`rules/direct_override.yaml`](rules/direct_override.yaml) | `DIRECT` | **最高优先级直连**：你想强制直连的域名（即使它的主域名在代理列表中）、网易邮箱、WebRTC STUN/TURN、`cn.bing.com` |
| 2 | [`rules/proxy_override.yaml`](rules/proxy_override.yaml) | `PROXY` | **最高优先级代理**：需要从直连集合里单独拆出来走代理的服务（Apple Private Relay、Apple TV+、Bing/Copilot、Steam 商店与社区，以及个人想强制走代理的域名） |
| 3 | [`rules/direct.yaml`](rules/direct.yaml) | `DIRECT` | **常规直连**：Apple 服务、国内常见网站与 CDN、腾讯 ASN、微软/PayPal/Steam 下载 CDN |
| 4 | [`rules/proxy.yaml`](rules/proxy.yaml) | `PROXY` | **常规代理**：AI 服务（OpenAI / Claude / Cursor / Grok 等）、Google / YouTube、社交与通讯（X / Meta / Telegram / Discord / Reddit 等）、开发与知识库（GitHub / Docker / Notion 等）、海外流媒体与 CDN、DNS 泄漏测试 |
| 5 | 本地内置兜底（不走远程） | `DIRECT` / `PROXY` | `GEOIP,CN,DIRECT`（国内 IP 直连），最后 `MATCH,PROXY`（其余未知海外流量走代理） |

---

## 以后怎么改规则

以后在电脑或手机浏览器里打开 GitHub，直接编辑 `rules/` 下对应文件并提交（Commit）到 `main` 分支即可：

- **想把某个域名强制直连**：加到 `rules/direct_override.yaml` 顶部的自定义区（普通国内站也可以加到 `rules/direct.yaml`）。
- **想把某个域名强制走代理**：加到 `rules/proxy_override.yaml` 顶部的自定义区（普通海外/AI 站也可以加到 `rules/proxy.yaml`）。

写法示例（每条前面加 `- `，注意**末尾不要加 `,DIRECT` 或 `,PROXY`**）：

```yaml
payload:
  - DOMAIN,example.com
  - DOMAIN-SUFFIX,example.org
  - DOMAIN-KEYWORD,somekeyword
  - IP-CIDR,1.2.3.0/24,no-resolve
```

提交后，三端会在 24 小时内自动拉取更新；如果想马上生效：
- **Android（ClashMetaForAndroid）**：首页进入「外部资源」，点击右上角刷新按钮（或点单个规则集右侧刷新图标）。
- **Mac（ClashX.Meta）**：打开控制面板，进入「规则集」页面点击刷新，或在菜单栏刷新规则集。
- **Windows（ClashMetaWin）**：进入「分流规则」页面，点击顶部的「刷新规则集」按钮。

> 说明：GitHub Raw 文件自带约 1–5 分钟 CDN 缓存，刚提交完如果立刻点刷新还没拿到最新版，等两三分钟再点一次即可。

---

## Mihomo 客户端订阅片段

三端个人增强版客户端的默认模板已内置下面这段配置，无需手动粘贴；如果你有其他 Mihomo 客户端想复用这套规则，可以直接参考：

```yaml
rule-providers:
  direct_override:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/Windysxy/mihomo-rules/main/rules/direct_override.yaml
    path: ./ruleset/direct_override.yaml
    proxy: PROXY
    interval: 86400
  proxy_override:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/Windysxy/mihomo-rules/main/rules/proxy_override.yaml
    path: ./ruleset/proxy_override.yaml
    proxy: PROXY
    interval: 86400
  direct:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/Windysxy/mihomo-rules/main/rules/direct.yaml
    path: ./ruleset/direct.yaml
    proxy: PROXY
    interval: 86400
  proxy:
    type: http
    behavior: classical
    format: yaml
    url: https://raw.githubusercontent.com/Windysxy/mihomo-rules/main/rules/proxy.yaml
    path: ./ruleset/proxy.yaml
    proxy: PROXY
    interval: 86400

rules:
  # 底座安全规则（国内 DoH 与局域网直连）
  - DOMAIN-SUFFIX,alidns.com,DIRECT
  - DOMAIN-SUFFIX,dns.pub,DIRECT
  - DOMAIN-SUFFIX,doh.pub,DIRECT
  - DOMAIN,localhost,DIRECT
  - DOMAIN-SUFFIX,local,DIRECT
  - DOMAIN-SUFFIX,lan,DIRECT
  - DOMAIN-SUFFIX,localdomain,DIRECT
  - DOMAIN-SUFFIX,home.arpa,DIRECT
  - IP-CIDR,127.0.0.0/8,DIRECT,no-resolve
  - IP-CIDR,10.0.0.0/8,DIRECT,no-resolve
  - IP-CIDR,172.16.0.0/12,DIRECT,no-resolve
  - IP-CIDR,192.168.0.0/16,DIRECT,no-resolve
  - IP-CIDR,100.64.0.0/10,DIRECT,no-resolve
  - IP-CIDR,169.254.0.0/16,DIRECT,no-resolve
  - IP-CIDR,224.0.0.0/4,DIRECT,no-resolve
  - IP-CIDR6,::1/128,DIRECT,no-resolve
  - IP-CIDR6,fc00::/7,DIRECT,no-resolve
  - IP-CIDR6,fe80::/10,DIRECT,no-resolve
  # 远程规则集（按优先级依次匹配）
  - RULE-SET,direct_override,DIRECT
  - RULE-SET,proxy_override,PROXY
  - RULE-SET,direct,DIRECT
  - RULE-SET,proxy,PROXY
  # GeoIP 与最终兜底
  - GEOIP,CN,DIRECT
  - MATCH,PROXY
```

---

## 本地校验

每次修改规则后可以运行仓库内置脚本检查格式（GitHub Actions 也会在每次推送时自动检查）：

```bash
python3 scripts/validate.py
```
