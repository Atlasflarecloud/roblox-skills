---
name: zhuandao-code-architecture-qa
description: zhuandao（《转刀大师》）源码架构、模块边界、协作红线、Rojo Syncback 与提交前静态/构建验收清单。
---

# zhuandao Code Architecture & QA

## Trigger

- 修改 `src/` 玩法/UI/配置/音频/多语言/地图逻辑、执行 Rojo Syncback、或做合前检查与联调排障。

## Architecture & Ownership

- `src/shared`：双端共享模块；数值与开关集中在 `src/shared/Config/*`（不要在多个文件各改一份）。
- `src/server`：战斗服权威逻辑；地图由 `ArenaBuilder` / `FrostfallMapBuilder` + `MapPoolService` 运行时生成，Workspace 不作为源码入库。
- `src/client`：战斗服客户端 UI 与反馈（含 `AudioAuditionPanel`、`PlayerStatsPanelController`、`DebugCommandClient`、`FrostfallClientController`、`IceSlideController`）。
- `src/lobby_server` / `src/lobby_client`：独立大厅工程（`lobby.project.json`）；线上多 Place 发布前须确认 `LobbyConfig.PLACE_IDS` 已填入真实 Place ID（非 `0`）。
- 音频架构：依赖 `SoundService.ZhuandaoBgmGroup` / `ZhuandaoSfxGroup`（由 Rojo 工程声明）及 `src/shared/AudioMixer.luau` / `AudioMusic.luau` / `AudioUi.luau`。

## Collaboration Red Lines

- **禁止**在 Studio 内直接改脚本当最终源码而不回写 `src/`。
- **禁止**在已连 Rojo 的 place 中手动再复制一套 `Server` / `Client` 脚本。
- **Rojo Syncback（从 Studio 回收改动）**：使用专用 `syncback.project.json`，且**必须先干跑预览**，严禁用过期 `.rbxl` 执行 syncback：
  ```powershell
  rojo syncback syncback.project.json --input <latest.rbxl> --dry-run --list -y
  ```

## Validation & QA Commands

- **Rojo 构建验证**（战斗 / 大厅）：
  - `rojo build default.project.json -o zhuandao_release.rbxl`（注意：若不打算提交新 `.rbxl.dvc`，试玩请输出到 scratch 或 `dvc checkout` 还原）
  - `rojo build lobby.project.json -o lobby.rbxl`
- **项目静态验收脚本**（按改动范围执行）：
  - 地图/事件改动：`python tools/audit_maps_static.py`
  - 大厅/多语言改动：`python tools/verify_lobby_and_i18n.py`
- **局内调试入口**：按 `F2` 呼出快捷测试条或在聊天输入 `/cmd`；按住 `Tab` 查看实时属性面板。
- **AIKC 收尾门禁**：非只读任务必须运行 `node ai-knowledge/scripts/code-review.cjs`、`node ai-knowledge/scripts/knowledge-check.cjs`、`node ai-knowledge/scripts/human-docs-check.cjs` 等适用门禁。
