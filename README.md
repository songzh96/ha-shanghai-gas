# Shanghai Gas for Home Assistant（上海燃气）

<p align="center">
  <img src="custom_components/sh_gas/brand/icon@2x.png" alt="Shanghai Gas" width="112" height="112" />
  &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="assets/home-assistant-logo.png" alt="Home Assistant" width="112" height="112" />
</p>

上海燃气（支持浦东 `PD`、大众 `DZ` 等各营业所，登录后自动识别 `companyCode`）Home Assistant 自定义集成，支持自动识别图形验证码登录、可配置小时级定时刷新与初始化自动拉取。

> 本项目基于 [sunflyonbed/ha-sh-gas](https://github.com/sunflyonbed/ha-sh-gas) 进行增强与修复。

## 主要特性

- **完整天然气计量与阶梯数据**：
  - `本次用气量`（`m³`）
  - `年度累计用气量`（`m³`，属性附一/二/三档阶梯气价与上限）
  - `本次抄表读数`（`m³`，`TOTAL_INCREASING`，可直接接入 HA 能源面板）
  - `最近账单金额`（`CNY`，属性含完整历史账单与月度用气记录）
  - `余额`、`待缴金额`（`CNY`）
  - `最近账期`、`下次抄表日期`
  - `立即刷新数据` 按钮实体（随时手动触发刷新）
- **初始化即读数据 + 可配置定时更新**：
  - 添加集成与每次 HA 启动/重载时立即自动拉取一次最新数据；
  - 默认每 **6 小时** 定时更新，可在 **设置 → 设备与服务 → 上海燃气 → 配置** 中按小时自由调整（1～168 小时）。
- **兼容 HA 2026.x 传感器规范**：已修正 `GAS` / `MONETARY` 实体的 `state_class` 配置，无日志警告。

## 🤖 AI Agent 一键安装提示词

如果你正在使用 AI 编程助手（如 Antigravity、Claude Code、Cursor、Codex 等），可以直接复制下面的提示词发给 Agent，让它自动完成插件部署、本地 OCR 容器搭建与连通性验证：

```text
请帮我在 Home Assistant 中部署上海燃气集成 https://github.com/songzh96/ha-shanghai-gas ：

1. 将该仓库中的 `custom_components/sh_gas` 安装到我的 Home Assistant 配置目录 `/config/custom_components/sh_gas`（注意保持宿主机原有目录属主和权限，不要残留 macOS `._*` 文件）。
2. 检查我当前宿主机/NAS 是否已有可用的 ddddocr OCR 服务；如果没有，请在 Docker 中帮我部署一个轻量的 `ddddocr-api` 容器（使用 `python:3.11-slim` + `ddddocr==1.5.6` + `fastapi` + `uvicorn` + `python-multipart` + `opencv-python-headless`，设置 `restart: unless-stopped`，暴露一个空闲端口如 `8000`），提供 `POST /ocr` 接口：接收 `multipart/form-data` 的 `image`（base64 字符串）并返回 `{"code": 200, "message": "Success", "data": "<验证码>"}`。
3. 重启 Home Assistant 容器，确认 `sh_gas` 无报错加载，并在 HA 容器内做一次端到端测试：实际请求上海燃气图形验证码接口并发送到本地 OCR 接口验证能识别出 4 位验证码。
4. 完成后告诉我 OCR 接口地址，以及在 HA 界面（设置 → 设备与服务 → 添加集成 → Shanghai Gas）中需要填写哪些信息。全程不要在任何公开文件或日志里明文输出我的账号、户号或密码。
```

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
