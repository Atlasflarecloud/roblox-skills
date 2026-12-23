# Roblox 实战 Bug 深度复盘手册（Bug Postmortems）

本文档记录在完整 Roblox Luau + Rojo 项目开发中实际遇到、定位并彻底修复的典型深坑。遇到类似症状时直接按对应章节核对。

---

## Bug 1：断线重连后玩家局内状态全部重置（LIFO `PlayerRemoving` 竞态 + 角色加载竞态）

### 症状
玩家在对局中升级、攒刀、拿灯笼后异常掉线，重新连接回同一战局服时，所有飞刀、等级、血量上限、移速加成、黄灯笼全部重置回初始 1 级状态。

### 根因拆解（4 个叠加 Bug）
1. **LIFO 清理顺序竞态（最致命）**：`init.server.luau` 最先调用 `EmbeddedLobbyService.Init()` 注册 `Players.PlayerRemoving`，随后才初始化 `BladeService`、`PlayerProgressionService`、`PlayerHealthService`、`LanternService`、`ScoreService`。Roblox 的 `RBXScriptSignal` 按 **LIFO（后进先出）** 执行回调，因此玩家掉线时各业务服务先一步把 `playerStates[player] = nil`，轮到 `EmbeddedLobbyService.onPlayerRemoving` 调用导出函数时，所有服务返回的都是 `nil` 或初始默认值！
2. **角色加载晚于单次 `task.delay(0.45)`**：关闭 `CharacterAutoLoads` 后异步 `LoadCharacter()` 可能在 `0.8s+` 才完成，导致 `PlayerHealthService.attachCharacter` 晚于恢复函数运行，把血量和移速重新覆盖为默认值。
3. **重连恢复门禁过严 + 快照过期过早**：原代码要求必须同时满足 `IS_RESERVED_MATCH_SERVER == true` 且 `TeleportData.IsReconnect == true`，且 `SNAPSHOT_GRACE_SECONDS = 180s` 远短于 `SESSION_TTL_SECONDS = 1500s`，3 分钟后重连快照已被删光。
4. **快照字段遗漏**：漏掉了 `LanternService`（黄灯笼）、`MatchOutcomeService`（递增复活死亡次数）、`ScoreService`（本局击杀/积分展示）。

### 标准防坑模式
- **1Hz 实时镜像缓存**：非纯大厅服运行 1Hz 协程，将每个参战中（`InLobby == false` 且 `InTutorial ~= true`）玩家的完整状态写入 `liveRunSnapshots[player.UserId]`。
- **有效快照校验 + 自动回退**：导出函数在 `blade == nil and prog == nil` 时返回 `nil`；`onPlayerRemoving` 优先实时采集，若返回 `nil` 自动无缝使用 `liveRunSnapshots[player.UserId]`。
- **两阶段幂等恢复**：
  1. `task.wait(0.25)` 等待各服务 `PlayerAdded` 建表后立刻调用 `runSnapshotRestorer`；
  2. 循环等待（上限 8s）直到 `player.Character` 与 `Humanoid` 出现且越过 `attachCharacter`（`+0.15s`），**再次幂等调用** `runSnapshotRestorer`，再校准 `hum.Health = math.clamp(saved.health, 15, hum.MaxHealth)` 与 3s 重连无敌护盾。
- **不重复发奖原则**：`ScoreService` 恢复整局展示统计（总分/击杀/存活），但 `runScore` 保持 `0`，防止断线刷永久金币。

---

## Bug 2：`CFrame.lookAt(pos, target)` 退化为 `NaN` 导致 Boss 消失

### 症状
Boss 召唤流程日志显示已创建，但中央广场完全看不到 Boss（或坐标变成 `NaN, NaN, NaN`）。

### 根因
计算 Boss 面向广场中心时，若 Boss 恰好生成在中心坐标 `spawnPos == centerPos`，`CFrame.lookAt(spawnPos, centerPos)` 内部归一化零向量产生 `NaN`，随后 `PivotTo` 直接将模型销毁/移出渲染空间。

### 标准防坑模式
```luau
local function safeLookAt(origin: Vector3, target: Vector3): CFrame
	local flat = Vector3.new(target.X - origin.X, 0, target.Z - origin.Z)
	if flat.Magnitude > 1e-3 then
		return CFrame.lookAt(origin, origin + flat)
	end
	return CFrame.new(origin)
end
```

---

## Bug 3：多系统争抢同一个暂停布尔锁导致教学房被野怪淹没

### 症状
新手教学房显式调用了 `MonsterService.SetNormalSpawningPaused(true, "Tutorial")` 并清空了所有僵尸，但不到 1 秒钟场上又开始狂刷野怪和宝箱。

### 根因
`BossService` 内部有每 `0.35s` 运行一次的守护逻辑 `ensureNormalSpawningActive()`，发现当前没有存活 Boss 时就无条件调用 `MonsterService.SetNormalSpawningPaused(false)`，直接覆盖了教学房的暂停状态！

### 标准防坑模式
- 为高优先级隔离场景提供**独立硬隔离开关**（例如 `MonsterService.SetTutorialIsolation(true)`、`BladeChestService.SetTutorialMode(true)`），硬隔离开启时直接短路所有常规刷怪/解暂停请求。
- 或者使用 **Reason Set（原因集合）** 维护暂停锁：`pauseReasons[reason] = true`，只有当 `next(pauseReasons) == nil` 时才真正恢复刷怪。

---

## Bug 4：跨模式切换遗留保护属性导致玩家 0 伤害

### 症状
玩家从大厅点击「新手教程」进入教学房，环绕飞刀正常转动并贴脸僵尸，但僵尸完全不掉血。

### 根因
大厅待机期间 `EmbeddedLobbyService` 给玩家与角色都设置了 `IsRespawnProtected = true`（无敌保护期间禁止受击也禁止造成伤害）。进入普通对局时 `SpawnManager` 会在 3 秒后清除它，但教学房直接传送角色进场时漏掉了清除 `IsRespawnProtected = false`！

### 标准防坑模式
封装统一的模式入场清理函数，每次切入任何战斗/教学场景时**强制显式重置**：
- `player:SetAttribute("IsRespawnProtected", false)`
- `character:SetAttribute("IsRespawnProtected", false)`
- `rootPart.Anchored = false`
- `humanoid.WalkSpeed = BaseWalkSpeed * (1 + speedBonus)`
- `player:SetAttribute("IsUpgrading", false)`

---

## Bug 5：凭记忆调用未定义函数 / 错拼 Config 字段名

### 典型案例
1. `LobbyUI.luau:2590`: `attempt to call a nil value` —— 在新增按钮回调时直接写了 `sendAction(...)`，实际该文件内用的是 `getRemote(LobbyConfig.REMOTES.LOBBY_ACTION):FireServer(...)`。
2. `BossService.luau`: 读取了 `ca.ArenaRadius`（实际为 `nil`），而 `BossConfig.CentralArena` 中真实字段名为 `DuelBoundaryRadius = 64`。

### 标准防坑模式
- 任何新增回调或读取 Config 字段前，**必须先 `read_file` 目标文件确认真实函数名与字段名**。
- 关键几何/数值常量读取增加断言或兜底值（如 `ca.DuelBoundaryRadius or 64`），防止 `nil` 算术报错静默杀掉协程。

---

## Bug 6：服务端全局 `Highlight` 破坏黑夜视野隔离

### 症状
设计要求黑夜没拿灯笼时视野缩小到 `22 studs`，但实测无灯笼玩家依然能在全图隔着黑雾看清所有发光红框僵尸。

### 根因
`MonsterAppearanceService` 在服务端直接给怪物创建了 `Highlight` 实例，Roblox 原生同步机制会将其广播给房间内所有客户端，无视每个客户端各自的灯笼状态与距离。

### 标准防坑模式
- 凡是**因人而异的视觉效果**（黑夜危险红框、灯笼视野光照、屏幕受击红边、教学指引箭头/光柱），全部放在**客户端控制器**里按本地玩家状态与距离动态创建/渐隐。
- 服务端只负责同步权威布尔/数值 Attribute（如 `HasRedLantern`、`IsNightFrenzy`）。

---

## Bug 7：客户端启动链单点崩溃拖死整套 UI

### 症状
某个次要客户端控制器（如音效或特效）报错后，玩家整个 HUD、大厅界面全部空白无法点击。

### 标准防坑模式
在 `src/client/init.client.luau` 中使用隔离启动器：
```luau
local function safeInit(name: string, fn: () -> ())
	local ok, err = xpcall(fn, debug.traceback)
	if not ok then
		warn(string.format("[ClientBootstrap] %s.Init 异常（已隔离，不影响其他模块）:\n%s", name, tostring(err)))
	end
end
```

---

## Bug 8：服务端循环依赖（Circular `require()`）与单服务异常卡死

### 症状
按 Play 后服务端没有任何日志输出，所有系统静止不动。

### 标准防坑模式
- 模块层级单向流动：`Shared/Config` ← `Shared/Template` ← `Server/*Service` ← `Server/init.server.luau`。
- 若服务 A 需要通知服务 B（例如 `BossService` 击杀 Boss 后需要 `LanternService` 掉灯笼、`BladeService` 加攻击、`PlayerProgressionService` 发经验），**绝不在 A 中 `require(B)`**，而是 A 暴露 `OnBossDied(cb)` 或 `SetKillRewardHandler(fn)`，在 `init.server.luau` 统一完成组装。
- 每次新增 `require` 后立即执行 `scripts/check_requires.ps1` 验证 `CYCLES DETECTED: NONE`。
