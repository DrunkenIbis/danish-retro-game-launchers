# MM1 Experimental AppImage (private owned-media build)

## Current default documented route: palette + original cursor

The current experimental baseline is **Cursor-fix**, not the historical raw-Wine
image built by the command further below. See [baseline status](BASELINE-STATUS.md)
for its checksum and known failures. Do not distribute owned game media or images
in Git. All paths below are private user-supplied inputs/outputs.

For an exact-runtime rebuild, mount the retained **Palette-fix** image read-only
(`7102237c208c0433c79a0d0838a12292fa5e1cd18091b1d9fbcc7570f902bc5e`):

```sh
/path/to/Palette-fix.AppImage --appimage-mount
# Keep that command alive; use the mount path it prints in another terminal.
BASE_APPDIR=/printed/read-only/mount \
APPDIR=/private/build/new-Cursor.AppDir \
OUTPUT_APPIMAGE=/private/output/new-Cursor-fix.AppImage \
CACHE_DIR=/private/build/cache \
APPIMAGETOOL_BIN=/path/to/appimagetool \
XFIXES_LIB=/lib64/libXfixes.so.3 \
bash games/magnus-myggen-leg-og-laer/extras/build_cursor_appimage.sh
```

Requirements: Bash, Python 3.11+, C compiler with X11 headers/link library,
libXfixes and its dependency closure, the shared builder's AppImage tooling and
FUSE for mounting. Override `XFIXES_LIB` on non-Fedora layouts. Existing display
libraries must match the baseline exactly; the builder refuses silent upgrades.
The output AppDir/image must not exist, and must not overlap input paths. Retain
Wine's original `wine.inf` mtime: ordinary extraction may reset it and invalidate
the seed generation. Never point builds at user saves/state.

This copies the known palette-fixed runtime, compiles the current `software_view.c`,
bundles/audits XFixes, records `CURSOR-FIX-BUILD.json` and preserves game/Wine/palette
bytes. It is the reproducible recipe for the accepted artifact; byte-identical
compressed output across toolchains/timestamps is not promised. The existing
Cursor-fix image was already built by this recipe; no redundant large rebuild is
required when its embedded source and presenter match the publication source.

For a source installation using your own original ISO and compatible paired Wine
runtime, the historical base builder below is only the first stage. Finish with
`build_software_appimage.sh` using the resulting AppDir as `BASE_APPDIR`, fresh
`APPDIR`/`OUTPUT_APPIMAGE`, and explicit `XVFB_BIN`, `XKBCOMP_BIN`, `XKB_ROOT`,
`XTST_LIB`, `XFIXES_LIB` and build-tool paths. This normal software-layer builder
also compiles the cursor presenter and bundles XFixes; cursor support is not
limited to the incremental builder. Current `prepare_exe.py` supplies the palette
transition correction when preparing the seed. Do not run `build_palette_appimage.sh`
on that already corrected seed: that historical migration requires the older
prepared EXE. The from-ISO chain requires fresh runtime acceptance; the retained
exact-runtime incremental build is the validated artifact route.

## Historical base builder (not the finished current baseline)

This packages the canonical allocation-v1 launcher and its unchanged patch helpers,
not the obsolete standalone wrapper. The Sans-only font fix passed fresh-ISO
ABC entry/return and outdoor navigation in the source installation. The older
three-family build crashed on return. This is not full playability or packaged
first-launch acceptance; graphics issues remain. No upload is intended.

From the repository root:

```sh
./games/magnus-myggen-leg-og-laer/install.sh --existing --iso /path/to/your.iso --no-launch
APPIMAGETOOL_BIN=/path/to/appimagetool \
bash games/magnus-myggen-leg-og-laer/extras/build_appimage.sh --no-download
```

Use `--appdir-only` to stop before compression. `APPDIR`, `DIST_DIR`, `CACHE_DIR`
and `OUTPUT_APPIMAGE` override outputs. Default seed is the stopped
`local/runtime/magnus-myggen-leg-og-laer-allocation-v1`; prepare it first using the
canonical installer and your own ISO. This builder intentionally refuses an
unprepared ISO-only input. Default AppDir is under ignored `local/runtime/mm1-appimage-build`.
Only the Wine32 DLL tree, matching Wine 11.21 server, dependency closure and NLS
are copied; unnecessary Wine64 DLLs are omitted. Copies use reflinks when available.
Allow disk space for AppDir, compressed image and a separate writable test state.

Run the image (or `AppDir/AppRun`) with `MM1_APPIMAGE_STATE_DIR=/private/test/state`.
Default state is `$XDG_DATA_HOME/magnus-myggen-leg-og-laer-experimental`, falling
back to `~/.local/share`. State is seeded atomically and persists; an incomplete
existing state is rejected. CD resources are read-only and mapped as D:. A real
AppImage mount is read-only; extracted AppDir media is also chmod read-only.
The state directory is trusted private user storage, not a sandbox boundary.

Host Bash, Python 3, coreutils, flock, an X11 display, kernel 32-bit execution,
and compatible graphics/audio services remain prerequisites. This is not a promise
of all-distribution portability. Bundled ELF loaders select bundled dependencies;
there is no host-Wine fallback. `dependency-audit.txt` records the build audit.
A private Liberation fontconfig is set before any Wine invocation; no host fc-match
is used. The seed strips user files and external drive links, and relocates cached
Liberation mappings to private C:\\windows\\Fonts. Runtime Z: is generated for Wine.

Fast packaging tests (no Wine or display):

```sh
python3 -m unittest discover -s games/magnus-myggen-leg-og-laer/extras -p test_appimage.py
```

Real AppImage startup, fonts, sound/save/quit and ABC return must
still be checked in a private Xvfb/bwrap session after each build.
