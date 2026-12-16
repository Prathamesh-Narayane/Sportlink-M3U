# SPORTLINK M3U Builder

Creates two playlists from the public SPORTLINK sports catalogue:

- `sportlink_dynamic.m3u`: refreshed from the catalogue whenever the builder runs.
- `sportlink_static.m3u`: a fixed snapshot created with `--snapshot`.

## Rights and safety

A URL appearing in a public API does **not** prove that it is licensed for redistribution.
This builder includes only exact HTTPS HLS (`.m3u8`) URLs explicitly placed in
`authorized_streams.json` with `"approved": true`.

It deliberately excludes DASH/MPD streams, entries with DRM/license-key fields,
URLs containing embedded player-header instructions, and URLs not explicitly allowlisted.
It does not extract streams from embedded players, bypass DRM, or obtain credentials.

## Add authorized streams

Edit `authorized_streams.json` as an array:

```json
[
  {
    "url": "https://your-authorized-host.example/live/channel/index.m3u8",
    "approved": true,
    "display_name": "My Authorized Channel",
    "group": "Sports"
  }
]
```

Use only URLs you own or have written permission to redistribute.

## Run locally

Requires Python 3.10+; no third-party packages.

```bash
python build_playlist.py
python build_playlist.py --snapshot
```

The first command updates the dynamic playlist. The second updates both playlists.

## Automatic refresh

The GitHub Actions workflow runs every 30 minutes and commits changes to
`sportlink_dynamic.m3u`. It does not overwrite the static snapshot. You can also
run it manually from the Actions tab.

## IPTV player

Use the raw GitHub URL for the dynamic playlist:
`https://raw.githubusercontent.com/Prathamesh-Narayane/Sportlink-M3U/main/sportlink_dynamic.m3u`

The static playlist is available at:
`https://raw.githubusercontent.com/Prathamesh-Narayane/Sportlink-M3U/main/sportlink_static.m3u`

## Current status

No redistribution authorization has been established for the streams in the source
catalogue. Therefore, the starter playlists contain no stream URLs until you add
approved URLs to the allowlist.
```
