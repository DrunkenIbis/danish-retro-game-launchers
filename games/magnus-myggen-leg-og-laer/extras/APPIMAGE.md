# MM1 Experimental AppImage (private owned-media build)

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
