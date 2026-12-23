---
name: zhuandao-playtest-mcp
description: 拉取 zhuandao 最新代码与大资产、用 Rojo 热同步/烘焙，以及通过 Roblox Studio 官方内置 MCP 全自动拉起试玩并巡检 Output 报错。
---

# zhuandao Playtest & Roblox Studio MCP

## Trigger

- 用户要试玩最新代码/资源、排查旧 `.rbxl` 缺功能、或要求 AI 全自动打开 Studio 并启动 Play。

## Hard Rules

- `src/` 是唯一代码真相（战斗 `default.project.json` 端口 `34874`，大厅 `lobby.project.json` 端口 `34875`）；**禁止**直接把过期 `Place1.rbxl` 或未重烘焙的 `zhuandao_release.rbxl` 当最新版试玩。
- 试玩烘焙产物输出到会话 `scratch/` 目录，避免污染 DVC 纳管的 `zhuandao_release.rbxl` / `lobby.rbxl`。
- 不要在未获用户确认时强杀已有 Roblox Studio 进程。

## Standard Workflow

1. **同步代码与大资产**：
   - 执行 `.\tools\dvc_sync.ps1 -Mode pull`（等价 `git pull && dvc pull`），再用 `dvc status` 确认 `Data and pipelines are up to date.`。
2. **方式 A — 日常 Rojo 热同步**：
   - 战斗：`rojo serve default.project.json`（`34874`）；大厅：`rojo serve lobby.project.json`（`34875`）。
   - Studio 中点击 Rojo 插件 Connect，确认 `Shared`、`SoundService.ZhuandaoBgmGroup/SfxGroup`、`Server/Client`（或 `LobbyServer/LobbyClient`）完整且无双份脚本冲突。
3. **方式 B — 全自动烘焙 + 官方 MCP 启动 Play（免手动点 Connect/Play）**：
   - 烘焙最新地图到 scratch：`rojo build default.project.json -o <scratch>\zhuandao_playtest.rbxl`。
   - **Windows 拉起 Studio 关键经验**：直接 `Start-Process` 或 `& RobloxStudioBeta.exe` 会因父 shell 退出/Job Object 清理导致 GUI 进程被杀；必须用 **`Start-Process -Wait -FilePath "<RobloxStudioBeta.exe>" -ArgumentList '"<rbxl>"'`** 并以 **后台守护进程（`IsDaemon: true`）** 启动。
   - 调用 MCP `list_roblox_studios` 找到新实例 `studio_id` → 调用 `start_stop_play(is_start=true, studio_id=...)` → 调用 `get_console_output` 验证 0 报错。

## Official Roblox Studio & Blender MCP Setup (Windows)

- **Roblox Studio MCP**：
  - 在全局 `~/.gemini/config/mcp_config.json` 中使用官方包装脚本 `cmd.exe /c %LOCALAPPDATA%\Roblox\mcp.bat`（不要写死 `Versions\version-xxx\StudioMCP.exe`，避免 Studio 自动升级后失效）。
  - Studio 端开启/重连：**Assistant → `...` → Manage MCP Servers → Enable Studio as MCP server**（Rojo 已连不代表 MCP 已连，两者独立；MCP 掉线时先让用户在 Studio 勾选重连再调 `list_roblox_studios`）。
- **Blender MCP + Rojo 一键联调自检顺序**：
  1. 先查 `rojo serve` 守护进程是否已在 `34874`（战斗）/ `34875`（大厅）监听；
  2. 调 Roblox Studio MCP `list_roblox_studios` 验证 Studio 实例在线；
  3. 调 Blender MCP `get_addon_status` / `get_scene_info` 验证 Blender 插件已点击 Connect（未装 `uv` 时先检查 `uv --version`）。
  4. 按以上顺序一次性连通全部三端并汇报状态表，避免逐项反复询问。

## Known Pitfalls & Verified Fixes

- `execute_luau` 在 Edit 模式下请求 `http://localhost:34874/api/rojo`（`HttpService:GetAsync`）会阻塞超时，不要试图用它直连本地 Rojo；改用 `rojo build` + 打开新 `.rbxl`。
- Output 提示 `未检测到 ServerStorage.FrostfallVillage 精模，当前已回退到程序化方块预览图` 属正常降级（玩法完整）；需精模时导入 `assets/blender_exports/frostfall_village/modules/` 下 7 个 `.glb` 并运行 `tools/blender/frostfall_village/studio_setup_frostfall.luau`。
- 出现 `Infinite yield` / `不是有效成员`：先检查是否打开了旧 `.rbxl`、未 Connect Rojo、或场内存在手工与 Rojo 两套冲突脚本。
