---
name: zhuandao-git-release-collab
description: 处理 zhuandao 的 Git/DVC 提交流程、多人分支切换与未完成工作交接、project_updates.json/assets.dvc 冲突解决，以及 dev 合并 main 与打附注 Tag（vX.Y）发版。
---

# zhuandao Git, Branch Collab & Release Tagging

## Trigger

- 用户要求：上传/推送到 GitHub、拉取 `dev` 最新代码、切到同事分支体验或续做未完成工作、解决 PR/合并冲突、或把 `dev` 合并到 `main` 并打版本 Tag（如 `v1.1`/`v1.2`/`v1.3`）。

## Hard Rules

- **绝不污染 `main`**：切到同事分支（如 `feat/dev-work`、`feat/idea-*`）体验或排查前，先检查 `git status`；本地有未提交改动时先安全暂存或说明，切回 `main` 后验证工作区干净。
- **接手同事分支铁律**：检查同事分支遗留工作时，以**该分支自身 `git log` / `git diff` 与代码现状**为准，不要用自己的旧策划覆写同事方案。
- **先 DVC 后 Git**：只要改动了 `assets/` 或 `.rbxl`/`.rbxm`，必须先 `.\tools\dvc_sync.ps1 -Mode push`（或 `dvc add` + `dvc push`），再 `git commit` + `git push`；严禁把未纳管大二进制或 MinIO 密钥提交到 Git。
- **不丢失队友更新记录**：`tools/workbench/project_updates.json` 冲突时，必须做**语义合并**（保留双方 `timeline` 条目、按日期倒序去重并更新 `baseline`），严禁粗暴 `--ours`/`--theirs` 覆盖。

## Standard Workflows

### 1. 常规拉取与同步

```powershell
git fetch --all --prune
.\tools\dvc_sync.ps1 -Mode pull
dvc status
```

- 确认输出 `Data and pipelines are up to date.` 后再向用户汇报新增了哪些需要 Studio 导入的精模/贴图/音频素材。

### 2. 高频冲突速解

- **`assets.dvc` 冲突**：
  1. `git checkout --theirs assets.dvc; dvc pull`
  2. 将本地新增/修改的大资产放回 `assets/`
  3. `dvc add assets; dvc push; git add assets.dvc; git commit`
- **`tools/workbench/project_updates.json` 冲突**：
  1. 解析两边 JSON，合并 `timeline`（按 `id` 去重、最新在前）、校准 `baseline.commit`/`updatedAt`；
  2. 用 `python -m json.tool tools/workbench/project_updates.json > $null` 校验合法 JSON 后提交。

### 3. 发版与在 `main` 打附注 Tag（`vX.Y`）

1. 先按 `zhuandao-workbench-sync` 确认 `tools/workbench/project_updates.json` 已写入本次更新，大资产已 `dvc push`。
2. 提交并推送 `dev`：`git push origin dev`。
3. 切回 `main` 并拉取合并：`git checkout main; git pull origin main; git merge --ff-only dev`（若不能 ff，先在 `dev` 解决冲突或明确使用标准 merge）。
4. 创建带完整更新摘要的附注标签并推送：
   ```powershell
   git tag -a vX.Y -m "Release vX.Y: <核心更新摘要>"
   git push origin main
   git push origin vX.Y
   ```
5. 汇报时附上：commit hash、变更模块表（玩法/地图/怪物/UI/工具）、改动统计与远端 tag 确认。
