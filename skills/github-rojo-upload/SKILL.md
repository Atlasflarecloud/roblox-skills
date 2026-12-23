---
name: github-rojo-upload
description: >-
  Upload a Roblox Rojo project to GitHub with both src/ (Rojo source of truth)
  and rebuilt Studio place files (.rbxl), then create and push a version tag.
  Use when the user asks to upload/push to GitHub, release a version, 打 tag,
  上传代码, include Studio place files, or publish a Rojo + Studio snapshot.
---

# GitHub + Rojo + Studio 上传发布技能

把 Roblox 项目按「Rojo 源码 + Studio place 快照」一并上传到用户的 GitHub，并打版本 tag。

## 硬规则

1. **默认不要改玩法代码**：除非用户明确要求修 bug / 改功能，否则只做构建、提交、推送、打 tag。
2. **唯一代码源是 `src/`**（`default.project.json` 映射 Shared / Server / Client）。
3. **Studio place 必须由 Rojo 现烤**：上传前重建 `zhuandao_release.rbxl`（战斗服）和 `lobby.rbxl`（若有 `lobby.project.json`），不要上传过期的手工 `.rbxl`。
4. **永远不要提交密钥**：确认 `.env.local`、API Key、cookie 在 `.gitignore` 内。
5. **只在用户明确要求时 commit / push / tag**；本技能被触发即视为用户要求上传与打 tag。

## 适用仓库约定（zhuandao 模板）

| 路径 | 含义 |
| --- | --- |
| `src/` | Rojo 源码（必须上传） |
| `default.project.json` / `lobby.project.json` / `syncback.project.json` | Rojo / Syncback 工程 |
| `zhuandao_release.rbxl` | 最新战斗服 Studio 快照（Rojo build 产物） |
| `lobby.rbxl` | 大厅服 Studio 快照（若有） |
| `docs/`、`README.md` | 协作与打开方式说明 |
| `Place1.rbxl` | 旧烘焙文件，通常不要当最新源；除非用户点名 |

远程示例：`https://github.com/Atlasflarecloud/zhuandao.git`

## 标准流程（Windows PowerShell）

在仓库根目录执行：

### 1) 用 Rojo 重建 Studio place（含进 Git 的 Studio 内容）

```powershell
rojo build default.project.json -o zhuandao_release.rbxl
if (Test-Path lobby.project.json) {
  rojo build lobby.project.json -o lobby.rbxl
}
```

### 2) 暂存要上传的内容

```powershell
git add src default.project.json lobby.project.json syncback.project.json zhuandao_release.rbxl lobby.rbxl docs README.md
# 按用户要求可额外加入：reports tools assets extracted_monsters GAME_MECHANICS_AND_STATS.md
git status -sb
```

不要 `git add`：`.env.local`、`sourcemap.json`、`*.rbxl.lock`、临时 `tmp/`。

### 3) 提交

PowerShell 用文件传 commit message（避免编码问题）：

```powershell
$msg = @"
Release <TAG>: ship Rojo src + rebuilt Studio places.

"@
[System.IO.File]::WriteAllText("$env:TEMP\commit-msg.txt", $msg)
git commit -F "$env:TEMP\commit-msg.txt"
Remove-Item "$env:TEMP\commit-msg.txt" -Force
```

若无变更可提交，跳过 commit，继续确认远程已是目标提交。

### 4) 推送 main

```powershell
git push -u origin HEAD
```

### 5) 打 tag 并推送 tag

用户说 `V1.0` 就用字面 `V1.0`（不要擅自改成 `v1.0.0`，除非用户要求）：

```powershell
git tag -a "V1.0" -m "V1.0: Rojo src + Studio places release"
git push origin "V1.0"
git ls-remote --tags origin "V1.0*"
```

若 tag 已存在：先告知用户，未经明确允许不要 `git tag -d` / `--force`。

### 6) （可选）GitHub Release

仅在 `gh auth status` 已登录时：

```powershell
gh release create "V1.0" --title "V1.0" --notes "Rojo src + rebuilt Studio places"
```

未登录则跳过，并告诉用户：**commit + tag 已在 GitHub**，Release 页可稍后手动补。

## Syncback（仅当用户要把 Studio 里改过的内容收回 Git）

方向与日常 `rojo serve` 相反：

```powershell
# 干跑
rojo syncback syncback.project.json --input studio_snapshot.rbxl --dry-run --list -y
# 正式写回 src/
rojo syncback syncback.project.json --input studio_snapshot.rbxl -y
```

然后再走上面的「重建 place → commit → push → tag」。

## 完成后回复用户

简洁中文汇报：

1. GitHub 仓库 URL  
2. 最新 commit hash 与标题  
3. tag 名与是否已 push  
4. 已包含：`src/` + 重建后的 `.rbxl`  
5. 协作者打开方式提醒：`rojo serve` + Studio Rojo Connect，或打开最新 `zhuandao_release.rbxl` 再 Connect  

## 常见故障

| 现象 | 处理 |
| --- | --- |
| `gh` 未登录 | `git push` / `git push origin <tag>` 仍可用；Release 可跳过 |
| push 要登录 | 让用户完成 Git Credential Manager / `gh auth login` |
| Studio 跑旧代码 | Drafts 覆盖或未 Connect Rojo；见协作指南，不要改用户无关文件 |
| 误改了玩法文件 | 立即停止；本技能默认只构建与上传 |

## 触发话术示例

- 「上传到我的 GitHub」
- 「包括 Rojo 和 Studio 的一并上传」
- 「打 tag V1.0」
- 「按之前方式上传代码」
