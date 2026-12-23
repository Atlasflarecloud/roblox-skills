---
name: roblox-rojo-workflow
description: >-
  Standard phased development workflow for Roblox Studio + Luau + Rojo games.
  Use this skill whenever the user asks to initialize or connect a Rojo project,
  develop a Roblox game in phases, implement server-authoritative gameplay
  systems, or verify and report Roblox Luau iterations.
---

# Roblox Studio + Luau + Rojo 公共开发工作流

本 Skill 定义了本机所有 Roblox Studio + Luau + Rojo 游戏项目的通用开发规范、架构红线、构建验证步骤与交付汇报标准。

## 一、Rojo 环境初始化与连接流程

1. **检查工作区与 CLI**：确认 `rojo --version` 可用，检查项目根目录是否已有 `default.project.json`。
2. **安全配置 `default.project.json`**：
   - 仅映射代码目录（`ReplicatedStorage.Shared` → `src/shared`、`ServerScriptService.Server` → `src/server`、`StarterPlayer.StarterPlayerScripts.Client` → `src/client`）。
   - 在各服务上显式设置 `"$ignoreUnknownInstances": true`，**移除默认模板中的 `Workspace` / `Lighting` 覆写块**，避免覆盖 Studio 场景中已有的地图、光照或模型。
   - 若用户指定端口，写入 `"servePort": <port>` 持久化默认端口。
3. **启动同步服务**：
   - 在 Windows 上，为了让宿主机上的 Roblox Studio 能够访问本地端口，以守护进程模式在沙箱外启动 `rojo serve`（`BypassSandbox: true`, `IsDaemon: true`），并向用户确认监听地址与端口。
4. **严格保护映射**：进入后续开发阶段后，**禁止擅自修改 `default.project.json` 既有映射**、禁止重建项目或删除无关文件。

## 二、每阶段开发前必检（Pre-Flight Check）

编写任何新功能前，必须先完整阅读现有关键代码，禁止凭记忆猜测：

1. `default.project.json`
2. 服务端与客户端启动入口（`src/server/init.server.luau`、`src/client/init.client.luau`）
3. 共享配置目录（`src/shared/Config/*.luau`）
4. 本阶段需要复用或扩展的既有模板、服务端服务与客户端控制器

目标：优先复用既有配置、刷新点、伤害/状态接口与 HUD，坚持**最小范围修改**。

## 三、目录分层与职责规范

| 目录 | 命名约定 | 职责边界 |
| :--- | :--- | :--- |
| `src/shared/Config/` | `*Config.luau` | 集中管理数值、上下限、Attribute/Remote 键名、配色；使用 `table.freeze`，作为双端唯一数据源 |
| `src/shared/` | `*Template.luau` | 纯原生 `Part` / `WedgePart` 低多边形积木模型构建与克隆；不依赖未导入外部资产或收费模型 |
| `src/server/` | `*Service.luau` | 权威状态、刷怪、轨迹重建与扫掠命中、伤害结算、经验升级、拾取状态锁与调试接口 |
| `src/client/` | `*Controller.luau` / `*HUD.luau` | 视觉旋转、动画、轻量受击反馈、HUD 实时绑定与交互 UI |

## 四、核心架构、安全与性能红线

### 1. 服务端权威与安全
- 服务端全权控制关键状态（血量、伤害、数量、速度、半径、经验、等级、拾取归属、升级选项）。
- 客户端只负责展示与提交意图 ID（例如 `{ offerId, optionId }`），**禁止**客户端直接提交伤害数值、命中结果、经验或属性数值。
- 所有服务端公开接口与 RemoteEvent 回调必须校验参数类型、有限性（拒绝 `NaN`/`inf`）、上下限、目标存活状态与状态锁（先写锁/冷却再执行效果，防止同帧或并发重复触发）。
- 调试聊天指令必须严格校验 `RunService:IsServer() and RunService:IsStudio()`，正式线上环境零启用。

### 2. 性能与通信规范
- **集中式调度**：刷怪、AI 追踪、命中检测、地面拾取判定均使用单一集中定时协程或循环，**禁止**为每只怪、每把武器或每个拾取物创建独立无限循环。
- **高频同步策略**：优先使用 `Player` / `Model` Attributes 同步状态（由客户端本地插值驱动平滑视觉），**禁止**每帧通过 `RemoteEvent` 传输位置。
- **无物理冗余**：纯视觉模型统一 `Anchored = true`、`CanCollide = false`、`CanTouch = false`、`CanQuery = false`、`CastShadow = false`、`Massless = true`。
- **生命周期零泄漏**：每个服务与控制器必须有 `isInitialized` 幂等守卫；角色级与实体级事件（`Died`、`AncestryChanged`、`HealthChanged`、`CharacterRemoving`、`PlayerRemoving`）必须成对断开并及时清理表引用。

### 3. 默认体验与范围纪律
- **默认摄像机保护**：除非用户明确要求开发摄像机系统，全项目代码中**零处**访问或修改 `CurrentCamera` / `CameraType`（UI 响应式缩放改用 `ScreenGui.AbsoluteSize`）。
- **分阶段边界**：严格只实现当前阶段明确列出的功能，完成后立即停止，**严禁提前实施下一阶段功能**。

## 五、标准分阶段推进参考（MVP 路线）

1. **阶段 1 — 基础地图与玩家环境**：开放式竞技场、预留外围刷新点、中央出生点、`GameHUD` 占位、保留默认摄像机。
2. **阶段 2 — 核心机制视觉与权威同步**：服务端权威属性 + 客户端平滑表现 + 运行时调试接口。
3. **阶段 3 — 基础怪物系统**：复用预留刷新点、安全距离刷怪、标准 R6/R15 `Humanoid:MoveTo` 集中追踪、权威血量与单次死亡回调。
4. **阶段 4 — 自动攻击与权威命中**：服务端轨迹重建与连续扫掠检测（防高速漏判）、独立冷却、复用伤害接口、轻量客户端受击反馈。
5. **阶段 5 — 成长、强化与地图拾取**：击杀经验、升级队列与动态过滤三选一、单人暂停保护、全局共享拾取物与防重锁、HUD 实时绑定。
6. **阶段 6 — 对抗闭环与生命值**：敌人近战反击、升级期间受击保护、原生 `Humanoid` 血量闭环、多人可见头顶血条与 HUD 低血警告。

## 六、构建验证与交付汇报

每阶段开发完成后必须依次执行以下验证：

1. **Rojo 构建验证**：运行 `rojo build -o "<scratch_dir>/verify.rbxl"` 验证全部映射与打包零报错（输出到临时目录，不污染仓库）。
2. **全量静态扫描**：检索 `src/**/*.luau`，核查是否存在未授权的 `CurrentCamera`、`while true`、`Heartbeat`/`Stepped` 空转、`ParticleEmitter`、`DataStore` 或越界功能。
3. **检查 Rojo 服务状态**：确认后台 `rojo serve` 仍在目标端口正常运行。
4. **标准交付报告**：汇报必须包含新增/修改文件列表、核心算法与服务端校验说明、性能与内存清理检查、Rojo 构建与静态检查结果，以及**明确区分静态检查与实机测试**——凡未在 Roblox Studio Play 模式实际运行验证的项目，必须如实标记为【未测试】，严禁虚报实机通过。
