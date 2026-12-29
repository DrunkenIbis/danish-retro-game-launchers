# MM1 Experimental AppImage (private owned-media build)

## Current experimental baseline: DIRDIB R3

`Magnus-Myggen-Leg-og-Laer-Experimental-DIRDIB-r3-x86_64.AppImage`  
SHA256: `8dde35a245ddbbca1d868b8e2919f771c09b05d242974986a4495c1ec5b57c6b`

R3 retains R2 and adds bottom-up 1-bit DIRDIB drawing. The rebuilt Wine modules match the gameplay-tested pair. The final package, without module overlays, reached the pond bottom and collected the worm after 70 seconds. Its test harness timed out during exit; no clean exit is claimed for that run. Earlier fresh-game testing of the same pair required saving and reloading after a black background near the sandbox. This is not a full-game or portability pass. R2 is retained as rollback and builder input. Existing user saves were not migrated.

Build: `dirdib_build.py rebuild --source SOURCE --build BUILD --work NEW_MODULES`, then `dirdib_build.py package --image R2 --modules NEW_MODULES --work NEW_PACKAGE_WORK --output NEW_IMAGE --tool EXTRACTED_APPIMAGETOOL`. The builder verifies the inputs and module hashes and refuses overwrite.

## Historical package: Publication-fix R2

Logging-free, automatically game-scoped destination-surface publication correction, with the subtitle correction retained.

Artifact: `/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-Subtitle-Publication-fix-r2-x86_64.AppImage`

SHA256 `aeb6bf269d47d3835cee84d7301f78752304ef8f6ea43459810feca2b81feed8`.

Use [UPLOAD-PUBLICATION-FIX.md](UPLOAD-PUBLICATION-FIX.md) and `publication_build.py` for the current pinned build/package recipe. Independent code review passed. This exact image passed bedroom Escape/No/resume, readable subtitles, return-bedroom Escape/No/resume and exterior normal quit through credits with exit0 before cleanup. See [baseline status](BASELINE-STATUS.md) for remaining limitations. Earlier images and saves are preserved; no commit/push performed.

## Historical Subtitle-fix recipe (not the current baseline)

The user explicitly approved **Subtitle-fix** as the experimental working baseline
despite the disclosed Escape/input failure. It is not fully accepted or release-ready.
Historical artifact: `/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-Subtitle-fix-x86_64.AppImage`,
SHA256 `01eeb39d22556ac1ee0b4a8ee8ca29e1577184377c2e7ced6061bb31196a0d79`.
See [baseline status](BASELINE-STATUS.md) for open gates and
[SUBTITLE-FIX.md](SUBTITLE-FIX.md) for the pinned Wine source/configuration,
paired-module recipe, dependencies and tests.

From the repository root, after preparing the configured Wine source/build:

```sh
python3 games/magnus-myggen-leg-og-laer/extras/subtitle_build.py rebuild \
  --source "$WINE_SOURCE" --build "$CONFIGURED_BUILD" --work "$NEW_COMPONENT_WORK"
python3 games/magnus-myggen-leg-og-laer/extras/subtitle_build.py package \
  --image "$CLOSE_FIX_IMAGE" --modules "$NEW_COMPONENT_WORK" \
  --work "$NEW_PACKAGE_WORK" --output "$NEW_SUBTITLE_FIX_IMAGE" \
  --tool "$EXTRACTED_APPIMAGETOOL"
```

`CLOSE_FIX_IMAGE` is the retained
`/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-fix-x86_64.AppImage`,
SHA256 `e8a63ba8c13cbf7731cae0732050f4c346a87b8e81162289fddc108b9b2c255c`.
It remains the immutable build INPUT, not the current working baseline. Never
change `subtitle_build.py`'s `BASE_SHA` to the Subtitle-fix output hash or feed the
output back into this recipe. Preserve both artifacts; choose new work/output
paths. No rebuild or desktop launcher/state switch is required by this promotion.
Fresh letter/sheet text and intervening navigation passed; later Escape and
scene-exit input did not respond, ending with forced cleanup exit130, not normal
quit. The earlier overlay normal-quit pass does not supersede that failure.

## Historical cursor-stage route (not the finished current baseline)

The earlier experimental baseline was **Cursor-fix**, not the historical raw-Wine
image built by the command further below. This section retains its provenance. See [baseline status](BASELINE-STATUS.md)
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
bytes. It is the historical recipe for the cursor-stage artifact; byte-identical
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
exact-runtime incremental build described at the top is the current Publication-fix route.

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
