---
name: roblox-game-lessons-and-patterns
description: >-
  Battle-tested Roblox Luau + Rojo engineering lessons, bug postmortems, and proven
  reusable architecture patterns distilled from full production game development.
  Use this skill whenever designing, implementing, debugging, or auditing Roblox
  gameplay systems — including lobby/matchmaking/reconnect state preservation,
  Boss/monster AI and spawning isolation, interactive tutorial rooms, procedural R6
  models and animations, client/server lifecycle races, or HUD layouts — to avoid
  repeating known pitfalls.
---

# Roblox 实战经验与避坑指南（成功架构 + 失败 Bug 复盘）

本 Skill 沉淀自完整 Roblox Luau + Rojo 动作生存游戏（《转刀大师》）多阶段迭代中的**真实线上/Studio 踩坑复盘**与**已验证成功的可复用架构**。在开发任何新 Roblox 游戏或排查疑难杂症前，先过一遍本清单，避免在相同问题上反复试错。

> 与 `roblox-rojo-workflow` 的分工：`roblox-rojo-workflow` 负责基础 Rojo 建项与分阶段流程；本 Skill 聚焦**高发深坑防御、具体架构蓝图与自动化静态检查脚本**。

---

## 一、12 大高频致命坑速查表（写代码前必核对）

| # | 踩坑场景 / 症状 | 根本原因 | 强制防坑做法 |
| :--- | :--- | :--- | :--- |
| 1 | **断线重连后玩家状态全部重置** | Roblox `Players.PlayerRemoving` 按 **LIFO（后进先出）** 执行，后初始化的服务先清空玩家内存表，先初始化的大厅服务最后才导出快照，拿到全是 `nil`；且重连后 `CharacterAdded`/`attachCharacter` 晚于单次 `task.delay` 覆盖血量/移速。 | 1）维护 **1Hz 实时镜像缓存 `liveRunSnapshots`**，断线导出为空时自动回退；2）重连恢复分两阶段（先恢复属性，再等 `Character`+`Humanoid` 就绪后幂等二次校准血量/移速/装备）；3）快照保留时长对齐整局时长（`SNAPSHOT_GRACE_SECONDS == SESSION_TTL_SECONDS`）。 |
| 2 | **Boss 或实体传送后凭空消失 / 坐标 `NaN`** | `CFrame.lookAt(pos, target)` 当 `pos == target`（或水平距离接近 0）时退化为 `NaN`，整只模型瞬间飞出世界。 | 调用 `CFrame.lookAt` 前必须校验 `(target - origin).Magnitude > 1e-3`，否则退化为 `CFrame.new(origin)` 或默认朝向。 |
| 3 | **教学房 / 特殊模式里突然涌入大量野怪或宝箱** | 后台定时巡检服务（如 `BossService` 每 `0.35s` 检查一次）看到普通刷怪被暂停就自动解除了全局 `isPaused` 布尔锁。 | 严禁多个系统共用单个 `isPaused` 布尔量；必须使用**硬隔离开关**（如 `SetTutorialIsolation(true)`）或**按 reason key 计数的暂停集合**，其他系统无权覆盖。 |
| 4 | **进入新模式后玩家打不出伤害 / 无法受击** | 上一场景（如大厅）挂上的保护标记（`IsRespawnProtected = true`、`Anchored = true`、减速/定身状态）未在切入新模式时显式清零。 | 每次模式切换（`Lobby -> Combat` / `Lobby -> Tutorial` / `Combat -> Lobby`）都必须走统一的**状态清零清单**，显式复位 Player 与 Character 的保护/锚固/速度属性。 |
| 5 | **点击 UI 按钮毫无反应 / 读取配置得 `nil` 报错** | 复制或改写回调时调用了未定义的局部函数（如 `sendAction`），或凭记忆拼错 Config 字段名（如把 `DuelBoundaryRadius` 写成 `ArenaRadius`）。 | 修改前必须 `read_file` 核对目标文件已有局部函数与 Config 真实键名，严禁凭记忆猜字段。 |
| 6 | **服务端启动卡死无报错（模块死锁）** | 两个服务端 Service 互相 `require()` 形成环，Roblox 会永久挂起。 | 严格保持有向无环依赖（Config → Service → `init.server.luau`），跨服务通知统一在 `init.server.luau` 通过 `SetXxxHandler` / `OnXxx` 回调注入，每次改动后跑 [check_requires.ps1](./scripts/check_requires.ps1)。 |
| 7 | **自定义复活时间失效或进服无角色** | 需要递增复活时间（如 `5s -> 6s -> 7s`）而设置 `Players.CharacterAutoLoads = false` 后，忘记在 `PlayerAdded` 主动 `LoadCharacter()` 或未处理大厅内意外死亡。 | 关闭 `CharacterAutoLoads` 后必须由单一服务接管：1）进服主动 `LoadCharacter()`；2）每人独立 `respawnToken` + `task.delay` 调度复活防重入；3）返回大厅时若角色已死立即重载。 |
| 8 | **黑夜迷雾失效，无灯笼玩家全图透视怪物** | 在服务端直接给怪物挂了 `Highlight`，引擎自动同步给所有客户端，穿透了本地雾效和视野限制。 | 所有与「单人视角/视野」相关的视觉（黑夜红框、灯笼照明、自身受击闪屏、教学引导光柱）必须**纯客户端按本地状态绘制**。 |
| 9 | **客户端某一个模块报错导致全屏无 HUD / 无法操作** | `init.client.luau` 串行 `Init()` 无异常隔离，一个控制器报错直接中断后续全部 UI 初始化。 | `init.client.luau` 中每个控制器的 `Init()` 必须包在 `xpcall(fn, debug.traceback)` 中独立隔离并 `warn` 堆栈。 |
| 10 | **怪物死亡后装饰浮空乱飞 / 动画抽搐卡顿** | 焊接装饰散落在根部未随死亡清理；或动画改了 `Motor6D.C0/C1` 破坏基础姿态；或服务端每帧改零件 `CFrame`。 | 1）全部进化装饰统一挂在 `EvolutionDecor` 容器并在 `Died` 时立即销毁，属性统一 `Anchored=false, CanCollide=false, CanTouch=false, CanQuery=false, Massless=true`；2）客户端单一 `RunService.Stepped` 只写 `Motor6D.Transform`，绝不动 `C0/C1`。 |
| 11 | **多人刷怪数失控 / Boss 战被小怪淹没** | 多玩家各自独立叠加局部刷怪配额；或 Boss 战未隔离外围小怪。 | 1）65 studs 内多名玩家合并为同一密度簇，全局硬上限兜底；2）Boss 决战圈设置按阶段递进的小怪硬上限 + `2.5s` 单只放行节奏。 |
| 12 | **Windows 沙箱下 Rojo 连不上 Studio** | 沙箱内启动的本地监听端口无法被宿主机 Studio 访问。 | `rojo serve` 必须使用 `BypassSandbox: true, IsDaemon: true` 后台运行；`rojo build` 等纯文件构建继续在沙箱内执行。 |
| 13 | **换 Roblox 账号发布后「飞刀 0 伤害 / 死亡无战报 / 不复活」** | 新账号首次加载形象更慢：玩家点「开始游戏」时角色尚未就绪，`EnterArena` 一次性 `return` 早退，大厅遗留的 `IsRespawnProtected=true` 永不清除（保护期间既不受伤也不能造成伤害）；且错过 `Humanoid.Died` 的一次性绑定。 | 1）切入战场时无条件先清零保护标记；2）`EnterArena` 角色未就绪时异步等待而非丢弃；3）所有「一次性事件」都加 1Hz 兜底巡检（如检测 `Health<=0` 且未处理过该角色实例）；4）战斗循环对 `activeRootPart/Humanoid` 做自愈重绑。 |
| 14 | **换账号后音频/图片全部静音或不显示** | 音频与图片资产归上传账号所有，别的账号的体验无权加载。 | 用新账号 Bulk Import 重传 → 逐一替换 `AudioConfig` / `LobbyConfig.ASSETS`；用递归脚本扫描全部 `rbxassetid://` 确认无遗留旧 ID。 |
| 15 | **PowerShell `Select-String -Path "src\**\*.luau"` 漏扫嵌套目录** | PowerShell 的 `**` 不递归，等价于 `*`，会漏掉 `src/shared/Config/*.luau` 等子目录。 | 全局扫描一律用 `Get-ChildItem -Recurse -Filter *.luau` 再逐文件匹配。 |

> 完整根因分析与正反代码示例，请按需查阅：[Bug 深度复盘手册](./references/bug-postmortems.md)

---

## 二、已验证可复用的 6 大成功架构蓝图

在新项目中可直接照搬以下成熟模式（按需读取 [成功架构蓝图详解](./references/proven-patterns.md)）：

1. **单 Place 零配置大厅与独立战局私服自动隔离**
   - 自动识别 `IS_STUDIO` / `IS_RESERVED_MATCH_SERVER` / `IS_DEDICATED_LOBBY_SERVER`，同一套代码零配置同时支持 Studio 本地开发、线上公服大厅和 `ReserveServer` 物理隔离私服；配合 `MemoryStoreService` 15s 心跳实现掉线重连回原战局。
2. **纯原生 R6 积木建模 + 多档外观进化 + 独立可复用提取**
   - 零外部 Mesh/AssetId 依赖，标准 R6 比例（`FootToRootOffset = LegY + RootY/2`）确保双脚精确接地；支持 `Model:ScaleTo()` 等比缩放为巨型 Boss 与一键提取 `.rbxm` 跨项目复用。
3. **Attribute + 递增序号（`Seq`）高频零抖动同步协议**
   - 频繁变化的状态用 `Player`/`Model` Attribute 同步；需要触发客户端瞬时反馈（受击、拾取、特感技能提示、Boss 怒吼）时，写入 `Payload + MonotonicSeq`，避免相同值不触发 `GetAttributeChangedSignal`，同时省去大量 `RemoteEvent`。
4. **大厅入口独立单人交互式新手教学房**
   - 不在匹配实战中强行弹窗，而是在大厅提供专属单人隔离教学房：全息训练圆环、零杂怪干扰、每个特殊怪独立演示并配实时技能触发横幅、地面 3D 双箭头 `>>` + 天空光柱强方向引导，并明确讲解单人 vs 多人胜负规则。
5. **可反制的 Boss 与机制怪战斗设计**
   - 追踪圈速度以玩家基础移速（`16`）为基准，让移速成长具备真实走位躲避价值；Boss 技能遵循「红线预警 → 突进/怒吼 → 撞墙破甲易伤窗口」三拍节奏；特感怪（自爆/喷酸）采用高亮器官 + 预警 + 落地残留效果 + 实时提示条。
6. **零摄像机干扰的响应式 HUD 布局**
   - 严禁修改 `CurrentCamera`/`CameraType`；用 `ScreenGui.AbsoluteSize` 驱动 `UIScale` 缩放；核心状态分四角锚定（左上属性精简、顶部计时与 Boss 血条、左下饰品圆槽、右下操作与技能提示、底部血量与经验条），多选一升级卡独立弹窗且动态过滤已满级项。

---

## 三、每次迭代结束必跑的自动化验证

完成代码修改后，依次运行以下两个内置脚本与 `rojo build`：

1. **服务端模块循环依赖检查**：
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\zzr\.gemini\config\skills\roblox-game-lessons-and-patterns\scripts\check_requires.ps1"
   ```
   确认输出 `CYCLES DETECTED: NONE`。
2. **高频坑静态红线扫描**：
   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File "C:\Users\zzr\.gemini\config\skills\roblox-game-lessons-and-patterns\scripts\static_audit.ps1"
   ```
   核查未授权 `CurrentCamera`、`ParticleEmitter`、高风险 `CFrame.lookAt`、服务端 `Highlight` 与无保护死循环。
3. **Rojo 打包验证**：
   ```powershell
   rojo build default.project.json -o "<scratch_dir>/verify.rbxl"
   ```
4. **诚实汇报规范**：未在 Roblox Studio Play 模式实际运行测试的功能，必须明确标注 **`【未实机测试】`** 并列出需在 Studio 实测的验收点。
