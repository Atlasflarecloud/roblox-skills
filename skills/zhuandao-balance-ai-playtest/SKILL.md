---
name: zhuandao-balance-ai-playtest
description: 指导 zhuandao 数值平衡重构、反后期无敌曲线设计、Boss 差异化定位与小怪机制设计，以及同步运行 ai_playtest_sim.py 输出 HTML 数值看板与验收门禁。
---

# zhuandao Balance, Boss Design & AI Playtest Loop

## Trigger

- 用户要求：调整难度曲线、解决后期无敌/刮痧、设计新关卡 Boss/小怪技能差异化、更新 `tools/ai_playtest_sim.py`、或跑 AI 压测并打开 HTML 数值看板验收。

## Core Balance Principles (Proven)

1. **防后期数值爆炸铁律**：
   - 玩家攻击、转速、暴击等局内成长**严禁指数乘法无限叠爆**；采用**加法叠加 + 层数上限 + 混池稀释**（当前为 `SpinBlade EX + 8 主动 + 7 属性/实用被动` 16 项混池），延缓单技能速成型。
   - 怪物/Boss 采用**三轴动态缩放（关卡进度 × 人数 × 队伍等级 Lv.1~35 封顶）**；Boss 配备**常态重甲 + 软 DPS 漏桶（溢出衰减）**，防止高配构筑瞬秒 Boss。
2. **Boss 差异化与可反制博弈**：
   - 每位关卡 Boss 须配备 **≥ 3 个零重复原创技能**，并形成鲜明的「高压威慑 → 明确易伤输出窗」节奏（如撞墙破甲眩晕 1.8s + `1.35×` 易伤、白霜古龙空战吐息俯冲后落地喘息 4.5s + `+35%` 易伤）。
   - 同关多位 Boss 必须做**血甲/移速/爆发三角差异化**（如脆皮高爆法王 / 极速刺客 / 重甲巨坦 / 空战爆发），拉开 TTK 梯度（20–30s 差），但通过数据调参让同关 Boss 综合胜率高度收敛。
3. **小怪按名字与造型定制机制**：
   - 严禁新关卡小怪全部换皮扑咬/平移冲锋；必须依据名称与 3D 造型设计专属机制与独立射弹/光环/地形残留（参考 `FrostfallMonsterAbilities.luau`）。

## Standard AI Playtest Workflow

1. **先对齐仿真器与现役代码（最易遗漏）**：
   - 每次修改波次事件、昼夜规则、技能池、道具爆率或 Boss 技能后，先检查并同步 `tools/ai_playtest_sim.py`（如已取消昼夜交替改为 30 波进度事件，仿真器必须同步），确保模拟维度涵盖：各关通关率、三兵器胜率、单 Boss 胜率与 TTK、各技能伤害占比、各类怪物/Boss 致死伤害分布与道具掉落统计。
2. **运行全量压测并生成可导航看板**：
   ```powershell
   python tools/ai_playtest_sim.py
   ```
   - 同步刷新 `reports/ai_playtest/dashboard.html` 与 `docs/balance-sheet.html`，提供本地可打开路径/地址供用户审阅。
3. **上线前平衡验收门禁（以 900 局压测为基准）**：
   - **关卡递增**：4 关总体通关率严格单调递进（参考基线：`~80% → ~70% → ~52% → ~40%`），Boss 均 TTK 随关卡递增；
   - **兵器公平**：飞刀 / 苦无 / 战斧胜率极差 `≤ 5%`；
   - **同关 Boss 收敛**：同关不同 Boss 胜率极差 `≤ 12%`，同时保持高攻脆皮 vs 重甲巨坦 TTK 明显分化；
   - **玩家分层**：萌新随机构筑能爽通前两关，高手与稳健流在高难关具备清晰操作收益。
4. **收尾联动**：
   - 平衡改完确认达标后，按 `zhuandao-workbench-sync` 更新 `project_updates.json`，并在 Studio 给出对应 `/unlock`、`/boss <key>` 等实机验证指令。
