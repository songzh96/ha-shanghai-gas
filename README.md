# Shanghai Gas for Home Assistant（上海燃气）

<p align="center">
  <img src="custom_components/sh_gas/brand/icon.png" alt="Shanghai Gas" width="128" />
</p>

上海燃气（支持浦东 `PD`、大众 `DZ` 等各营业所，登录后自动识别 `companyCode`）Home Assistant 自定义集成，支持自动识别图形验证码登录、区分天然气账单与燃气保险账单、本地品牌图标展示、可配置小时级定时刷新与初始化自动拉取。

> 本项目基于 [sunflyonbed/ha-sh-gas](https://github.com/sunflyonbed/ha-sh-gas) 进行增强与修复。

## 主要特性

- **准确拆分用气账单与保险账单**：自动跳过「保险费」等非抄表账单对用气量/读数的干扰，同时独立提供 **燃气保险账单** 与 **保险账单状态** 实体（属性含账期、缴费截止日 `last_payday` 与未缴金额）。
- **完整天然气计量与阶梯数据**：
  - `本次用气量`（`m³`）
  - `年度累计用气量`（`m³`，属性附一/二/三档阶梯气价与上限）
  - `本次抄表读数`（`m³`，`TOTAL_INCREASING`，可直接接入 HA 能源面板）
  - `最近账单金额`（`CNY`，属性含完整历史账单与月度用气记录）
  - `余额`、`待缴金额`（`CNY`）
  - `最近账期`、`下次抄表日期`
  - `立即刷新数据` 按钮实体（随时手动触发刷新）
- **内置官方品牌图标**：自带 `brand/icon.png`、`brand/logo.png` 及 `@2x` 高清图，适配 Home Assistant 2026.3+ 本地自定义品牌图标。
- **初始化即读数据 + 可配置定时更新**：
  - 添加集成与每次 HA 启动/重载时立即自动拉取一次最新数据；
  - 默认每 **6 小时** 定时更新，可在 **设置 → 设备与服务 → 上海燃气 → 配置** 中按小时自由调整（1～168 小时）。
- **兼容 HA 2026.x 传感器规范**：已修正 `GAS` / `MONETARY` 实体的 `state_class` 配置，无日志警告。

## 安装

### 方式一：HACS / Home Assistant Marketplace 自定义仓库

1. 打开 Home Assistant 的 **Marketplace**（或 HACS）→ 添加自定义仓库。
2. 仓库地址填入：`https://github.com/songzh96/ha-shanghai-gas`
3. 类别选择 `Integration` → 搜索安装 **Shanghai Gas** 并重启 Home Assistant。

### 方式二：手动安装

将本仓库中的 `custom_components/sh_gas` 整个目录复制到 Home Assistant 配置目录的 `/config/custom_components/sh_gas`，然后重启 Home Assistant。

## 配置说明

在 Home Assistant 中进入：**设置 → 设备与服务 → 添加集成 → Shanghai Gas**

- **户号**：上海燃气户号（需已绑定到该手机号账号下）
- **手机号 / 密码**：上海燃气官网（`https://www.shgas.com.cn`）登录账号密码（保存时仅存 MD5 哈希）
- **OCR API 地址**：本地或局域网验证码识别接口（如 `http://127.0.0.1:8000/ocr`）
- **燃气公司代码**：保持默认即可，登录成功后会自动从上海燃气返回的 `accountList` 读取对应 `companyCode`
- **数据更新间隔（小时）**：默认 `6` 小时，后续可在集成「配置」里随时修改

### 配套本地 OCR 服务示例（Docker）

接口需支持 `POST /ocr`（`multipart/form-data`，提交 `image` base64 字符串，返回 `{"code": 200, "data": "ABCD"}`），可使用 [sml2h3/ddddocr-fastapi](https://github.com/sml2h3/ddddocr-fastapi) 或任意基于 `ddddocr` + `fastapi` 的轻量镜像部署在同一台 NAS 上。

## 隐私与安全

手机号、密码哈希、运行时 Token、户号与地址等敏感信息均不会写入传感器公开属性，诊断导出也会自动脱敏。
