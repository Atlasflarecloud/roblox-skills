# 《暮色尸潮》项目成功与失败经验库 — PROJECT_EXPERIENCE.md

> **铁律**：所有失败经验、踩过的坑与无效方案均**永久保留**，绝不因 Bug 已修复而删除。每次开发新功能前必须先检索本文档，避免重蹈覆辙。

---

## 一、本项目《暮色尸潮》实战经验与失败复盘

### 经验 1：`Y` 键视角切换完全无响应（客户端写受限属性 + 初始化顺序错误）
- **遇到的问题**：用户 Studio 实机测试反馈，进入游戏后按 `Y` 键完全无法切换第一/第三人称，但右下角 UI 正常显示 `Y — 切换第一 / 第三人称`。
- **当时使用的方案（失败）**：
  1. 在 `src/client/Controllers/CameraViewController.luau` 的 `applyCameraMode()` 中写入了 `player.DevCameraOcclusionMode = Enum.DevCameraOcclusionMode.Zoom`；
  2. `CameraViewController.Init()` 先调用 `applyCameraMode()`，再注册 `UserInputService.InputBegan`；
  3. `init.client.luau` 使用 `xpcall` 隔离异常，导致报错仅打 `warn`、后续 `BaseHUDController` 仍正常显示，掩盖了按键监听从未注册的事实。
- **最终结果与修复**：删除客户端对 `player.DevCameraOcclusionMode` 的写入（Roblox 默认值即 `Zoom`，且该属性客户端无写入权限）；调整 `Init()` 先注册 `InputBegan`/`InputEnded`/`WindowFocusReleased`，再将首次 `applyCameraMode` 包在 `pcall` 中执行。
- **值得保留**：`init.client.luau` 的 `xpcall` 隔离、`isToggleKeyHeld` 防长按连发 + `0.14s` 防抖 + `WindowFocusReleased` 解锁。
- **禁止重复**：禁止在 `LocalScript` 中写入 `Player.DevCameraOcclusionMode` 等服务端/受限属性；禁止将可能抛错的初始化放在关键输入监听注册之前。
- **以后类似问题处理**：若 UI 显示正常但按键无响应，第一时间检查 Studio Output 的 `[ClientBootstrap]` 隔离警告，并核查 `Init()` 内部是否提前抛错中止了事件绑定。

---

### 经验 2：突击步枪第一版模型粗糙且枪口方向反向（`+Z` vs `-Z` 坐标系失误）
- **遇到的问题**：第一版 `AssaultRifleTemplate.luau` 仅用 5 个简单方块拼装（结构单薄），更严重的是将枪管与 `Muzzle` 建在 `Handle` 局部 `+Z` 方向、枪托建在 `-Z` 方向。
- **失败原因**：Roblox `Tool` 握持时角色手部正前方为 `Handle` 局部 **`-Z`** 轴，建在 `+Z` 会导致枪口反向朝向玩家自身胸口。
- **最终结果与修复**：在阶段 2 重做中按标准 `-Z` 前向重建了 22 零件分层现代战术突击步枪（含上下机匣、皮卡汀尼导轨、护木、前握把、枪管、消焰制退器、红点镜、双段弯曲弹匣、握把、伸缩托与精确 `-Z` 端 `Muzzle` Attachment）。
- **禁止重复**：禁止用 3~5 个灰方块敷衍交付武器模型；禁止不核对 Roblox `Tool` 局部 `-Z` 前向约定就拼装武器。
- **以后类似问题处理**：所有新武器/手持道具统一遵守「`-Z` 朝前、`+Y` 朝上、`+X` 朝右，`Handle` 居中握把基准点」坐标系规范。

---

### 经验 3：第一人称 `LockFirstPerson` 下持枪不可见 + 右键瞄准仅缩 FOV
- **遇到的问题**：第一版枪械在切入第一人称时角色与手持 `Tool` 被 Roblox 原生隐藏（屏幕里完全看不到枪）；按住右键时只做了 `FieldOfView` 缩放，无枪位拉近、无后坐力衰减、无准星收缩。
- **失败原因**：忽略了 Roblox `LockFirstPerson` 对角色及 `Tool` 的 `LocalTransparencyModifier = 1` 机制，且把「改 FOV」当成了完整瞄准系统。
- **最终结果与修复**：新增 `WeaponViewmodelController.luau`（第一人称独立本地 Viewmodel + 第三人称 `Tool.Grip` 程序化动作）、`WeaponVfxController.luau`（枪口火光/轻烟/曳光/火花）、`WeaponAmmoReadout.luau` 正式战斗 HUD（动态准星随瞄准收缩、开火扩散、服务端权威命中/爆头 X 反馈、2.2s 换弹进度条）。
- **值得保留**：将 Viewmodel 渲染与 `CameraViewController` 完全解耦（不碰 `CameraMode`/`CameraType`），仅在持枪时运行 `RenderStepped`，收起即断开防空转。
- **禁止重复**：禁止仅用改 FOV 充当瞄准系统；禁止在第一人称射击游戏中遗漏 Viewmodel。

---

### 经验 4：程序化地图建模的 `WedgePart` 方向与局部穿模问题
- **遇到的问题**：大桥地图初版在数学复核中发现 4 处几何问题：
  1. `WedgePart` 默认高面在 `+Z`、低尖在 `-Z`，导致瞭望塔爬升斜坡、远景山脊与防撞路障斜肩初始朝向反向；
  2. 左悬索近端锚碇座（`Z ∈ [9, 20]`）与原瞭望塔（`Z ∈ [10.5, 25.5]`）发生实体重叠；
  3. 防守区左侧物资箱与油桶落入瞭望塔楼梯通道内；
  4. 左崖灯塔地形球顶高 `Y = 84` 埋没了 `Y = 58` 起算的灯塔下半段塔身。
- **最终结果与修复**：逐一通过精确坐标区间审计完成最小定向修复（翻转 3 处 `WedgePart` 旋转、微调瞭望塔至 `X=-41.5, Z=29`、移开楼梯旁 4 处装饰、将灯塔崖球顶回调至 `Y=62`），且零重建地图。
- **值得保留**：所有连接线/斜撑统一走 `MapGeometryUtil.SafeLookAt`（`delta.Magnitude > 1e-3` 守卫）防 `NaN`。
- **禁止重复**：禁止未经精确坐标包围盒核对就在同区域叠加大型结构与装饰物；禁止凭感觉写 `WedgePart` 旋转角。

---

### 经验 5：音效与动画资源缺失时的合规处理
- **遇到的问题**：项目仓库目前没有任何音频文件或动画 `AssetId`。
- **正确方案（保留）**：构建完整的 `WeaponSoundController.luau`（支持 8 槽位本地音、3D 远距衰减枪声、`MaxConcurrentShots = 4` 防无限叠加、优先读取 `ReplicatedStorage.WeaponAudio`），但所有 `AssetId` 保持 `""` 安全跳过，并在报告中诚实标注缺失资源清单；动作先用程序化插值实现，绝不编造不存在的 `AssetId`。
- **禁止重复**：严禁为了「看起来有声音/动画」而编造假 `rbxassetid://` 引发控制台加载报错。

---

### 经验 6：双模型分工协作规则已废除（工作流教训）
- **遇到的问题**：此前曾尝试将建模/UI 交给 Gemini、代码交给 Claude 分工协作，导致跨模型切换产生重复设计与衔接返工（例如第一版枪械仅有粗略骨架与临时占位 UI，随后不得不由 Gemini 全面重做完善）。
- **最终结果**：用户已正式废除旧的双模型分工规则，统一由 Gemini 端到端负责本项目全部工作，并建立本 5 份长期记忆文档防止重复开发。

---

### 经验 7：Windows PowerShell 5.1 静态搜索坑
- **遇到的问题**：在 Windows PowerShell 5.1 中使用 `Select-String -Path "src\**\*.luau"` 不会递归展开子目录，可能漏检深层文件。
- **正确方案（保留）**：一律使用 `Get-ChildItem -Recurse -Filter *.luau src | Select-String ...` 以及内置的 `check_requires.ps1` / `static_audit.ps1`。

---

### 经验 8：客户端 `init.client.luau` 顶层裸 `require()` 复制竞态拖死全部客户端系统
- **遇到的问题**：实机测试出现 6 个并发症状——能切出步枪（服务端正常），但无法开枪、无法瞄准、看不到弹药 HUD、无法换弹，且原本修好的 `Y` 键视角切换也一起失效。
- **根因分析**：
  1. `init.client.luau` 在进入 `xpcall`（`safeInit`）之前，于顶层直接执行了 4 个裸点号 `require(script.Controllers.WeaponController)` 等语句；
  2. 新增的 5 个客户端/共享模块均使用了裸点号索引（如 `ReplicatedStorage.Shared.Template.AssaultRifleTemplate`、`script.Parent.WeaponViewmodelController`），缺少 `:WaitForChild(...)`；
  3. 客户端刚进服时子实例复制尚未完成，任一模块加载抛错即在 `xpcall` 之前直接杀死了整个 `init.client.luau`，导致 `CameraViewController`、`BaseHUDController`、`WeaponController`、`WeaponAmmoReadout` 全部未能初始化。
- **最终修复**：
  1. 重构 `init.client.luau` 为 `safeLoadAndInit`：先 `WaitForChild` 等待 `ReplicatedStorage.Shared`、`Controllers`、`UI`，并将 `WaitForChild` + `require()` + `Init()` **全部包入 `xpcall`**，彻底隔离单模块加载失败；
  2. 为全部 7 个客户端模块的 `require(...)` 补全 `:WaitForChild(...)`。
- **禁止重复**：禁止在 `init.client.luau` 的 `xpcall` 外部写顶层 `require()`；禁止客户端脚本对 `ReplicatedStorage` 或同级目录使用不带 `WaitForChild` 的裸点号 `require`。

---

### 经验 9：持握 `Tool` 时 `gameProcessed == true` 吞掉全部左键射击与右键瞄准
- **遇到的问题**：`Y` 键恢复后，切出突击步枪仍完全无法左键开枪、无法右键瞄准。
- **根本原因**：在 Roblox 引擎中，手持 `Tool` 点击左键会被原生 `Tool.Activated` 消费，第三人称按住右键会被 `CameraModule` 消费，**两者都会使 `UserInputService.InputBegan` 的 `gameProcessed` 参数为 `true`**；原代码 `if gameProcessed then return end` 直接把所有左键和右键输入全部丢弃。
- **最终修复**：
  1. 鼠标输入改为精准过滤：`UserInputService:GetFocusedTextBox() ~= nil`（屏蔽聊天打字）+ 仅对左键检测 `PlayerGui:GetGuiObjectsAtPosition` 是否点中可见 `GuiButton`；
  2. 同时直接绑定 `tool.Activated` / `tool.Deactivated` 作为左键射击双保险；
  3. `WeaponAmmoReadout` 改为同时监听 `WeaponController.OnEquippedChanged` 与服务端 `WeaponEquipped` 属性，切枪即刻亮起准星与弹药 HUD。
- **禁止重复**：禁止对持 `Tool` 时的 `MouseButton1` / `MouseButton2` 使用粗暴的 `if gameProcessed then return end`。

---

### 经验 10：第一人称 Viewmodel 挂在 `CurrentCamera` 下必须全部件 `Anchored = true` 且按视锥校位双臂
- **遇到的问题**：切到第一人称时看不到持枪双臂，且第三人称呈 Roblox 原生单手僵硬举臂姿态。
- **根本原因**：
  1. 原 Viewmodel 子零件设为 `Anchored = false` + `WeldConstraint` 挂在 `workspace.CurrentCamera`（脱离物理世界易失准），且旧手臂坐标 `Y = -1.18, Z = -0.90` 落在了 `70° FOV` 画面底边（`-0.63`）之外；
  2. 原第三人称未覆写手臂 `Motor6D.Transform`，直接呈现引擎默认单手举工具动作。
- **最终修复**：
  1. 第一人称 Viewmodel 改为**全部件 `Anchored = true` + `Model:PivotTo()`**，并在后续迭代中升级为轻量展示 `Humanoid` + 克隆角色真实 `Shirt`/`BodyColors` 渲染 `0.62×0.62` 标准 `Left Arm`/`Right Arm`（`+Y` 肩袖 → `-Y` 手掌，延伸至相机后方双肩防悬空断截）；进入第一人称时隐藏本地世界 `Tool`（`LocalTransparencyModifier = 1`）；
  2. 第三人称在客户端单一 `RunService.Stepped` 中仅写 `Motor6D.Transform`（兼容 R15 与 R6、绝不改动 `C0/C1`），配合 `Humanoid.CameraOffset` 右肩越肩偏移与持枪正面跟随准星转向（`AutoRotate = false`，腰部 `+10°` 与右肩 `-10°` 抵消为 `0°` 净偏航），彻底解决侧身开枪与后脑勺遮挡准星问题。

---

### 经验 11：Luau 元组返回类型不支持外置 `?`、全屏 `UIScale` 偏移与准星固定经验
- **遇到的问题**：
  1. `WeaponController.luau:175` 写出 `local function computeShot(): (Vector3, Vector3, Vector3, boolean)?` 导致整个模块编译失败，连带 `WeaponAmmoReadout` 报错；
  2. 将 `UIScale` 挂在全屏 `(1,0,1,0)` 容器上，小窗口下使右下角 `操作说明` 飘到屏幕中央；
  3. 准星早期跟随自由鼠标移动，与固定中心准星体验不符。
- **最终修复**：
  1. 改为 `(Vector3?, Vector3?, Vector3?, boolean?)`，并在 `init.client.luau` 末尾输出单行状态汇总（`Camera=OK | BaseHUD=OK | Weapon=OK | CombatHUD=OK | ZombieAnim=OK`）；
  2. `UIScale` 必须挂在各个独立角落面板内部，绝不挂全屏容器；
  3. 准星与射线统一锚定屏幕正中心 `UDim2.fromScale(0.5, 0.5)` / `ViewportSize * 0.5`（含第三人称近距视差保护）。

---

### 经验 12：阶段 3.1 复用旧项目 R6 僵尸套件与 `PathfindingService` 性能/防卡设计
- **做法与经验（保留）**：
  1. 直接复用 `c:\roblox-map\zhuandao\extracted_monsters\kit\` 的 `MonsterModelFactory`、`MonsterAppearanceConfig`、`MonsterAnimationController`（零重写，R6 接地公式 `FootToRootOffset = 2.8 * scale`）；
  2. 为 `Workspace.Zombies` 注册 `Zombies` 碰撞组并关闭僵尸间互碰，避免桥面尸潮互相挤卡；服务端 `SetNetworkOwner(nil)` 锁定物理权威；
  3. 采用单 `0.25s` 集中调度协程 + 单 Tick 最多 2 次异步 `ComputeAsync` 限流 + 多人目标拥挤惩罚（`+26 Studs/只`）+ 卡死侧向绕行与桥面备用节点回退，防止卡死与服务端掉帧；死亡时立即调用 `MonsterModelFactory.CleanupDecor` 防止护甲浮空；
  4. **Roblox 枚举坑**：`OverlapParams.FilterType` 与 `RaycastParams.FilterType` 共用 `Enum.RaycastFilterType.Exclude`，Roblox 中**不存在** `Enum.OverlapFilterType`（曾导致首测 AI Tick 报错，已修复）。

---

### 经验 13：阶段 3.2 九种僵尸战斗状态机与真实模型核查经验
- **做法与经验（保留）**：
  1. **真实模型核查防虚构**：对 `MonsterModelFactory.luau` 15 款真实模型逐一核查，6 款进化僵尸（`Tier 1..6`）精准映射至 `Walker/Runner/Armored/Brute/Crystal/Ravager`，3 款真实特感（`Variant_Boomer/Spitter/Elite`）映射至 `Bomber/Spitter/Screamer`（`Screamer` 诚实复用第 3 款真实特感 `Variant_Elite` + 自定义 `"⚡ 尖啸感染者"` 头顶标牌与仰头尖啸动作），6 款泰坦 Boss 仅在 `BossRegistry` 登记映射、严禁进入生成池；
  2. **清理 `CreateVariant` 服务端 `Highlight`**：`MonsterModelFactory.CreateVariant` 会在服务端挂载 `VariantHighlight`，生成后立即销毁以避免违反服务端全局高亮红线，保留霓虹囊袋、肩甲与头顶标牌辨识度；
  3. **动作状态互斥 + 单调 `actionToken`**：攻击/技能前摇与后摇期间禁止寻路 `MoveTo` 覆盖，死亡/销毁/目标逃离立即递增 `actionToken` 使挂起的 `task.delay` 失效（例如 Bomber 在 1.5s 预警期内被击杀绝不触发爆炸）；
  4. **零额外 `RemoteEvent` 驱动战斗反馈**：僵尸动画通过模型 Attributes（`AttackPhase`/`AttackPhaseSeq`/`AttackProfile`/`SpecialAbilityPhase`/`SpecialAbilitySeq`/`IsScreamerBuffed`）驱动，玩家受击通过 `Player` Attributes（`PlayerLastHitKind`/`DirX`/`DirZ`/`Seq`）驱动，完整保护既有 `WeaponRemotes` 契约。

---

### 经验 14：阶段 3.3 战斗联调发现并修复的 6 项隐蔽交互缺陷
- **遇到的问题与根因**：
  1. **`DamageService` 延迟初始化误吞首击**：`ensurePlayerProtectionHooks()` 原先在首次 `ApplyPlayerDamage` 时才懒绑定并对已有角色写入 `2.5s` 重生保护，导致整局前 2.5 秒的第一次僵尸攻击被误判为重生无敌；
  2. **死亡僵尸尸体在 3s 消散期内挡子弹**：倒地尸体部件仍保持 `CanQuery = true`，导致突击步枪射线打中前方尸体而无法命中后方活僵尸；
  3. **Screamer 死亡后其施加的移速 Buff 残留**：未记录 Buff 来源 `serial`，Screamer 被击杀后被增益普通僵尸仍保持加速至 5s 结束；
  4. **Spitter 被贴脸（`< 8 Studs`）时原地僵直**：既不满足 `>= minRange` 喷吐条件，又落入 `<= 26` 站定分支导致停止移动且不攻击；
  5. **`MonsterAnimationController.RegisterModel` 异步竞态**：模型快速复制时在 `WaitForChild` 完成前可能被重复调用注册；
  6. **`PlayerHitFeedbackController` 连接与残影细节**：`hum.Died` 未保存连接并在重生/`Destroy` 时断开，且边缘透明度低于 `0.002` 时提前 `return` 未归零到 `BackgroundTransparency = 1`。
- **修复方案（最小定向修改）**：新增 `DamageService.Init()` 于 `ZombieService.Init()` 启动时注册保护并清理离场连接；死亡清理立即设 `CanQuery/CanTouch = false`；追踪 `screamerBuffSourceSerial` 在 Screamer 死亡时即时回收 Buff；Spitter 贴脸时允许后退拉开距离并可反击喷吐；动画控制器加 `pendingModels` 防重；受击 UI 显式管理 `charDiedConn` 并在衰减 `< 0.004` 时 `clearAllEdges()`。
- **实机追加修复（`CreateVariant` 参数签名错位）**：`MonsterModelFactory.CreateVariant(variant: VariantId, options: VariantOptions?)` 为双参函数（首个参数为 `"Boomer" | "Spitter" | "Elite"`），此前 `ZombieService` 误传为单表导致第 12 只普通僵尸后触发特感生成时报 `MonsterModelFactory:698: invalid argument #2 to 'format' (string expected, got table)`，现已修正为双参调用。

---

### 经验 15：阶段 4 游戏币持久化、击杀归属与事务商城架构经验
- **做法与经验（保留）**：
  1. **Studio 与线上 DataStore 隔离 + 未开 API 安全降级**：`PlayerDataService` 按 `RunService:IsStudio()` 区分 `DuskHorde_PlayerData_Studio_v1` 与 `DuskHorde_PlayerData_v1`，首次建档才发放 `StartingCoins = 500`；若未发布 Studio 场景未开 API Services，自动降级为内存会话并打警告，避免测试报错崩溃；
  2. **无环击杀奖励链路**：`DamageService` 按 `Humanoid` 实例记录玩家伤害贡献与最后有效攻击者，提供单次消费的 `ConsumeKillAttribution`（防重复发奖）；`ZombieService` 通过 `OnZombieKilled` 回调解耦通知 `ShopService` 结算奖励（Bomber 自爆不发奖），保持服务端 100% 无环 DAG；
  3. **事务锁 + 发货失败回滚**：`ShopService` 采用 `限流 → 玩家交易锁 txLocks[player] → 查配置表 → 扣款 → 发货（失败自动 AddCoins 回滚）→ 同步库存 → 解锁`，杜绝并发双扣与只扣钱不发货；
  4. **诚实商品目录**：当前仅有 1 把真实突击步枪，故 `P` 商城将其标为默认「已拥有」并提供真实可用的 `+60/+180` 备弹补给；`B` 商城展示 8 类规划防御设施并全部锁定为「即将开放」（前后端双重禁止扣款），同时预留持久化 `DefenseInventory` 供阶段 5 直接读取。

---

### 经验 16：阶段 4.1 经济与 DataStore 专项安全审计修复（6 项并发与边界隐患）
- **查出的真实根因与修复**：
  1. **盲写 `UpdateAsync` 等同于 `SetAsync`（无跨服锁）**：原 `SavePlayer` 忽略 `oldData` 直接覆盖，`loadPlayerProfile` 仅用 `GetAsync`，存在跨服切服旧数据覆盖新数据风险 → 修复为在 `UpdateAsync` 内原子读写 `SessionLock = { JobId, LockedAt }`（120s 过期），他服持有活跃锁时直接 `return nil` 中止写入；
  2. **自动保存挂起期间布尔 `dirty` 竞态**：`UpdateAsync` 耗时期间若玩家消费，保存返回后误将 `dirtyPlayers[player] = false` 导致漏存 → 修复为单调 `dataVersions` vs `savedVersions`，仅推进至本次快照对应的 `targetVersion`；
  3. **`PlayerRemoving` / `BindToClose` 与进行中保存冲突**：原 `if savingPlayers[player] then return false end` 会在自动保存刚好进行时直接跳过离场最终落盘 → 修复为离场/关服等待在途保存完成并由 `activeSavesCount` 在 `BindToClose` 统一等待（硬超时 25s）；
  4. **退款复用了 `AddCoins` 导致虚增 `TotalCoinsEarned` 且离场临界可能拒退**：新增 `CurrencyService.RefundCoins` 直接恢复余额并回退 `TotalCoinsSpent`，同时 `ShopService` 用 `pcall` 包裹 `deliverItem` 彻底杜绝异常导致 `txLocks[player]` 永久锁死；
  5. **满备弹（`999`）或死亡状态下买弹药白扣钱**：`WeaponService.AddReserveAmmo` 新增存活校验与上限校验（已满 999 或未存活时返回 `false` 触发自动退款）；
  6. **非僵尸 NPC 伤害追踪表弱键防泄漏**：`DamageService.npcDamageTrackers` 改为弱键表（`__mode = "k"`）。

---

### 经验 17：阶段 5 防御设施体系、手动机枪塔与僵尸拆毁联调经验
- **做法与经验（保留）**：
  1. **购买与放置解耦**：`B` 商城购买后先写入持久化 `DefenseInventory`，仅当库存 `> 0` 时在卡片呈现独立 `放置 (N)` 按钮；放置失败绝不扣库存，仅在服务端 10 项位置/地面/出生点/防重/限额校验全部通过且模型成功生成后才扣除 1 个库存并同步客户端；
  2. **原子防双售与非 `Touched` 伤害**：设施出售由 `rec.actionLock` + `rec.destroyed` 双锁保证多人同时按 `X` 绝不重复退款；木刺与地雷均由服务端单一 `0.25s` 循环按真实距离判定，不依赖不可靠的 `Touched`，且绝不伤玩家与其他设施；
  3. **手动机枪塔输入与相机安全边界**：进入机枪塔时服务端自动 `UnequipTools()` 避免步枪与机枪塔抢左键，死亡/离场/销毁强制 `releaseTurretOperator` 恢复 `WalkSpeed=16`/`Anchored=false`；客户端仅在 `IsOperatingTurret==true` 时使用 `Scriptable` 炮手视角，退出即刻恢复 `Custom` 并交还 `CameraViewController`，零冲突；
  4. **Luau 局部变量前向声明坑**：`ShopController` 中 `rebuildShopItemsList` 内的「放置」按钮回调调用了下方定义的 `setShopOpen`，静态复查时及时补充了 `local setShopOpen: ...` 前向声明，避免了实机 `attempt to call a nil value`。

---

### 经验 18：阶段 6 职业加成单一数据源与服务端权威昼夜循环设计
- **做法与经验（保留）**：
  1. **杜绝工程兵被动重复叠加**：阶段 5 原在 `DefenseFacilityService` 读取 `DefenseConfig.EngineerPassive`，阶段 6 统一收口至 `ClassConfig.GetModifiers(player:GetAttribute("PlayerClass"))`，同时涵盖设施耐久（`+25%`）、设施攻击（`+20%`）、维修费（`-20%`）与维修量（`+20%`）；突击兵（`+5%` 步枪伤、`+15%` 换弹速度）仅接入 `WeaponService`，绝不触碰机枪塔；
  2. **老玩家选职不闪框**：`ClassSelectionController` 严格等待 `EconomyDataLoaded == true` 且 `PlayerClass == ""` 时才弹出职业终端；已存有 `SelectedClass` 的老玩家与死亡重生均不会重复弹窗；
  3. **全服一致的平滑昼夜**：服务端 `DayNightService` 写入 `ReplicatedStorage.DayNightState`（`Phase`、`PhaseStartTime`、`PhaseEndTime`、`CycleNumber`），客户端 `DayNightController` 基于 `workspace:GetServerTimeNow()` 每 `0.2s` 平滑插值 `Lighting`、`Atmosphere` 与 `Workspace.Map.LightingProps` 既有路灯亮度（不修改任何地图构建脚本），同时动态调节 `ZombieService` 刷新间隔与总存活上限且绝不清空场上已有僵尸。

---

## 二、继承自上个项目（《转刀大师》）的跨项目生产经验索引

> 完整原文位于全局 Skill：`C:\Users\zzr\.gemini\config\skills\roblox-game-lessons-and-patterns\SKILL.md`（及 `references/bug-postmortems.md`、`references/proven-patterns.md`）。在进入阶段 3~7（僵尸、商城、设施、职业、昼夜与多人重连）前必须重点回查：

1. **`Players.PlayerRemoving` LIFO 竞态**：后初始化的服务先清空玩家表，若做断线重连快照必须维护 1Hz 镜像缓存 + 两阶段幂等恢复。
2. **`CFrame.lookAt` 零向量 `NaN` 消失坑**：任何实体/怪物/Boss 转向前必须校验 `(target - origin).Magnitude > 1e-3`。
3. **暂停锁禁止共用单一布尔量**：多系统暂停刷怪必须使用 Reason Set 或硬隔离开关，防止后台巡检互相覆盖解暂停。
4. **跨模式/状态切换统一清零清单**：进入/退出机枪塔、死亡复活、昼夜切换必须显式复位保护标记、锚固与移速。
5. **修改前必先 `read_file` 核对真实字段名与函数名**：严禁凭记忆猜 Config 键名。
6. **服务端严格单向 DAG + 每次跑 `check_requires.ps1`**：严禁服务间循环 `require` 导致服务端静默卡死。
7. **客户端单一 `Stepped` 驱动怪物 `Motor6D.Transform` + 死亡装饰集中清理**：阶段 3 僵尸系统复用已有 R6 僵尸模型时，严禁改动 `C0/C1`，超过 `170 studs` 做距离裁剪，死亡即毁装饰容器防浮空。
8. **个人视角高亮严禁服务端挂全局 `Highlight`**：黑夜视野/侦查兵标记/受击反馈必须客户端按本地状态绘制。
9. **高频事件用 `Attribute + MonotonicSeq`**：避免相同值不触发 `GetAttributeChangedSignal` 且节省 `RemoteEvent`。
10. **Windows 沙箱外启动 `rojo serve`**：`rojo serve` 需 `BypassSandbox: true, IsDaemon: true`，`rojo build` 保持在沙箱内执行。
