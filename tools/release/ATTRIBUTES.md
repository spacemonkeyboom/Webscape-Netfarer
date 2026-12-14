# Haiku attributes in the Netfarer package (lesson from 0.2-9)

Netfarer's Deskbar icons and app signatures are **file attributes**, not file contents:

| File in the package | Attributes |
|---|---|
| `apps/Netfarer/Netfarer` (launcher) | `BEOS:L:STD_ICON`, `BEOS:M:STD_ICON`, `BEOS:APP_SIG` = `application/x-vnd.Beacon-Netfarer` |
| `apps/Netfarer/netfarer-retro` (launcher) | `BEOS:L:STD_ICON`, `BEOS:M:STD_ICON`, `BEOS:APP_SIG` = `application/x-vnd.Beacon-Netfarer-Retro` |
| `apps/Netfarer/netfarer/Netfarer` (browser binary) | `BEOS:L:STD_ICON`, `BEOS:M:STD_ICON` |
| `apps/Netfarer/netfarer/netfarer-bin` | `BEOS:L:STD_ICON`, `BEOS:M:STD_ICON` |

That is **10 attributes**. `package list -a <hpkg> | grep -c '<BEOS'` must print 10.

On Linux these attributes exist only in the Haiku build tools' attribute emulation. So:

- **`package extract` on Linux, then `package create` again, drops them all.** Netfarer 0.2-9
  was repacked that way and lost every icon in Deskbar and the "preferred app for web links"
  signatures. 0.2-10 put them back.
- Any repack must re-apply them before `package create`, as `make_release.sh` and
  `repack_0.5.sh` do: `resattr -O -o <file> icons/netfarer-icon.rsrc` on the four files, then
  `addattr -t mime BEOS:APP_SIG <signature> <launcher>` on the two launchers.
- Then check the count (10) and refuse the package otherwise.
- The host tool `rm_attrs` clears the emulated attributes **and deletes the files** (it is an
  `rm` that also removes attributes). Run it only on throw-away copies.
- The `.tar.xz` download never has attributes; only the `.hpkg` does.

`make_release.sh` is the full builder (from the unpacked test bundle, FFmpeg and libxul
builds; last used for 0.2-5; its defaults still point at the v3 FFmpeg build). 0.2-6 to 0.5
were made by repacking the previous package's contents with only the changed files swapped;
`repack_0.5.sh` is the script for 0.5. The current prefs, policies and `netfarer.env` that
ship are in `src/`.
