# 小熊油耗油价 · Home Assistant

从[小熊油耗全国省级油价表](https://www.xiaoxiongyouhao.com/fprice/)读取真实油价的 Home Assistant 自定义集成。

## 功能

- 配置时从 31 个省级地区中选择，不写死地区。
- 提供 92#、95# 汽油和 0# 柴油价格。
- 每 3 小时协调更新一次，所有实体共用一次网络请求。
- 提供数据日期、上次调价、下次调价、源站状态和诊断信息。
- 网络或解析失败时实体变为不可用，不沿用或伪造错误价格。
- 不创建 98# 实体，因为源站不提供该数据。

## 实体

| 实体 ID | 内容 |
| --- | --- |
| `sensor.you_jie_92` | 92# 汽油价格 |
| `sensor.you_jie_95` | 95# 汽油价格 |
| `sensor.you_jie_0` | 0# 柴油价格 |
| `sensor.you_jie_info` | 地区、数据日期和下次调价 |

## 通过 Marketplace 或 HACS 安装

1. Home Assistant 2026.11 及以上：打开 设置 → Marketplace（应用市场）；旧版使用 HACS → 集成。
2. 在菜单中选择“自定义存储库”。
3. 添加 `https://github.com/mctds/ha-you-jie-xiaoxiong`，类别选择“集成”。
4. 安装“小熊油耗油价”并重启 Home Assistant。
5. 在“设置 → 设备与服务 → 添加集成”中搜索“小熊油耗油价”。
6. 从下拉列表选择需要的省级地区。

如需替换旧版 `you_jie`，请先备份 `/config/custom_components/you_jie`，再由 Marketplace 或 HACS 安装本仓库。

## 手动安装

将 `custom_components/you_jie` 复制到 Home Assistant 的 `/config/custom_components/` 后重启。

## 数据说明

数据归小熊油耗及其权利人所有。源站说明价格由车友录入数据统计生成；使用本集成时应遵守源站的数据使用政策与权益声明。

本项目与小熊油耗、Home Assistant 官方均无隶属关系。
