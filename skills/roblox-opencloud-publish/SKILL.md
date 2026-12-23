---
name: roblox-opencloud-publish
description: Cross-platform Roblox experience publishing & media upload workflow using Rojo + Roblox Open Cloud API (no browser cookie or OS-specific tooling required). Covers place publishing, 1:1 icon & 16:9 thumbnail upload via open-use thumbnail-personalization-api, metadata setup, and clear user escalation paths whenever blocked by Roblox permissions, licenses, Studio locks, or age/ID verification. Trigger when the user asks to publish a Roblox game, upload Roblox icons/thumbnails, configure Open Cloud API keys, or automate Roblox releases.
---

# Roblox Open Cloud Publish Skill

Cross-platform, all-agent workflow to build and publish a Roblox experience (`.rbxl`) plus its 1:1 Icon and 16:9 Thumbnail via **Rojo + Roblox Open Cloud API**.

Works on **Windows, macOS, and Linux** using only **Rojo** and **Python 3 standard library** (zero third-party pip packages, zero `.ROBLOSECURITY` cookies).

---

## 1. Prerequisites & Security Rules

1. **Never commit secrets**: Always store credentials in `.env.local` and verify `.env.local` is in `.gitignore`.
2. **Required `.env.local` variables**:
   ```env
   ROBLOX_API_KEY=<Open Cloud API Key>
   ROBLOX_UNIVERSE_ID=<Universe ID>
   ROBLOX_PLACE_ID=<Root Place ID>
   ```
3. **Required Open Cloud API Key Scopes** (on `https://create.roblox.com/dashboard/credentials`):
   - `universe-places`: `write` (for publishing `.rbxl` place versions)
   - `assets`: `read`, `write` (for patching Place `icon` and `previews`)
   - `universe-thumbnail`: `read`, `write` (for uploading open-use approved images via `thumbnail-personalization-api`)

---

## 2. Standard Publishing Workflow

### Step A: Build & Publish Place (`.rbxl`)
Run the bundled cross-platform Python script from the Roblox project root (where `default.project.json` and `.env.local` live):

```bash
python3 <SKILL_DIR>/scripts/publish_place.py
# Or specify custom output / env file:
python3 <SKILL_DIR>/scripts/publish_place.py --project default.project.json --out build.rbxl --env .env.local
```

What it does:
1. Finds `rojo` (`PATH`, `~/.rojo/bin/rojo`, or `~/.rokit/bin/rojo`) and runs `rojo build -o <out>`.
2. Uploads the binary `.rbxl` to:
   `POST https://apis.roblox.com/universes/v1/{universeId}/places/{placeId}/versions?versionType=Published`
3. Prints the published `versionNumber` and live game URL `https://www.roblox.com/games/{placeId}`.

### Step B: Upload & Bind Icon (1:1) and Thumbnail (16:9)
> **Critical Roblox API Insight**: Uploading an image with `POST /assets/v1/assets` creates a private asset that fails `PATCH ?updateMask=icon` with `"Icon asset ID must be open use."`
> Always upload game icons and thumbnails via `POST /thumbnail-personalization-api/v1/universes/{universeId}/thumbnails/uploads` first — Roblox returns an **approved open-use `assetId`** that succeeds on both `updateMask=icon` and `updateMask=previews`!

```bash
python3 <SKILL_DIR>/scripts/upload_media.py --icon assets/icon.jpg --thumbnail assets/thumbnail.jpg
```

What it does:
1. Uploads each image via `thumbnail-personalization-api` and polls `/uploads/status` until `assetId` is returned.
2. Applies the 1:1 icon via multipart `PATCH https://apis.roblox.com/assets/v1/assets/{placeId}?updateMask=icon` (`request={"assetId":"<id>","icon":"assets/<iconAssetId>"}`).
3. Applies the 16:9 thumbnail via multipart `PATCH https://apis.roblox.com/assets/v1/assets/{placeId}?updateMask=previews` (`request={"assetId":"<id>","previews":[{"asset":"assets/<thumbAssetId>"}]}`).
4. Polls both operations until `done: true` and verifies there are no errors.

### Step C: Metadata & Public Visibility (Creator Hub)
If the experience is brand new (`未命名的体验` / `Untitled Experience`), update the following in Creator Hub (or via browser automation if authenticated):
- **Game Details**: `https://create.roblox.com/dashboard/creations/experiences/{UNIVERSE_ID}/game-details`
  - Name, Promo text, Description, Genre (note: genre can only be changed once every 3 months), and check **Enable Studio Access to API Services** if using DataStore.
- **Public Visibility & Audience**: `https://create.roblox.com/dashboard/creations/experiences/{UNIVERSE_ID}/manage-audience`
  - Click **Publish to Roblox / Continue**, answer the 2 quick age-suitability questions, and publish.

---

## 3. Permission, License & Blocker Escalation Guide

**RULE**: Whenever publishing is blocked by missing permissions, licenses, verification, or locks, **STOP and tell the user the exact cause and the exact URL / UI click path to resolve it**. Never attempt to bypass authentication or read browser cookies.

| Blocker / Error | Root Cause | Tell the User Exactly Where to Operate |
| :--- | :--- | :--- |
| **No Experience / No Universe ID yet** | Open Cloud API can only update an existing Experience; it cannot create a brand-new Experience from scratch. | Open the `.rbxl` file in **Roblox Studio** → **File → Publish to Roblox...** (`Alt+P` on Win / `Cmd+P` on Mac) → **Create** once. Then get `Universe ID` & `Place ID` from `https://create.roblox.com/dashboard/creations`. |
| **`401 Unauthorized` / `403 Forbidden`** on place publish or media upload | Missing/expired API Key or missing scopes (`universe-places:write`, `assets:read+write`, `universe-thumbnail:read+write`). | Open **Creator Hub → Open Cloud → API Keys**: `https://create.roblox.com/dashboard/credentials` → Edit or create the key → add `universe-places` (`write`), `assets` (`read`, `write`), `universe-thumbnail` (`read`, `write`) → **Save**. |
| **`409 Conflict`: `Save failed. Server is busy...`** | The cloud place is currently open in **Roblox Studio** or locked by **Team Create**. | Close the cloud place window in **Roblox Studio** (or go to **Studio → View → Team Create → Turn Off**), then re-run `publish_place.py`. |
| **`InvalidArgument: Icon asset ID ... must be open use`** | Asset was uploaded via raw `POST /assets/v1/assets` instead of `thumbnail-personalization-api`. | Re-upload using `scripts/upload_media.py` (which uses `thumbnail-personalization-api` to obtain an open-use asset ID). |
| **Experience is Private / Only visible to 16+ players** | Roblox requires audience confirmation for public launch, and requires ID + 2FA + Maturity Questionnaire to unlock **Under-16** players. | Open **Manage Audience**: `https://create.roblox.com/dashboard/creations/experiences/<UNIVERSE_ID>/manage-audience` → Complete **Verify Identity (ID)**, **Enable 2-Step Verification (2FA)**, and **Maturity & Content Questionnaire**. |
| **Mesh / Image API checkbox disabled** | Account has not completed 13+ government ID age verification. | Open **Roblox Account Settings**: `https://www.roblox.com/my/account#!/info` → complete **Verify My Age** with a government-issued ID. |
| **Developer Products (Robux items) not charging live** | `RobuxProductId` is `0` or not created in Creator Hub. | Open **Monetization → Developer Products**: `https://create.roblox.com/dashboard/creations/experiences/<UNIVERSE_ID>/monetization/developer-products` → create each product and paste the generated Product IDs into game config. |
| **DataStore fails in Studio (`403` / API Services disabled)** | Studio API access toggle is off. | Open **Game Details**: `https://create.roblox.com/dashboard/creations/experiences/<UNIVERSE_ID>/game-details` → check **Allow Studio Access to API Services** → **Save**. |
| **Browser tool blocked on login or local file upload** | Isolated browser has no session, or MCP sandbox blocks local disk uploads. | Use `publish_place.py` and `upload_media.py` via Open Cloud API instead of browser uploads. If Creator Hub UI login is still needed, ask the user to sign in directly at `https://www.roblox.com/login`. |
