---
name: zhuandao-blender-map-character-pipeline
description: Blender 3D 地图与角色/怪物建模到 Roblox Studio 导入全流程防坑规范（尺度比例、零空气墙/防掉地底代理碰撞、防发灰/白史莱姆着色、Clay 多视图验收、防背对朝向、V2 6 骨骼 Motor6D 动画与空 Animator 陷阱）。
---

# zhuandao Blender Map & Character -> Studio Pipeline

## Trigger

- 在 Blender 新建/精修 420×420 地图、建模/重建怪物或 Boss、导出 `.glb`/`.fbx` 导入 Roblox Studio，或排查地图空气墙、掉地底、台阶上不去、材质发灰/白光、怪物背对或僵直平移无动作。

## Part A: 420×420 地图建模与防坑铁律

1. **尺度与布局红线**：
   - 以标准角色身高（R6 `5 studs`，R15 `5.0~5.5 studs`）校准建筑、门洞、道具与主干道（宽 `12~16 studs`），杜绝场景空旷或建筑过矮。
   - 四周高山/悬崖必须完全合围防越界，且**不侵占** `420×420` 核心可玩面积；中央 Boss 决战圈保留 `R=64` 净空。
   - 地形起伏高差需视觉清晰（> `2 studs`，避免 `<0.5 stud` 沦为大平地）；列车轨道中心线两侧 `12~14 studs` 内禁放广告牌、树木、岩石或石栏。
2. **零空气墙 & 防掉地底碰撞**：
   - **禁止**让薄壳 `Terrain_Ground` `MeshPart` 承担角色承重（`PreciseConvexDecomposition` 易留缝隙导致掉入地底）；必须在 `Arena.Ground` 铺设 **4 studs 厚原生 `Part` 实体主地表**。
   - **禁止**对多岛屿合并大跨度 `MeshPart` 开启 `CanCollide`（会生成 VHACD 凸包空气墙、封死门洞并致箱子浮空）；一律关闭视觉网格碰撞，由 `*MapBuilder.luau` 生成原生 `Part` 精准代理碰撞与平滑斜坡。
   - **无跳跃怪可达性**：台阶单级高差须 `≤ 1.2 studs`（史莱姆等矮怪需 `0.42 stud` 环绕微台阶），确保全物种可登高台/祭坛。
3. **材质与防发灰/白光**：
   - 导出前必须走 `export_*_roblox_ready.py` 按单材质拆分并打包 8×8 sRGB PNG；水体/河面禁止过曝自发光白光。
4. **交图前强制双层巡检**：
   - 本地先跑 `python tools/audit_maps_static.py`；
   - Studio Play 中运行 `/audit all` 与 `/audit walk`（真实 `Humanoid` 跑图机器人），确认穿模、空气墙与路径阻挡清零。

## Part B: 角色/怪物建模与 V2 6 骨骼动画铁律

1. **先结构验收、后加材质装饰**：
   - 必须联合阅读用户提供的全部多视角参考图（正/侧/45°/背），先输出 **Clay 多视图（5/9 视图）** 验收轮廓、头身比与五官体积；未过关前**禁止**堆 Subdivision/Smooth 掩盖或提前加头发/装饰。
   - 锁定游戏目标画风（卡通/Q 版/风格化），严禁用基础几何体硬拼写实真人人脸；高写实人头改用外部专业高模或 DECA 基底再精修。
2. **防玻璃材质导入变纯白**：
   - Blender `Transmission` 玻璃材质若 `Base Color=(1,1,1)`，在 Studio 会显示纯白（如白史莱姆）；导出脚本须直接写入目标物种凝胶色，并在 `MonsterTemplate.luau` 做物种着色兜底。
3. **一次性根治「背对玩家」与「僵直平移、腿不动」**：
   - **朝向矫正**：glTF `+Z` 经 Roblox 导入转 `-Z` 时易多旋 180°；在 `MonsterTemplate.luau` 统一用 `VisualRoot` + `Motor6D(RootJoint)`，写入 `RootJoint.C1 = CFrame.Angles(0, math.pi, 0)` 统一矫正为面向 `-Z`，严禁散改子部件角度。
   - **V2 6 骨骼拆分**：通过 `tools/blender/export_articulated_monsters_roblox_ready.py` 按顶点权重拆分可动肢体并用 `Motor6D` 装配（`tools/blender/studio_setup_all_monsters_v2.luau`），严禁用 `WeldConstraint` 焊死整模。
   - **致命红线 — 严禁挂载空 `Animator`**：当怪物无云端 `WalkAnimId`/`AttackAnimId` 时，**绝不能在 `Humanoid` 下保留空 `Animator`**，否则引擎每帧覆盖归零 `Motor6D.Transform`，导致四肢锁死只剩平移！
   - **防复制竞态**：`MonsterTemplate` 显式设 `Humanoid.RigType = R6`，`MonsterAnimationController` 出生前 `1.5s` 自动热补绑后到的 `Left/Right Hip` 与 `Shoulder`；测试时在 Studio **Client 视角**查看 `[MonsterAnimDiag]` 日志确认。
4. **替换资产必须清旧同步**：
   - 更新同族怪物/地图精模前，先通过 Studio MCP 精准删除 `ServerStorage` 对应旧模型（避免新旧混装），并把新 `.glb` 同步进 HTML 资产工作台验证预览。
