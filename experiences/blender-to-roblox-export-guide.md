# Blender -> Roblox Studio 3D 建模与自动化导出指南

本目录提供一套专为本项目定制的 **Blender Python (`bpy`) 程序化建模与 Roblox 规范导出管线**，兼容 Blender 3.6 LTS ~ 4.3+。

---

## 一、脚本清单

| 脚本 | 生成的 3D 模型 | 输出路径 (`assets/blender_exports/`) |
| :--- | :--- | :--- |
| `nw_mountain_fortress_bridge.py` | 西北山地废墟（阶梯崖壁、山顶残破古堡、半圆石拱桥、东侧圆石广场、崖壁针叶松，分 5 个低面数 MeshPart） | `nw_mountain_fortress/` (`.blend` / `.glb` / `.fbx`) |
| `armored_train_and_tunnels.py` | 装甲火车头、装甲货运车厢、山体混凝土隧道口、平交道口红白警示栏杆 | `train_event/` (`.blend` / `.glb` / `.fbx`) |
| `explosive_oil_barrel.py` | 高危易爆红油桶（低面数 < 600 tris，带黄黑警示带与卷边） | `explosive_barrel/` (`.blend` / `.glb` / `.fbx`) |
| `build_all_roblox_assets.py` | 一键批量生成上述所有独立包 + 总览工程 `Arena_Assets_Showcase.blend` | `assets/blender_exports/` |
| `roblox_export_utils.py` | 统一缩放/轴向/法线/三角化/Smart UV/面数校验/GLB+FBX 导出工具库 | 公共模块 |

---

## 二、一键生成 3D 模型

安装 Blender 4.2 LTS（或 3.6 LTS+）后，在项目根目录执行：

```powershell
# 若 blender 已加入 PATH
blender --background --python tools/blender/build_all_roblox_assets.py

# 若使用默认安装路径（示例：Blender 4.2）
& "C:\Program Files\Blender Foundation\Blender 4.2\blender.exe" --background --python tools/blender/build_all_roblox_assets.py
```

导出后可在 `assets/blender_exports/` 中直接获得 `.blend`、`.glb` 和 `.fbx`。

---

## 三、导入 Roblox Studio 的避坑核对清单

1. **优先选择 `.glb`（静态场景/道具）**，角色/骨骼/分层服饰选 **`.fbx`**。
2. **Roblox Studio -> Avatar / Home -> Import 3D**：
   - `File Geometry` -> **Scale Unit**：设为 **`Stud`**（与脚本内 `1 Blender Meter = 1 Stud` 严格 1:1 对齐）。
   - `File Transform` -> **World Forward = `Front`**、**World Up = `Top`**。
   - **CollisionFidelity**：
     - `NW_MountainCliff`、`NW_StoneArchBridge`、`NW_BridgeRoundPlaza` 设为 **`PreciseConvexDecomposition`**（确保玩家可顺畅走过桥面、阶梯与拱洞下方）。
     - `NW_CliffPines` 等装饰树设为 `Box` 或关闭 `CanCollide`。
3. **面数与拓扑硬上限**：
   - 普通单个 `MeshPart` 严格 ≤ `20,000` 三角面（本脚本已自动三角化、重算外法线并打印面数体检日志）。
   - 若后续做**角色 / 分层服饰（Layered Clothing）**：必须使用 Roblox 官方 Cage 模板（InnerCage / OuterCage）与 R15 骨架，导出 FBX 时取消勾选 `Add Leaf Bones`，并保持所有骨骼缩放为 `1.0`。

---

## 四、推荐搭配的 Blender MCP、官方插件与 Skills

1. **Blender MCP（让 AI 直接实时操控你打开的 Blender 视口建模/修图）**
   - **`ahujasid/blender-mcp`**（最流行、社区最活跃，PyPI 已演进为 `mcp-for-blender`）：安装 `addon.py` 并在 Blender `N` 面板点击 `Start Server`（本地 `9876` 端口），在 MCP 配置中加入：
     ```json
     {
       "mcpServers": {
         "blender": {
           "command": "uvx",
           "args": ["mcp-for-blender"]
         }
       }
     }
     ```
   - **`RFingAdam/meshwire`**：专注深度建模、雕刻与多版本 Blender LTS 稳定性的独立 Blender MCP。
2. **Roblox 官方 Blender 插件（一键直传 Roblox Studio / Open Cloud）**
   - GitHub：`Roblox/roblox-blender-plugin`
   - 装好后在 Blender 右侧 `N` 面板 `Roblox` 页点击 `Install Dependencies` → 重启 → `Log in` 登录 Roblox 账号，即可跳过手动导入直接把选中模型同步上传到 Studio。
3. **配套 Agent Skill**
   - 社区 `blender-mcp` `SKILL.md`（教你配置好 MCP 后如何让 AI 遵循场景检查、材质节点、UV 与导出校验流程），也可把本目录 `roblox_export_utils.py` 里的规范固化为专属 `roblox-blender-pipeline` Skill。
