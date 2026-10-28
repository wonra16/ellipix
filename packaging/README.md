# Packaging the local desk

| Path | What | State |
|---|---|---|
| `uv/` | wheel for `uv tool install` (desk server, front end, sample workspace, local runtime) | works: built and started on a Turkish path with spaces on Windows |
| `windows/portable.py` | portable Windows folder/zip: Python 3.14.8 embeddable + MCP server wheels from `uv.lock` (hash-checked) + node.exe 24.21.0 (pinned, SHA256-checked) + desk, Radar, MCP, connect, experience pack; double-click `Ellipix.cmd` (desk + MCP on 127.0.0.1:7798), `Ellipix-Baglan.cmd` (agent + pack, asks first), `Ellipix-Paketi-Geri-Al.cmd` (undo); nothing installed | works: clean profile without Python or Node on PATH (`tests/test_portable_windows.py`: desk, first-run starter, 15 MCP tools, Claude Code / Codex / Cursor entries, pack hooks on the bundled node, undo) |
| release page `/indir` (`deploy/indir-yayin.sh`, `hazirla.py --zip --manifest https://beta.getrotahq.com/indir` after `portable.py` (the zip must carry `app/masaustu`)) | zip + `surum.json` in `/opt/rotahq/indir`; `surum.json` public (version, SHA256, notes, zip address), the zip behind the trial login or a signed-in desk's account token (Caddy `forward_auth` to the account cloud); desks read `https://beta.getrotahq.com/indir/surum.json` by default | script ready; uploading is the owner's step |
| updates (`apps/desk/yerel/update.py`, design `docs/updates.md`) | check → notes → one click → backup outside the data → SHA256-checked download → swap → new migrations → health; automatic rollback (old program + backed-up data) | works on the portable package (`tests/test_portable_windows.py::test_update_backs_up_swaps_migrates_and_rolls_back`); the release manifest is the owner's outward step |
| `windows/install.ps1` | one step: uv (brings Python) + Ellipix + start, no admin | script ready; clean-machine timing pending |
| `unix/install.sh` | same for macOS and Linux | script ready; needs a Mac/Linux run |
| Windows installer (.exe), macOS `.app`/dmg, Linux AppImage | single-click files, unsigned with a "How do I?" box (U10) | planned 13 Nov; needs Inno Setup / a Mac runner in CI |

Try locally: `uv tool install ./packaging/uv` then `ellipix start`.
`ELLIPIX_SOURCE=<path or wheel>` (the old `ROTAHQ_SOURCE` still works) makes the install scripts use a local build instead of the published name.
Publishing to PyPI and making the GitHub release are the owner's steps (outward actions).
