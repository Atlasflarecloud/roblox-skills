---
name: luokewangguo-world-pipeline
description: >-
  《洛克王国：世界（LuminaPals）》开放世界抓宠游戏专属建模与开发工作流。覆盖 Blender
  多阶段开放世界空间构图、自动分块 GLB + JSON Manifest 材质还原导出、33 只 3D 精灵 Studio
  一键归档、单 Place 空域隔离架构、服务端无环防丢档生命周期与零篡改原生相机的高表现力 UI/VFX/SFX 规范。
---

# 洛克王国（LuminaPals）开放世界建模与开发 Skill

本 Skill 沉淀自《洛克王国：世界（LuminaPals）》完整开放世界项目的 **Blender 8 大生态区建模管线**、**GLB 自动分块与材质还原导出系统**、**33 精灵 GLB 资产归档流程**以及 **Roblox Luau + Rojo 双端工程规范**。

---

## 一、项目基础配置与目录约定

- **Rojo 同步端口**：`34872`（`default.project.json`，仅映射 `Shared` / `Server` / `Client`，严禁覆写 `Workspace` / `Lighting`）。
- **核心目录结构**：
  - `src/shared/Config/`：冻结配置唯一数据源（`GameConfig`、`WorldConfig`、`PetConfig`、`BattleConfig`、`StoryConfig`、`HomesteadConfig`、`KingsRoadConfig`、`PetProgressionConfig`、`AudioConfig`、`CartoonUICatalog`、`SkillIconCatalog`）。
  - `src/shared/Templates/`：原生程序化场景、派对赛道与精灵兜底模型。
  - `src/server/`：12 个服务端权威服务，全部在 `init.server.luau` 通过回调表注入，严禁循环 `require`。
  - `src/client/`：23 个客户端控制器与 UI 模块，全部通过 `safeInit`（`xpcall`）隔离启动。
  - `scripts/<region>/`：各生态区 Blender 模块化建模与 Roblox GLB 导出脚本。
  - `scripts/pets/setup_pet_models_in_studio.luau`：33 精灵 GLB Studio Command Bar 一键归档脚本。
  - `resource-hub/`：本地 Three.js 3D 资产与宠物模型预览工作台。

---

## 二、Blender 开放世界多阶段建模与空间构图铁律

### 1. 三阶段锁版开发（动工前强制备份）
每次大型场景重构必须按阶段独立另存 `.blend` 快照，绝不覆盖上一稳定版：
1. `*_backup_before_refactor.blend`：改造前完整备份。
2. `*_stage1_spatial_locked.blend`：**只做空间松绑、地形基底、核心体块与远景纵深**，严禁提前堆砌细碎表面装饰。
3. `*_stage2_castle_atmosphere.blend`：建筑结构精修、门窗廊柱与光照氛围。
4. `*_stage3_prosperous_kingdom.blend`：室内大厅、差异化商业街外摆、可登乘交通工具与交互地标。

### 2. 五级纵深防拥挤构图规范
- **`H0` 核心地面**：中轴地标严格共线（如喷泉 → 初始祭坛 → 穹顶），内庭净宽充足无压迫感。
- **`H1` 缓冲与弧形动线**：摒弃纯圆柱底座与直线机械复制商铺；采用不规则自然草坡台地与弧形石板街，每栋商铺赋予独立面宽（`0.86×~1.26×`）、进深、屋脊高度与 `8°–13°` 微偏转。
- **`H2` 中转平台与水景**：采用对称折返式宽石阶（宽 `≥ 7m`，支持多名玩家带宠并排通行）与弧形水池瀑布衔接，台阶全程实心落地零悬空。
- **`H3` 主体高台**：城堡/神殿退后抬高坐落于自然山丘坡地之上，拆除多余侧翼连拱墙恢复主楼紧凑轮廓。
- **`L2 / L3` 交错远山 + 夹层云团 + V 字留白**：严禁贴背尖锥山压迫主体；`L3` 远山峰对准 `L2` 山鞍交错排布，主楼正后方留出干净的 **V 字形天空缺口**，并在 `L2`/`L3` 夹层布置低面数 3D 云团建立空气透视。

### 3. 可交互建筑与相机净空红线
- **传送门零挡门**：禁止用 360° 完整圆环或背板切割门洞；一律使用 **180° 半圆上拱券 + 净空门洞**，收费/充能石台侧置右前方导引线旁。
- **可步行登乘载具/室内大厅**：登船口与舷梯宽 `≥ 4m`、缓坡无断层；甲板上方气囊/顶棚保持 **≥ 7.4m 净空**，确保 Roblox 第三人称相机旋转零遮挡。
- **单生态区脚本标准化结构**：
  - `lib_<zone>.py`（通用材质/几何辅助库）
  - `p1..p4`（分 Pass 构建地形 → 核心地标 → 建筑设施 → 玩法/密度道具）
  - `p5_render`（固定多视角 EEVEE 渲染验收）
  - `export_<zone>_to_roblox_glb.py`（自动分块 GLB 导出）

---

## 三、Blender → Roblox 自动分块 GLB 与材质还原管线

参考实现：`scripts/amusement_park/export_park_to_roblox_glb.py`（其余 6 个区域同构）。

1. **统一比例与单 Place 远距空域隔离**：
   - `SCALE_STUD_PER_M = 2.80`（Blender `1m = 2.8 studs`）。
   - Blender `(X, Y, Z)` 转 Roblox Studs 坐标：`[X * s, Z * s, -Y * s]`，尺寸 `[sizeX * s, sizeZ * s, sizeY * s]`。
   - 各生态区分配独立世界原点 `ROBLOX_ORIGIN`（如游乐园 `[-4200, 0, 0]`），配合 `Workspace.StreamingEnabled` 实现单 Place 无切服传送且互不渲染干扰。
2. **按 `(SOLID/NOCOL, MaterialName)` 分组 + 空间网格自动切片**：
   - 导出前固定 `frame_set(1)` 锁定中性姿态；
   - 装饰/海面/云团/瀑布/彩旗/玻璃罩自动归类 `NOCOL`，可行走地形/桥面/建筑归类 `SOLID`；
   - 地形按面法线与高度自动拆材质（例：`n.z < 0.72` → 岩壁，`c.z < 1.85` → 沙滩，其余 → 草地）；
   - 使用 `split_bm_by_max_tris(max_tris=15500, max_span=480.0)` 按 XY 空间格网切片，严格守住 Roblox 单 `MeshPart` 面数（`≤ 20,000`）与尺寸跨度上限。
3. **动态旋转体局部枢轴导出**：
   - 摩天轮转盘等运行时旋转组件设置 `is_local_pivot = True`，在局部枢轴 `(0, 0, 0)` 坐标系导出，进 Roblox 后原位自转零偏心抖动。
4. **JSON Manifest + `MAT_ROBLOX_META` 精准还原**：
   - 导出同时写入 `*_manifest.json`，记录每个分块的 `sRGB`、`Roblox Material`（Grass/Sand/Slate/Glass/Neon/Cobblestone/WoodPlanks 等）、`Alpha`、发光标志、碰撞标签与 `target_center_studs`/`target_size_studs`，彻底根治导入发灰与坐标漂移。

---

## 四、33 只 3D 精灵 GLB 一键归档流程

1. 在 Roblox Studio 点击 **Import 3D**，批量导入 `exports/pet_glb/` 下的全部 33 个 `.glb` 到 `Workspace`。
2. 确认已连接 Rojo Sync（`ReplicatedStorage.Shared` 已就绪）。
3. 在 Studio Command Bar 执行 `scripts/pets/setup_pet_models_in_studio.luau`：
   - 自动按 `PetConfig.modelKey`（含御三家旧文件名兼容映射）归一化命名；
   - 递归将全部子 `BasePart` 设为纯视觉零物理开销（`Anchored=true, CanCollide=false, CanTouch=false, CanQuery=false, Massless=true`）；
   - 移入 `ReplicatedStorage.PetModels` 并打印 `ready / totalExpected` 核对清单。

---

## 五、双端玩法、UI 与视听手感工程红线

### 1. 服务端无环 DAG 与 3 步防丢档退服
- 所有 12 个服务统一在 `src/server/init.server.luau` 通过回调表组装，绝不互相 `require`。
- `Players.PlayerRemoving` 必须严格按以下顺序执行，根治 LIFO 清理丢档：
  1. `BattleService.ClearPlayer` & `PvPService.ClearPlayer`（先把活跃战斗血量写回 `ProfileService`）；
  2. `ProfileService.RemovePlayer`（触发 `beforeSave` 回调导出 `HomesteadService` / `AmusementParkService` 快照并同步落盘 `PlayerDataStore`）；
  3. 清理其余全部业务服务内存表。
- `game:BindToClose` 调用 `ProfileService.SaveAllSync()` 兜底关服落盘。

### 2. 客户端隔离启动、AAA 模态互斥与剧情门禁
- `src/client/init.client.luau` 中所有 23 个控制器必须经 `safeInit`（`xpcall`）独立初始化。
- **统一模态互斥**：任意全屏面板打开时必须调用 `closeAllModals(except)` 关闭其他面板；按 `Esc` 走 `closeTopmostModalOnEsc()` 栈式关闭。
- **主线解锁门禁**：HUD 入口与快捷键统一包裹 `guardFeature(featureId, fn)`，未解锁功能禁止打开并触发 `MainHUD.PulseLockedFeature` 抖动提示。

### 3. 零篡改原生相机下的高表现力演出规范
- **严禁篡改 `Workspace.CurrentCamera` / `CameraType`**；所有表现依靠 3D 实体轨迹动画、角色肩部 `Motor6D.Transform` 与屏幕空间 UI 完成：
  - **SFX 对象池**：统一走 `AudioConfig.SFX` + `SFXController` 12 通道 2D 池（带随机微音高与同帧防爆音节流），只使用实机验证 `IsLoaded == true` 的公共资产 ID。
  - **切宠仪式感**：背包/图鉴按精灵 `def.elementColor` 动态切换渐变底色，`0.72 -> 1.0` 弹性跳入 + 白光闪帧。
  - **战斗节奏**：施法期自动隐操作栏并切顶部单行技能播报条；入战抛球破光召唤；命中执行四段节奏（蓄力 → 冲刺命中 → `0.16s` 本地 `Highlight` 白闪 + 地面气浪 + 粗描边弹跳伤害字 → 后跳归位 + 绿色回能浮字）。
  - **星盘抬手姿态**：打开星盘（`G`）时插值本地角色右肩 `Motor6D.Transform`（兼容 R6/R15），关闭时双向弹性收回。

### 4. Studio 专属调试聊天指令（仅 `IsServer() and IsStudio()` 启用）
- 资源与进度：`/boost`（发放金币/经验/魔力球）、`/unlockall`（解锁全部剧情功能）、`/storynext`（推进主线一步）、`/night`（切换星光夜/晴空日）、`/save`（手动触发云端存档）。
- 全图直达传送：`/castle`、`/forest`、`/village`、`/wind`、`/park`、`/tnt`、`/spa`、`/home`、`/arena`、`/lake`、`/snow`、`/party`。
