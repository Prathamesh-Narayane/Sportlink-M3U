#!/usr/bin/env python3
"""Build authorized SPORTLINK M3U playlists from the public sports catalogue.

Only streams whose exact URL appears in authorized_streams.json are included.
DRM/MPD entries and entries with license keys are always excluded.
"""
import argparse
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_URL = "https://sportlink-api.pages.dev/sports.json"
ROOT = Path(__file__).resolve().parent
ALLOWLIST = ROOT / "authorized_streams.json"
DYNAMIC_OUT = ROOT / "sportlink_dynamic.m3u"
STATIC_OUT = ROOT / "sportlink_static.m3u"


def fetch_catalogue():
    req = urllib.request.Request(
        API_URL, headers={"User-Agent": "SportlinkM3UBuilder/1.0"}
    )
    with urllib.request.urlopen(req, timeout=25) as response:
        return json.loads(response.read().decode("utf-8"))


def load_allowlist():
    data = json.loads(ALLOWLIST.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("authorized_streams.json must contain a JSON array")
    # Exact URLs only: no wildcard, host-wide, or substring matching.
    return {
        item["url"]: item
        for item in data
        if isinstance(item, dict)
        and item.get("url")
        and item.get("approved") is True
    }


def clean(value):
    return str(value or "").replace("\r", " ").replace("\n", " ").strip()


def build_entries(catalogue, approved):
    # Support either a top-level array or an object containing "matches".
    matches = catalogue if isinstance(catalogue, list) else catalogue.get("matches", [])
    entries = []
    for match in matches:
        category = clean(match.get("category")) or "Sports"
        title = clean(match.get("title")) or "Live event"
        for stream in match.get("streams", []):
            url = clean(stream.get("url"))
            # Strict safety filter: direct HTTPS HLS only, explicitly allowlisted.
            if not url.startswith("https://") or ".m3u8" not in url.lower():
                continue
            if "|" in url or stream.get("key") or clean(stream.get("type")).upper() != "M3U8":
                continue
            if url not in approved:
                continue
            approval = approved[url]
            channel = clean(approval.get("display_name") or stream.get("name") or title)
            group = clean(approval.get("group") or category)
            entries.append((group, channel, url))

    # Remove duplicate URL/name pairs while preserving catalogue order.
    seen, unique = set(), []
    for item in entries:
        key = (item[1], item[2])
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def write_playlist(path, entries, label):
    lines = [
        "#EXTM3U",
        f"#PLAYLIST:{label}",
        f"# Generated: {datetime.now(timezone.utc).isoformat()}",
    ]
    for group, name, url in entries:
        lines.append(f'#EXTINF:-1 group-title="{group}",{name}')
        lines.append(url)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--snapshot",
        action="store_true",
        help="also create/update the static snapshot",
    )
    args = parser.parse_args()

    approved = load_allowlist()
    catalogue = fetch_catalogue()
    entries = build_entries(catalogue, approved)
    write_playlist(
        DYNAMIC_OUT, entries, "SPORTLINK Dynamic (authorized allowlist)"
    )
    print(f"Updated {DYNAMIC_OUT.name}: {len(entries)} authorized entries")
    if args.snapshot:
        write_playlist(STATIC_OUT, entries, "SPORTLINK Static Snapshot")
        print(f"Updated {STATIC_OUT.name}: {len(entries)} entries")


if __name__ == "__main__":
    main()
