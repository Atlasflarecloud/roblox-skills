---
name: zhuandao-asset-dvc-workflow
description: 管理 zhuandao 的大资产（DVC + MinIO）、音频/贴图 rbxassetid 映射与 Blender 到 Roblox Studio 的 3D 建模导出导入规范。
---

# zhuandao Asset, DVC & Blender Pipeline

## Trigger

- 新增/修改/删除 `assets/` 或 `.rbxl`/`.rbxm`、解决 `assets.dvc` 冲突、替换音频/贴图资源、或使用 `tools/blender/` 生成并导入 3D 模型。

## DVC + MinIO Rules

- **存储分离**：GitHub 仅存 `src/`、文档配置与 `.dvc` 指针；大二进制统一走 DVC → MinIO（`s3://game-assets/zhuandao/dvc`），严禁将未纳管大文件直接 `git add`。
- **推送铁律：先 `dvc push`，再 `git push`**：
  ```powershell
  .\tools\dvc_sync.ps1 -Mode push
  git commit -m "update: ..."
  git push
  ```
- **凭证安全**：永远用 `dvc remote modify --local` 写入 `.dvc/config.local`（已被忽略），严禁写入 `.dvc/config` 或提交密钥。
- **`assets.dvc` 多人冲突标准解法**：
  1. `git checkout --theirs assets.dvc && dvc pull`
  2. 将本地新增/修改的文件放回 `assets/`
  3. `dvc add assets && dvc push && git commit`
- 连通性检查：`curl -i https://minio.atlasflare.top/minio/health/live`（期望 `200`）；状态检查：`dvc status` / `dvc status -c`。

## Audio & Texture Asset Rules

- Rojo 只同步 `src/` 与 `SoundService` 混音组，**不会自动上传 `assets/`** 到 Roblox。
- 本地替换音频/贴图后，需上传 Roblox 拿到新 `rbxassetid://`，通过 `tools/apply_audio_ids.py` / `src/shared/Config/AudioConfig.luau` 更新映射；确保 Roblox 资产对团队/目标账号开放权限，否则伙伴 Studio 静音或贴图空白。

## Blender -> Roblox Studio 3D Pipeline

- 批量生成脚本：`blender --background --python tools/blender/build_all_roblox_assets.py`（雪原村落见 `tools/blender/frostfall_village/`；主废墟地图 V7 见 `tools/blender/build_full_arena_map.py` + `tools/blender/export_ruins_roblox_ready.py`），公共校验库为 `tools/blender/roblox_export_utils.py`。
- **防发灰与单材质拆分铁律**：导出 Roblox 地图 `.glb` 前必须通过 `export_ruins_roblox_ready.py` / `export_roblox_ready.py` 按材质拆分单材质 `MeshPart` 并为纯色材质打包 8×8 sRGB PNG（同时保留地表 2048×2048 烘焙贴图），否则 Studio 3D Importer 会丢失材质颜色发灰且无法对窗/灯/屏幕应用原生 `Neon` 发光。
- **格式选择**：静态场景/道具用 `.glb`，角色/骨骼/分层服饰用 `.fbx`（导出 FBX 时取消 `Add Leaf Bones`，骨骼缩放 `1.0`）。
- **Studio Import 3D 核对**：`Scale Unit = Stud`（1 Blender Meter = 1 Stud）、`World Forward = Front`、`World Up = Top`；导入 `modules` / `roblox_modules` 下 7 个 `.glb` 后，在 Studio 命令栏执行对应一键装配脚本（`tools/blender/studio_setup_ruins.luau` 入库 `ServerStorage.RuinsArena`；`studio_setup_frostfall.luau` 入库 `ServerStorage.FrostfallVillage`）。
- **面数与防空气墙碰撞**：单个 `MeshPart` ≤ `20,000` tris（推荐 ≤ `10,000`）；大跨度合模/植被/铁轨/底部敞开结构（塔吊、雨棚、可进入建筑外壳）关闭 `CanCollide`，交由 `ArenaBuilder.luau` / `FrostfallMapBuilder.luau` 生成 1:1 门洞与地面代理碰撞，杜绝凸包封门与空气墙。
