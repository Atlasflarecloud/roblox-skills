#!/usr/bin/env python3
"""Cross-platform Roblox Place builder & Open Cloud publisher (Windows / macOS / Linux).
Uses only Python 3 standard library + Rojo CLI.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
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


def find_rojo() -> str:
    found = shutil.which("rojo")
    if found:
        return found
    home = Path.home()
    ext = ".exe" if os.name == "nt" else ""
    candidates = [
        home / ".rojo" / "bin" / f"rojo{ext}",
        home / ".rokit" / "bin" / f"rojo{ext}",
        home / ".aftman" / "bin" / f"rojo{ext}",
        home / ".cargo" / "bin" / f"rojo{ext}",
    ]
    for c in candidates:
        if c.is_file():
            return str(c)
    raise FileNotFoundError(
        "Rojo CLI not found on PATH or in ~/.rojo/bin, ~/.rokit/bin, ~/.aftman/bin.\n"
        "Install Rojo from https://github.com/rojo-rbx/rojo/releases or via Rokit."
    )


def print_permission_hint(status: int, body: str, universe_id: str, place_id: str) -> None:
    print(f"\n[ERROR] Roblox Open Cloud returned HTTP {status}:", file=sys.stderr)
    print(body, file=sys.stderr)
    if status in (401, 403):
        print(
            "\n>>> PERMISSION REQUIRED:\n"
            "1. Open https://create.roblox.com/dashboard/credentials\n"
            "2. Ensure your API key includes 'universe-places' with 'write' permission.\n"
            "3. Verify ROBLOX_API_KEY in .env.local matches the active key.",
            file=sys.stderr,
        )
    elif status == 409:
        print(
            "\n>>> STUDIO / TEAM CREATE LOCK DETECTED (409 Conflict):\n"
            "1. Close this cloud place if it is currently open in Roblox Studio.\n"
            "2. Or disable Team Create in Roblox Studio (View -> Team Create -> Turn Off).\n"
            "3. Re-run this script after closing Studio.",
            file=sys.stderr,
        )
    elif status == 404:
        print(
            f"\n>>> EXPERIENCE / PLACE NOT FOUND (Universe={universe_id}, Place={place_id}):\n"
            "1. If this is a brand-new game, publish it ONCE from Roblox Studio (File -> Publish to Roblox... / Alt+P).\n"
            "2. Verify Universe ID and Place ID at https://create.roblox.com/dashboard/creations",
            file=sys.stderr,
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Build with Rojo and publish to Roblox Open Cloud.")
    parser.add_argument("--project", default="default.project.json", help="Rojo project file")
    parser.add_argument("--out", default="", help="Output .rbxl path (defaults to <cwd-name>.rbxl)")
    parser.add_argument("--env", default=".env.local", help="Path to .env.local")
    parser.add_argument("--universe-id", default="", help="Override ROBLOX_UNIVERSE_ID")
    parser.add_argument("--place-id", default="", help="Override ROBLOX_PLACE_ID")
    parser.add_argument("--skip-build", action="store_true", help="Upload existing .rbxl without running Rojo")
    args = parser.parse_args()

    cwd = Path.cwd()
    load_env_file(cwd / args.env)

    api_key = os.environ.get("ROBLOX_API_KEY", "").strip()
    universe_id = (args.universe_id or os.environ.get("ROBLOX_UNIVERSE_ID", "")).strip()
    place_id = (args.place_id or os.environ.get("ROBLOX_PLACE_ID", "")).strip()

    if not api_key:
        print(
            "[BLOCKED] ROBLOX_API_KEY is missing.\n"
            "Create an Open Cloud API key with 'universe-places:write' at:\n"
            "  https://create.roblox.com/dashboard/credentials\n"
            "and save it to .env.local (ignored by git).",
            file=sys.stderr,
        )
        return 2

    if not universe_id or not place_id:
        print(
            "[BLOCKED] ROBLOX_UNIVERSE_ID or ROBLOX_PLACE_ID is missing.\n"
            "If this is your first publish, publish once from Roblox Studio (File -> Publish to Roblox...),\n"
            "then copy the Universe ID and Place ID from:\n"
            "  https://create.roblox.com/dashboard/creations",
            file=sys.stderr,
        )
        return 2

    out_path = Path(args.out) if args.out else cwd / f"{cwd.name}.rbxl"

    if not args.skip_build:
        rojo = find_rojo()
        print(f"[1/2] Building {out_path} with Rojo ({rojo})...")
        subprocess.run([rojo, "build", args.project, "-o", str(out_path)], check=True)
    elif not out_path.is_file():
        print(f"[ERROR] File not found: {out_path}", file=sys.stderr)
        return 1

    data = out_path.read_bytes()
    url = f"https://apis.roblox.com/universes/v1/{universe_id}/places/{place_id}/versions?versionType=Published"
    print(f"[2/2] Publishing {len(data):,} bytes to Universe={universe_id}, Place={place_id}...")

    req = urllib.request.Request(
        url,
        data=data,
        method="POST",
        headers={
            "x-api-key": api_key,
            "Content-Type": "application/octet-stream",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
            ver = payload.get("versionNumber", "?")
            print(f"[OK] Published successfully! VersionNumber: {ver}")
            print(f"     Game URL: https://www.roblox.com/games/{place_id}")
            return 0
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        print_permission_hint(e.code, body, universe_id, place_id)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
