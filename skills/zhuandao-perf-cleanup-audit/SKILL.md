---
name: zhuandao-perf-cleanup-audit
description: 排查 Roblox 发布后卡顿/掉帧并执行渲染与物理轻量化，以及在严格保护未开放关卡资产前提下，安全扫描并清理本地与 Roblox Studio 中的冗余旧文件/旧模型/旧音效。
---

# zhuandao Performance Lightweighting & Safe Asset Cleanup

## Trigger

- 用户反馈发布到 Roblox / 进入 Studio 后发卡掉帧、要求做轻量化优化，或要求检查并清理本地与 Studio 内无用模型、旧音效、过期快照与孤立脚本。

## Part A: Roblox 线上卡顿与轻量化排查清单（按收益排序）

1. **地图精模体量与 LOD（`RenderFidelity`）**：
   - 检查 `assets/blender_exports/**/*.glb` 的三角面数、网格数、贴图数与体积；
   - 确保静态/远景 `MeshPart.RenderFidelity` 设为 `Enum.RenderFidelity.Automatic` 或 `Performance`，避免整张 420×420 地图全距离硬渲最高精度。
2. **严禁全图一刀切 `DoubleSided = true`**：
   - 检查 `studio_setup_*.luau`、`*MapBuilder.luau`、`MonsterTemplate.luau`；仅对真正薄片（树叶、布料、旗帜、水面薄片）保留 `DoubleSided = true`，封闭建筑、地形与怪物实体一律改回 `false`，可显著降低移动端/中低配 GPU 片元负载。
3. **碰撞与物理宽相瘦身**：
   - 装饰性 `MeshPart` 与纯视觉部件统一关闭 `CanCollide`、`CanTouch`、`CanQuery`、`CastShadow`（小件），碰撞集中交由少量原生 `Part` 代理体承担。
4. **高频运行时开销检查**：
   - 确认特效走 `VfxUtil` 对象池（零每帧新建/销毁粒子）、怪物 AI 与客户端骨骼动画按距离分层降频、音频严格限制并发声道（≤6）与 Choke Group。

## Part B: 安全清理冗余文件与 Studio 旧资产流程

1. **全仓静态引用扫描（Windows PowerShell 防漏扫铁律）**：
   - **禁止**使用 `Select-String -Path "src\**\*.luau"`（PowerShell 5.1 中 `**` 不递归会漏扫子目录！）。
   - 必须用 `Get-ChildItem -Recurse` 扫描 `src/`、`tools/`、`*.project.json`、`tools/workbench/server.py` 与 `.dvc` 指针，交叉核对每个文件、音效、贴图和模型的真实引用状态。
2. **强制保留白名单（严禁误删）**：
   - **未开放但已规划使用的关卡地图、怪物/Boss 配置与精模**（如预留关卡数据）必须明确列入保留区；
   - 删除任何大资产、旧 `.rbxl` 快照或 Studio `ServerStorage` 对象前，先向用户展示「确认可删清单 vs 保留清单」，获确认后再执行。
3. **Studio 侧清理（优先官方 MCP）**：
   - 连接 Roblox Studio MCP 后，通过 `search_game_tree` / `inspect_instance` 定位 `ServerStorage` / `Workspace` 中的旧版过期模型，仅按精确名称逐一清理，严禁整文件夹清空。
4. **清理后必跑回归验收**：
   - `rojo build default.project.json -o <scratch>\verify_battle.rbxl`
   - `rojo build lobby.project.json -o <scratch>\verify_lobby.rbxl`
   - `python tools/audit_maps_static.py` 与 `python tools/verify_lobby_and_i18n.py`
   - 若涉及 `assets/` 删改，同步 `dvc add assets; dvc push` 并更新工作台计数。
