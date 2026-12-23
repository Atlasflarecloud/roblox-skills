# Roblox 可复用成功架构蓝图（Proven Patterns）

以下 6 套架构已在完整动作生存游戏中经受多轮迭代验证，可直接作为新游戏的起手模板。

---

## 1. 单 Place 零配置「大厅公服 + 独立战局私服」隔离架构

无需一开始就折腾复杂的 Multi-Place 配置，通过自动识别服务器实例角色即可用**同一份代码**同时支持 Studio 本地开发与线上房间物理隔离：

```luau
local IS_STUDIO = RunService:IsStudio()
local IS_RESERVED_MATCH_SERVER = (not IS_STUDIO) and (game.PrivateServerId ~= "") and (game.PrivateServerOwnerId == 0)
local IS_DEDICATED_LOBBY_SERVER = (not IS_STUDIO) and (not IS_RESERVED_MATCH_SERVER)
```

- **线上公共大厅服（`IS_DEDICATED_LOBBY_SERVER`）**：暂停所有刷怪零负载，专注匹配/组队/排行榜/商店/新手教程入口；发车时调用 `TeleportService:ReserveServer(targetPlaceId)` 拉起全新物理隔离私服，并写入 `MemoryStoreSortedMap` 会话票据。
- **线上独立战局私服（`IS_RESERVED_MATCH_SERVER`）**：跳过大厅直接开战，每 15s 续期存活心跳；维护 1Hz 玩家实时快照镜像支持断线无损重连。
- **Studio 本地测试（`IS_STUDIO`）**：同一进程内高空隔离大厅与地面战场平滑切换，并加装**防误重置硬保护**（场上已有他人战斗时不重置场地）。

---

## 2. 纯原生 R6 积木建模 + 六档视觉进化 + 一键跨项目提取

- **零外部资产风险**：全部角色/怪物/Boss/道具均用原生 `Part` / `WedgePart` / `CornerWedgePart` + `Motor6D` + `WeldConstraint` 搭建，无审核延迟、无跨账号权限失效。
- **精准接地公式**：标准 R6 `LegSize.Y = 2.0`、`RootSize.Y = 1.6`、`HipHeight = 0` → `FootToRootOffset = LegSize.Y + RootSize.Y / 2 = 2.8 studs`。放大为 Boss 时通过 `model:ScaleTo(scale)`，接地高度严格按 `groundY + FootToRootOffset * scale` 计算。
- **幂等外观换档**：所有装饰件集中放入 `model.EvolutionDecor` 文件夹并记录 `AppliedAppearanceTier` Attribute；换档先清旧容器再建新件，死亡时 `CleanupOnDeath` 一键销毁防浮空残片。
- **高性能统一程序动画**：客户端单一 `RunService.Stepped` 驱动 `Workspace.Monsters` 下全部存活怪物的 `Motor6D.Transform`（绝不改 `C0/C1`），超过 `170 studs` 自动距离裁剪，百怪同屏零 GC 压力。
- **跨游戏提取**：可将模型工厂封装为零业务依赖的独立 `MonsterModelFactory.luau` + `MonsterModelKit.rbxm` + `MonsterShowcase.rbxl`，拖进任意新游戏 `ReplicatedStorage` 即用。

---

## 3. Attribute + 单调递增 `Seq` 零抖动双端同步协议

适用场景：血量、飞刀数、等级经验、连杀、特感怪技能预警、受击飘字、Boss 怒吼等高频状态与瞬时事件。

- **为什么加 `Seq`**：如果连续两次触发相同的技能提示（例如 `SpecialSkillNoticeKey = "SpitterSpit"`），直接写入相同字符串**不会**再次触发 `GetAttributeChangedSignal`！
- **标准写法**：
  - 服务端：先写数据属性（`Key` / `Pos` / `Amount`），最后将 `XxxSeq` 加 1。
  - 客户端：只监听 `GetAttributeChangedSignal("XxxSeq")`，回调里再读取对应数据属性并展示横幅/音效/飘字。
- **收益**：相比每帧发 `RemoteEvent` 更省带宽，天然支持断线重连后自动同步最新静态状态。

---

## 4. 大厅独立单人交互式新手教程房间设计

**反面教训**：不要在正式匹配对局中途暂停弹长篇文字教程（既打断多人节奏，玩家也看不进去）。

**最佳实践**：
1. **入口放在大厅**，点击进入专属单人隔离教学房间（线上 `ReserveServer` 1 人房，Studio 本地硬隔离）。
2. **教学场地完全干净**：开启刷怪与宝箱硬隔离，严禁任何杂怪、随机宝箱干扰玩家注意力。
3. **分幕引导 + 实操验收**：每幕设定明确目标（移动 → 环绕攻击 → 拾取经验升级 → 打宝箱 → 逐一单独拉出每个特殊怪体验技能 → 规则/多人败北判定说明），达成即自动推进。
4. **特殊怪孤立演示 + 实时反馈**：每次只刷 1 只目标特感怪，特感怪释放技能（如喷吐酸液、自爆、破刀）瞬间弹出醒目提示横幅解释机制与破解方法。
5. **强 3D 方向引导**：在脚底前方绘制动态地面双箭头 `>>` 指向当前目标点 + 目标位置竖起半透明天空光柱与地面全息圆环，玩家绝不迷路。

---

## 5. 可反制、有节奏的 Boss 与成长数值架构

- **移速博弈闭环**：Boss 追踪大圈移速严格锚定玩家基础移速（`16 studs/s`），玩家通过局内升级拿到移速加成（`+4% ~ +20%`）后即可靠走位甩开追踪圈，使移速词条具有真实战术价值。
- **Boss 三拍破甲循环**：`红线预警（1.2s）` → `高速冲撞` → `撞击决战圈边界眩晕 1.8s + 1.35x 易伤窗口`，鼓励玩家引 Boss 撞墙打爆发，而非枯燥站撸。
- **单人/多人差异化容错**：
  - 单人模式死亡不直接判负，采用递增复活时间（`5s -> 6s -> 7s...`）保留局内构筑继续挑战；
  - 多人模式仅在全员同时处于阵亡状态时触发「挑战失败」，队友存活期间可拖时间等队友复活翻盘。
- **动态四选一升级池**：满级词条自动从候选池剔除，保证每次升级选项 100% 有效无废卡。

---

## 6. 零摄像机干扰的分区 HUD 布局规范

- **严禁碰 `CurrentCamera`**：保留 Roblox 原生玩家操控手感；响应式缩放仅监听 `ScreenGui:GetPropertyChangedSignal("AbsoluteSize")` 调整各容器 `UIScale`。
- **屏幕分区互不重叠**：
  - 左上：仅保留最高频 1~2 项核心计数（删去冗余已转移进升级系统的旧条目）；
  - 顶部居中：生存时间 + 昼夜状态 + Boss 巨型血条（含延迟掉血白条与狂暴/破甲标牌）；
  - 左下：圆形饰品槽（如黄灯笼状态圆标，平时不占地，需要时高辨识度提示）；
  - 底部居中：血量条 + 经验条；
  - 居中模态：升级四选一卡 / 胜负结算卡。
