---
name: zhuandao-workbench-sync
description: 每次游戏更新（玩法机制、数值平衡、地图事件、局外循环、音频、图标/贴图、3D/程序化模型或工程工具）时，强制写入全资产工作台时间轴与机制总览（tools/workbench/project_updates.json），同步资产映射并启动验收。
---

# zhuandao Asset Workbench & Timeline Sync

## Trigger

- **每一次非只读游戏更新**收尾前，均须同步写入全资产工作台（`tools/workbench/`），尤其涵盖：
  1. 玩法机制、技能数值、关卡波次、怪物/Boss、装备/天赋/商店或 UI 交互迭代
  2. 新增/替换音频（`assets/audio/**/*.wav`、`AudioConfig.luau`、`FrostfallEventConfig.luau` 等）
  3. 新增/替换图标或图片（`assets/icons/ready_to_upload/*.png`、`assets/lobby/`、`assets/roblox_store/`、`IconAssetConfig.luau`）
  4. 新增/修改 3D 模型（`.glb`/`.fbx`/`.blend`/`.rbxm`/`.rbxl`）或纯 Luau 程序化模型（怪物/特感/Boss/兵器皮肤/灯笼/7 槽 3D 装备）
  5. 新增静态巡检脚本、Rojo 构建目标或工作台工具动作

## Sync Checklist

1. **写入更新时间轴与机制总览（`tools/workbench/project_updates.json`，每次更新必做）**：
   - 在 `timeline` 数组**最顶部（索引 0）**插入本次更新记录（字段：`id`、`date`、`version`、`commit`、`branch`、`category` [`gameplay`|`meta`|`map`|`asset`|`tooling`]、`title`、`summary`、`highlights[]`、`modules[]`），方便团队协作者按时间轴回溯演进。
   - 同步更新 `baseline`（`branch`/`commit`/`updatedAt`/`summary`）；若本次改动影响核心机制、数值表或修复了已知问题，同步更新 `kpis`、`mechanics` 对应章节与 `knownGaps`。
   - 也可在网页端「🕒 更新时间轴 → ＋ 记录本次更新」调用 `POST /api/timeline/add` 直接落盘。
2. **音频同步（`tools/workbench/server.py`）**：
   - 将新增 `.wav` 登记到 `AUDIO_FILE_TO_SLOT`（`文件名 -> (Luau 槽位, 中文说明)`）；如有新专题子目录，同步补齐 `classify_audio_folder()`。
   - 同步更新 `tools/audio_ids_template.json` 与 `src/shared/Config/AudioConfig.luau`（或对应地图配置），确认 `parse_active_luau_ids()` 能正确解析实时 `rbxassetid://`。
3. **图标与图片同步（`tools/workbench/server.py`）**：
   - 将新增图标登记到 `ICON_FILE_TO_KEY`（`文件名 -> (IconAssetConfig Key, 中文说明)`）；如有新目录，同步补齐 `classify_image_folder()`。
   - 同步更新 `tools/icon_ids_template.json` 与 `src/shared/Config/IconAssetConfig.luau`。
4. **3D 模型与程序化模型同步（`server.py` + `procedural_models.py`）**：
   - Blender 资产放入 `assets/` 时优先同目录同文件名保留 `.glb` 供网页实时 3D 预览；新增场景大类时更新 `build_inventory()` 的 `sub` 分组逻辑。
   - 纯 Luau 程序化模型变更（怪物进化/特感变体、关卡 Boss、兵器/皮肤、灯笼、7 槽 3D 装备）时，同步更新 `tools/workbench/procedural_models.py`（`STAGE_BOSS_PRESETS`、`BOSS_PRESETS`、`VARIANT_PRESETS` 等）。
5. **工具动作、DVC 纳管与启动验收**：
   - 新增工程脚本同步注册到 `server.py` 的 `/api/run-action` 与 `index.html` 的「构建与校验工具」页签。
   - 大二进制资产按 `zhuandao-asset-dvc-workflow` 执行 `dvc add assets` 与 `dvc push`（先 DVC 后 Git）。
   - 启动或重启本地工作台验收（默认端口 `34880`）：
     ```powershell
     python tools/workbench/server.py --port 34880
     # 或带自动开浏览器：.\tools\start_workbench.ps1 -Port 34880
     ```
   - 确认 `http://127.0.0.1:34880/` 页面加载正常，**时间轴顶部出现本次记录**，机制总览/3D 预览/音频/图标计数准确无报错。
