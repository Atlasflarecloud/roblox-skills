# Roblox Game Dev & 3D Modeling Skills

个人沉淀的 **Roblox Studio + Luau + Rojo + Blender 3D 建模 + Open Cloud 发布** 全链路 Agent Skills 与实战经验库，蒸馏自多款完整 Roblox 实战项目（《转刀大师》《暮色尸潮》《洛克王国：世界 / LuminaPals》与 AI 角色建模管线）。

---

## 一、Skills 目录总览

### 1. 跨项目通用核心 Skills
| Skill | 适用场景 | 路径 |
| :--- | :--- | :--- |
| **`roblox-game-lessons-and-patterns`** | 15 大线上/Studio 高频致命坑速查、6 大可复用成功架构蓝图、Bug 深度复盘、自动循环依赖与静态审计脚本 | [skills/roblox-game-lessons-and-patterns](skills/roblox-game-lessons-and-patterns/SKILL.md) |
| **`roblox-rojo-workflow`** | Rojo 项目初始化与安全配置、目录分层、服务端权威红线、分阶段 MVP 开发与构建汇报规范 | [skills/roblox-rojo-workflow](skills/roblox-rojo-workflow/SKILL.md) |
| **`roblox-opencloud-publish`** | 零 Cookie 跨平台自动打包发布 `.rbxl`、通过 `thumbnail-personalization-api` 上传 1:1 图标与 16:9 缩略图及权限阻塞排查表 | [skills/roblox-opencloud-publish](skills/roblox-opencloud-publish/SKILL.md) |
| **`github-rojo-upload`** | Rojo 现烤 `.rbxl` + `src/` 同步上传 GitHub、Syncback 回收与版本 Tag 发版流程 | [skills/github-rojo-upload](skills/github-rojo-upload/SKILL.md) |

### 2. 开放世界 & 3D 建模专项 Skills
| Skill | 适用场景 | 路径 |
| :--- | :--- | :--- |
| **`luokewangguo-world-pipeline`** | 开放世界 8 大生态区 Blender 三阶段空间构图、自动分块 GLB + JSON Manifest 材质还原、33 精灵 GLB 一键归档、AAA 模态互斥与零相机篡改视听打磨 | [skills/luokewangguo-world-pipeline](skills/luokewangguo-world-pipeline/SKILL.md) |
| **`zhuandao-blender-map-character-pipeline`** | Blender 420×420 地图 & 怪物/Boss 建模到 Studio 导入防坑（4 studs 实体地表、去凸包空气墙、Clay 验收、防背对与 V2 6 骨骼/空 Animator 陷阱） | [skills/zhuandao-blender-map-character-pipeline](skills/zhuandao-blender-map-character-pipeline/SKILL.md) |
| **`zhuandao-asset-dvc-workflow`** | DVC + MinIO 大资产分离管理、音频/贴图 `rbxassetid://` 映射与 Blender 单材质拆分防发灰规范 | [skills/zhuandao-asset-dvc-workflow](skills/zhuandao-asset-dvc-workflow/SKILL.md) |

### 3. 游戏数值、性能、联调与协作 Skills
| Skill | 适用场景 | 路径 |
| :--- | :--- | :--- |
| **`zhuandao-balance-ai-playtest`** | 反后期无敌数值曲线、Boss 差异化三拍破甲机制与 900 局 AI 压测看板门禁 | [skills/zhuandao-balance-ai-playtest](skills/zhuandao-balance-ai-playtest/SKILL.md) |
| **`zhuandao-perf-cleanup-audit`** | Roblox 发布卡顿轻量化排查（LOD、`DoubleSided`、物理宽相）与白名单保护冗余资产清理 | [skills/zhuandao-perf-cleanup-audit](skills/zhuandao-perf-cleanup-audit/SKILL.md) |
| **`zhuandao-playtest-mcp`** | Rojo + Roblox Studio 官方 MCP + Blender MCP 三端联调与全自动拉起试玩巡检 Output | [skills/zhuandao-playtest-mcp](skills/zhuandao-playtest-mcp/SKILL.md) |
| **`zhuandao-code-architecture-qa`** | 双端源码架构边界、Rojo Syncback 干跑与提交前静态 QA 门禁 | [skills/zhuandao-code-architecture-qa](skills/zhuandao-code-architecture-qa/SKILL.md) |
| **`zhuandao-workbench-sync`** | 全资产工作台时间轴、音频/图标/3D 模型映射同步与验收 | [skills/zhuandao-workbench-sync](skills/zhuandao-workbench-sync/SKILL.md) |
| **`zhuandao-git-release-collab`** | Git / DVC 协同开发、分支交接、`assets.dvc` / `project_updates.json` 冲突解决与打 Tag 发版 | [skills/zhuandao-git-release-collab](skills/zhuandao-git-release-collab/SKILL.md) |

---

## 二、深度实战经验文档（`experiences/`）

- [dusk-horde-project-experience.md](experiences/dusk-horde-project-experience.md) — 《暮色尸潮》18 条 FPS/塔防/第一人称 Viewmodel/DataStore 并发锁/防御设施实战复盘
- [dusk-horde-project-rules.md](experiences/dusk-horde-project-rules.md) — 游戏工程质量与服务端安全红线 + 9 步固定开发流程
- [ai-character-modeling-charter.md](experiences/ai-character-modeling-charter.md) — AI 角色建模管线系统总纲（9 大质量红线 + M1→M6 阶段门禁与五视图/掠射光验收）
- [blender-to-roblox-export-guide.md](experiences/blender-to-roblox-export-guide.md) — Blender → Roblox Studio 自动化导出与 MCP/官方插件搭配指南

---

## 三、如何安装使用

将 `skills/` 下需要的目录复制到对应 AI 工具的 Skills 目录即可自动生效：

- **Antigravity / Gemini 全局**：`~/.gemini/config/skills/`
- **通用 `.agents` 全局**：`~/.agents/skills/`
- **Cursor 全局**：`~/.cursor/skills/`
- **单项目生效**：`<你的项目根目录>/.agents/skills/`

示例（Windows PowerShell 一键安装全部核心 Skills 到 Antigravity 全局）：
```powershell
git clone https://github.com/Atlasflarecloud/roblox-skills.git
Copy-Item -Recurse -Force .\roblox-skills\skills\* "$env:USERPROFILE\.gemini\config\skills\"
```
