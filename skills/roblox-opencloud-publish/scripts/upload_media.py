#!/usr/bin/env python3
"""Cross-platform Roblox Icon & Thumbnail uploader via Open Cloud API (Windows / macOS / Linux).
Uses only Python 3 standard library.

Uploads images through `thumbnail-personalization-api` first so Roblox issues an
approved open-use Asset ID (preventing `Icon asset ID must be open use` errors),
then binds them to the Place via `PATCH /assets/v1/assets/{placeId}`.
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path


def load_env_file(env_path: Path) -> None:
    if not env_path.is_file():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


def build_multipart(parts: list[tuple[str, str | None, str, bytes]]) -> tuple[bytes, str]:
    """Build a multipart/form-data body.
    Each part is (field_name, filename_or_None, content_type, data_bytes).
    """
    boundary = f"----RobloxOpenCloud{uuid.uuid4().hex}"
    chunks: list[bytes] = []
    for name, filename, content_type, data in parts:
        chunks.append(f"--{boundary}\r\n".encode("ascii"))
        if filename is not None:
            disp = f'Content-Disposition: form-data; name="{name}"; filename="{filename}"\r\n'
        else:
            disp = f'Content-Disposition: form-data; name="{name}"\r\n'
        chunks.append(disp.encode("utf-8"))
        chunks.append(f"Content-Type: {content_type}\r\n\r\n".encode("ascii"))
        chunks.append(data)
        chunks.append(b"\r\n")
    chunks.append(f"--{boundary}--\r\n".encode("ascii"))
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


def http_json(url: str, method: str, api_key: str, body: bytes | None = None, content_type: str | None = None) -> dict:
    headers = {"x-api-key": api_key}
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        print(f"\n[ERROR] HTTP {e.code} on {method} {url}:\n{err_body}", file=sys.stderr)
        if e.code in (401, 403):
            print(
                "\n>>> PERMISSION REQUIRED:\n"
                "Open https://create.roblox.com/dashboard/credentials and add:\n"
                "  - 'assets': read, write\n"
                "  - 'universe-thumbnail': read, write",
                file=sys.stderr,
            )
        raise SystemExit(1)


def upload_open_use_image(api_key: str, universe_id: str, file_path: Path) -> int:
    mime = mimetypes.guess_type(file_path.name)[0] or "image/jpeg"
    body, ct = build_multipart([("files", file_path.name, mime, file_path.read_bytes())])
    print(f"Uploading {file_path.name} to Universe {universe_id} via thumbnail-personalization-api...")
    up = http_json(
        f"https://apis.roblox.com/thumbnail-personalization-api/v1/universes/{universe_id}/thumbnails/uploads",
        "POST",
        api_key,
        body=body,
        content_type=ct,
    )
    op_id = (up.get("fileToOperationIdDict") or {}).get(file_path.name)
    if not op_id:
        raise RuntimeError(f"Unexpected upload response: {up}")

    qs = urllib.parse.urlencode({"operationIds": op_id})
    status_url = f"https://apis.roblox.com/thumbnail-personalization-api/v1/universes/{universe_id}/thumbnails/uploads/status?{qs}"
    for _ in range(20):
        time.sleep(2)
        st = http_json(status_url, "GET", api_key)
        item = (st.get("uploadThumbnailStatusDict") or {}).get(op_id)
        if item and item.get("assetId"):
            asset_id = int(item["assetId"])
            mod = item.get("moderationStatus", "Unknown")
            print(f"  -> Asset ID: {asset_id} (moderationStatus={mod})")
            return asset_id
    raise TimeoutError(f"Timed out waiting for thumbnail upload status for {file_path.name}")


def patch_place_metadata(api_key: str, place_id: str, update_mask: str, request_obj: dict) -> None:
    req_bytes = json.dumps(request_obj).encode("utf-8")
    body, ct = build_multipart([("request", None, "application/json", req_bytes)])
    print(f"Applying updateMask={update_mask} to Place {place_id}...")
    op = http_json(
        f"https://apis.roblox.com/assets/v1/assets/{place_id}?updateMask={update_mask}",
        "PATCH",
        api_key,
        body=body,
        content_type=ct,
    )
    op_path = op.get("path")
    if not op_path:
        raise RuntimeError(f"Unexpected PATCH response: {op}")

    for _ in range(20):
        time.sleep(2)
        res = http_json(f"https://apis.roblox.com/assets/v1/{op_path}", "GET", api_key)
        if res.get("done") is True:
            if res.get("error"):
                raise RuntimeError(f"PATCH failed: {json.dumps(res, ensure_ascii=False)}")
            print(f"  -> Applied {update_mask} successfully!")
            return
    raise TimeoutError(f"Timed out waiting for PATCH operation {op_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Upload Roblox Place Icon and/or Thumbnail via Open Cloud.")
    parser.add_argument("--icon", default="", help="Path to 1:1 square icon image (.jpg/.png)")
    parser.add_argument("--thumbnail", default="", help="Path to 16:9 thumbnail image (.jpg/.png)")
    parser.add_argument("--env", default=".env.local", help="Path to .env.local")
    parser.add_argument("--universe-id", default="", help="Override ROBLOX_UNIVERSE_ID")
    parser.add_argument("--place-id", default="", help="Override ROBLOX_PLACE_ID")
    args = parser.parse_args()

    if not args.icon and not args.thumbnail:
        parser.error("Provide at least one of --icon or --thumbnail")

    cwd = Path.cwd()
    load_env_file(cwd / args.env)

    api_key = os.environ.get("ROBLOX_API_KEY", "").strip()
    universe_id = (args.universe_id or os.environ.get("ROBLOX_UNIVERSE_ID", "")).strip()
    place_id = (args.place_id or os.environ.get("ROBLOX_PLACE_ID", "")).strip()

    if not api_key or not universe_id or not place_id:
        print(
            "[BLOCKED] Missing ROBLOX_API_KEY / ROBLOX_UNIVERSE_ID / ROBLOX_PLACE_ID in .env.local.\n"
            "Configure your Open Cloud key at https://create.roblox.com/dashboard/credentials",
            file=sys.stderr,
        )
        return 2

    if args.icon:
        icon_path = Path(args.icon)
        if not icon_path.is_file():
            print(f"[ERROR] Icon file not found: {icon_path}", file=sys.stderr)
            return 1
        icon_id = upload_open_use_image(api_key, universe_id, icon_path)
        patch_place_metadata(api_key, place_id, "icon", {"assetId": place_id, "icon": f"assets/{icon_id}"})

    if args.thumbnail:
        thumb_path = Path(args.thumbnail)
        if not thumb_path.is_file():
            print(f"[ERROR] Thumbnail file not found: {thumb_path}", file=sys.stderr)
            return 1
        thumb_id = upload_open_use_image(api_key, universe_id, thumb_path)
        patch_place_metadata(
            api_key,
            place_id,
            "previews",
            {"assetId": place_id, "previews": [{"asset": f"assets/{thumb_id}"}]},
        )

    print(f"[OK] Media update complete! View at https://www.roblox.com/games/{place_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
