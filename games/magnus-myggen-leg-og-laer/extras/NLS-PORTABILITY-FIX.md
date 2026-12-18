# Bundled wineserver NLS lookup correction

## Reported failure

On another machine the Sans-only AppImage stopped with:

```
wineserver: failed to load l_intl.nls
wine client error:0: recvmsg: Connection reset by peer
```

The original package contains `usr/share/wine/nls/l_intl.nls` as a regular
5654-byte file. It was not omitted from the package.

## Reproduction and cause

The original image SHA256 is
`f33b2622264bb9d7c56ee900d042e00d26d389d66985f899b0f610b06ca419b9`.
Its real wineserver, run foreground in a private bwrap PID namespace, remained
running until the intentional three-second deadline when host NLS data was
visible. Hiding `/usr/share/wine` and `/usr/local/share` reproduced exactly
`wineserver: failed to load l_intl.nls`, exit 1.

Wine's server/unicode.c resolves `/proc/self/exe` and derives the NLS location
relative to that executable directory. With explicit ELF-loader invocation,
that executable is the loader, not mm1-wineserver.elf. The former loader location
inside AppDir/lib64 therefore made the server miss AppDir/usr/share/wine/nls;
host fallback paths concealed this on the build machine. WINEDATADIR does not
control this server lookup.

The wrapper now uses a **regular copy**, not a symlink, of the bundled 64-bit
loader at `usr/bin/mm1-server-loader`. The canonical builder creates that copy
after library collection/link resolution. The client loader remains unchanged.
The server's executable-relative `../share/wine/nls` now resolves inside the
bundle. Missing loader still fails closed, without host fallback.

Reference: https://github.com/wine-mirror/wine/blob/master/server/unicode.c
Source inspection supports the mechanism; the original/fixed runtime control
establishes the particular packaging failure independently.

## Verification

- New wrapper regression failed against the old loader selection, then passed.
  It also checks missing private server-loader rejection and paths with spaces.
- `test_appimage test_fonts`: 10 tests passed; shell syntax and scoped diff checks
  passed. The deleted private original-media corpus was not recreated to rerun
  unrelated EXE patch tests.
- Fixed actual Wine client printed `MM1_NLS_OK`, exit 0, with host NLS hidden.
- A new actual AppImage was built from a copy of the previous image; only both
  Wine wrappers and the additional loader changed. Game/seed contents were not
  edited. The original image was preserved.
- The new image was FUSE-mounted read-only and tested through AppRun in private
  bwrap/Xvfb with fresh writable state, host Wine NLS and host Wine32 tree hidden.
  Its game intro was visually confirmed at 45 seconds. The launcher was still
  running before intentional test cleanup. This is startup/intro evidence, not
  renewed full-game, audio, save/load, normal exit or other-machine acceptance.

New artifact in Hentet:
`Magnus-Myggen-Leg-og-Laer-Experimental-NLS-fix-x86_64.AppImage`

Size: 423924928 bytes.
SHA256: `e1462666a0f78a104f69cf985fb574fcc7566a76ca16e16cc524c93e7d2cc403`.

The previously reported palette defect and other Experimental limitations remain.
The reporting machine still needs to test this new artifact. No system Wine
installation or deletion of that machine's existing game state is required by
this correction.
