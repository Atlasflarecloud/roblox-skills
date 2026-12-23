# 《暮色尸潮》（Dusk Horde）长期开发规则 — PROJECT_RULES.md

> 本文档为本项目的长期权威开发规范。每次开始任何新任务前必须先阅读本文档及同级 4 份记忆文档。

---

## 一、AI 执行模型规则（已重置，长期生效）

1. **正式废除旧的双模型分工规则**：此前曾短暂要求 Claude/Cloud 与 Gemini 分别负责代码与建模/UI 的协作规则现已**正式废除**（历史经验完整保留在 `PROJECT_EXPERIENCE.md` 中）。
2. **统一由 Gemini 全权执行**：本项目的所有工作——包括但不限于场景建模、武器/设施建模、美术材质光照、UI 视觉设计、Luau 客户端与服务端代码、玩法逻辑、测试验证与 Bug 修复——**全部统一由 Gemini 完成**。
3. **禁止擅自切换模型**：未经项目负责人（用户）明确同意，禁止切换到其他 AI 模型。
4. **异常暂停机制**：如 Gemini 当前不可用、额度不足或无法执行某项操作，必须立即暂停并向用户说明，不得擅自切换模型或绕过限制。

---

## 二、项目定位、技术栈与美术红线

- **游戏名称**：《暮色尸潮》（Dusk Horde）
- **平台与技术栈**：Roblox Studio + Luau (`--!strict`) + Rojo (`7.7.1`)
- **Rojo 同步配置**：[default.project.json](default.project.json)，默认端口 `localhost:34875`
  - `ReplicatedStorage.Shared` → `src/shared`
  - `ServerScriptService.Server` → `src/server`
  - `StarterPlayer.StarterPlayerScripts.Client` → `src/client`
  - 严禁擅自修改 `default.project.json` 既有映射，严禁覆写 `Workspace` / `Lighting` 映射块。
- **美术方向**：欧美末日生存冒险、中等写实 Roblox 3D、低饱和度写实配色、暖色夕阳与现代军事生存 UI。严禁日系二次元、低幼玩具风、科幻基地风或血腥断肢表现。
- **玩法红线**：
  - 枪械射击是主要输出，防御设施为辅助（不可做成纯自动塔防）。
  - 所有职业免费，所有玩家均可放置/维修/出售设施，严禁付费卖强度（纯外观付费，且 MVP 不做商业化）。
  - 严格遵守 MVP 0.1 分阶段边界（阶段 1 地图与基础控制 → 阶段 2 基础枪械 → 阶段 3 僵尸系统 → 阶段 4 游戏币与商城 → 阶段 5 沙袋/地雷/机枪塔 → 阶段 6 突击兵/工程兵与昼夜循环 → 阶段 7 多人优化与结算），**严禁擅自提前开发下一阶段内容**。

---

## 三、工程质量与服务端安全红线

1. **服务端权威**：弹药、射速、换弹、伤害、金币（`Coins`）、DataStore 持久化（含跨服 `SessionLock` 与单调版本号防竞态）、职业选择与被动加成（统一由 `ClassConfig` 查表不重复叠加）、昼夜循环时钟、击杀奖励、购买扣款与库存发放等关键状态均由服务端计算与校验；客户端仅提交 `itemId`/`classId`/输入意图与负责本地展示，绝不信任客户端价格、伤害或时间。
2. **单向无环依赖（DAG）**：`Shared/Config` → `Shared/Template` → `Server/Services` → `Server/init.server.luau`；严禁服务端模块互相 `require`。
3. **客户端隔离启动**：`src/client/init.client.luau` 中所有控制器 `Init()` 必须包在 `xpcall(fn, debug.traceback)` 中，防单点故障拖死整套 UI。
4. **生命周期零泄漏**：所有服务与控制器必须带 `isInitialized` 幂等守卫；`PlayerRemoving`、`CharacterRemoving`、`Died` 事件必须成对断开并清理引用。
5. **严禁伪造资产**：无现成音效/动画资源时，允许构建播放框架与空槽位，**严禁编造不存在的 `AssetId`**。
6. **严禁擅自破坏原生相机**：除策划明确授权的 `Y` 键 `Player.CameraMode` 切换、右键瞄准 `FieldOfView` 缩放、第三人称持枪 `Humanoid.CameraOffset` 越肩偏移与阶段 5 `E` 键操作机枪塔专用视角（退出/死亡/销毁时立即恢复 `Custom` 并交还 `CameraViewController`）外，禁止篡改 `CurrentCamera.CameraType` 或重写整套默认摄像机逻辑。
7. **僵尸与怪物模型复用红线**：僵尸与怪物优先复用已接入的 `src/shared/MonsterKit`（源自 `c:\roblox-map\zhuandao\extracted_monsters\kit\`），统一放在 `Workspace.Zombies` 容器管理并使用 `Zombies` 碰撞组避免互卡；禁止散落至 `Workspace` 根目录，禁止无理由重做整套僵尸模型；死亡僵尸必须立即关闭 `CanQuery`/`CanTouch` 避免尸体挡子弹。
8. **继承上个项目的成熟工程经验**：每次开发前同步参考全局实战避坑库 `C:\Users\zzr\.gemini\config\skills\roblox-game-lessons-and-patterns\SKILL.md` 与 `C:\Users\zzr\.gemini\config\skills\roblox-rojo-workflow\SKILL.md`。

---

## 四、防重复开发与资产保护机制

1. **禁止重复造轮子**：动工前必须核对 `PROJECT_MODULES.md` 与真实源码；已有功能优先复用或最小修复，禁止无理由推倒重写或创建第二套同类系统。
2. **禁止重蹈覆辙**：动工前必须检索 `PROJECT_EXPERIENCE.md`；凡已验证失败的方案，不得盲目再次尝试。
3. **保护已有成果**：不得擅自删除已有地图、模型、脚本、RemoteEvent 契约或历史失败记录。

---

## 五、每次任务的固定 9 步执行流程

1. **读取长期记忆**：依次读取 `PROJECT_RULES.md`、`PROJECT_PROGRESS.md`、`PROJECT_EXPERIENCE.md`、`PROJECT_MODULES.md`、`PROJECT_TODO.md`。
2. **核查真实源码**：对照当前仓库实际文件与代码，不凭记忆猜测字段或状态。
3. **检索历史经验**：核查本项目及上个项目的成功/失败经验，规避已知坑。
4. **确认任务边界**：明确本轮只做什么、不做什么，避免重复开发或越界。
5. **制定最小方案**：优先局部修复与复用，减少无关改动。
6. **由 Gemini 执行**：统一完成建模、UI、代码与修复。
7. **执行验证三件套**：依次运行 `check_requires.ps1`、`static_audit.ps1`、`rojo build`，并在条件允许时进行 Studio 实机测试。
8. **维护长期记忆**：更新 `PROJECT_PROGRESS.md`、`PROJECT_EXPERIENCE.md`、`PROJECT_MODULES.md`、`PROJECT_TODO.md`。
9. **如实汇报并停止**：严格区分「代码已完成 / 静态检查通过 / Rojo 构建通过 / Studio 单人实测通过 / 多人实测通过 / 已验收完成」，汇报后立即停止等待用户验收。
