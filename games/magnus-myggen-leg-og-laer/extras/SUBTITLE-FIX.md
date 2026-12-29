# Experimental MM1 subtitle correction

This package was the explicitly user-approved **experimental working baseline**,
despite the disclosed Escape/input failure. It is now superseded by Publication-fix R2;
see [current baseline](BASELINE-STATUS.md). It was not fully accepted or stable.
The prior Close-fix image remains preserved as immutable build input; promotion
does not overwrite it or change the builder's input hash.

Historical artifact and immutable input to `publication_build.py`:
`/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-Subtitle-fix-x86_64.AppImage`
SHA256 `01eeb39d22556ac1ee0b4a8ee8ca29e1577184377c2e7ced6061bb31196a0d79`.
See [baseline status](BASELINE-STATUS.md) and [build entry guidance](APPIMAGE.md).
Independent review and exact-package visual acceptance remain separate gates;
a successful build or baseline promotion does not establish full gameplay.

## Promotion evidence and failed exit gate

Independent source review and seven fresh packaging tests passed before promotion.
The fresh exact-artifact GUI test verified readable letter and sheet dialogues
and intervening forest/mushroom/playground navigation. Subsequent Escape attempts
and a scene-exit click were unresponsive. Exit130 was forced cleanup, NOT normal
quit; ja / Slut uden at gemme / credits were not exercised in that run.
Private evidence: `/home/test/Appimage windows games/mm1-subtitle-fresh-ui-test/RESULT.md`.
An earlier private-overlay normal quit passed but does not supersede this latest
exact-artifact failure. The cause and whether this is a regression remain unknown.
The user approved this working baseline with that failure disclosed; normal exit
and continued input responsiveness remain failed/pending acceptance gates.

## Scope

`wine-11.21-bottom-up-p8.patch` changes three Wine source files only. Positive
height 8bpp Win16 DIB/DIRDIB chooses a private bottom-up P8 format. Its storage
still aliases the caller bitmap. Public D3DDDIFMT_P8 remains top-down. Packed
1/4bpp, palettes, fonts and other formats are unchanged by this patch.
`gdi.exe16` and `win32u.so` MUST be replaced together. Never deploy one alone.
The paired bytes and input/output source hashes are pinned in `subtitle_build.py`.

No new game/asset edit is included. The existing heap, scene-palette, intro,
software-scaling, original-cursor and close-recovery changes and private Wine
wrappers remain exactly as in the pinned Close-fix image. There is no host Wine
fallback. This does not fix the known tree-hole crash or upper palette band.
Audio, save/reload, full playthrough and second-machine portability are not
established by subtitle fixtures.

## Provenance and reproducibility

Immutable Close-fix build INPUT (not the promoted working baseline):
`/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-fix-x86_64.AppImage`.
Keep `subtitle_build.py`'s `BASE_SHA` pinned to this input, never to its output.
Build-input image SHA256:
`e8a63ba8c13cbf7731cae0732050f4c346a87b8e81162289fddc108b9b2c255c`.
Wine source lineage: Fedora `wine-11.21-1.fc45.src.rpm`, matching Wine 11.21
and staging 11.21 tarballs, staging `patchinstall.py --all`, plus the already
retained compatible-bitmap correction. This is the reduced experimental
`--disable-tests --without-x --without-wayland` component configuration, NOT a
reproduction of all Fedora package options. The initial paired control and
candidate were tested separately; reduced build equivalence beyond those
controls is not claimed. Source RPM identity is not signature authentication.

Prepare the matching i686 development sysroot (glibc, freetype and dependencies)
and configure the retained source in a sibling build directory:

```sh
CC="gcc -m32 --sysroot=$PWD/../sysroot -B$PWD/../sysroot/usr/lib/" \
CFLAGS=-O2 \
LDFLAGS="-L$PWD/../sysroot/usr/lib -Wl,-rpath-link,$PWD/../sysroot/usr/lib" \
FREETYPE_CFLAGS="-I$PWD/../sysroot/usr/include/freetype2" \
FREETYPE_LIBS=-lfreetype \
PKG_CONFIG_SYSROOT_DIR="$PWD/../sysroot" \
PKG_CONFIG_LIBDIR="$PWD/../sysroot/usr/lib/pkgconfig" \
../wine-11.21/configure --disable-tests --without-x --without-wayland
```

The supported incremental rebuild uses that existing configured build and
source, copies only its build tree with mandatory reflinks, stages the three
source files, applies the patch with zero fuzz, and builds through read-only
namespace overlays. It never writes to the original build/source. New work
paths are mandatory. The exact final binary hashes are a fail-closed gate;
a different toolchain/configuration requires independent validation, not
editing the pins to make the gate pass. SOURCE_DATE_EPOCH=1798403817 reproduces
the verified PE timestamp/checksum without binary editing. An initial rebuild
without it differed only in those header fields; it was rejected and retained.

```sh
python3 subtitle_build.py rebuild --source "$WINE_SOURCE" \
  --build "$CONFIGURED_BUILD" --work "$NEW_COMPONENT_WORK"
python3 subtitle_build.py package --image "$CLOSE_FIX_IMAGE" \
  --modules "$NEW_COMPONENT_WORK" --work "$NEW_PACKAGE_WORK" \
  --output "$NEW_SUBTITLE_FIX_IMAGE" --tool "$EXTRACTED_APPIMAGETOOL"
```

Paths are explicit parameters, not dependencies on a local diagnostic folder.
Packaging owns its baseline mount and overlays only the small recipe extras
and both verified modules. It preserves wine.inf/seed timestamps and rejects
existing output (including dangling symlinks), overlaps, insufficient space,
source/pair mismatch and missing provenance. Publication is a no-overwrite hard
link on the same filesystem; its staging link is retained, not a second copy.
No automatic deletion, commit, push or default switch occurs.

## Reproducible tests

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest test_subtitle_package test_close_package -v
python3 run_subtitle_fixtures.py --image "$EXACT_IMAGE" --sha256 "$IMAGE_SHA256" \
  --seed "$DISPOSABLE_PREPARED_PREFIX" --output "$NEW_FIXTURE_OUTPUT"
```

The fixture runner compiles the two C sources with i686-w64-mingw32-gcc,
uses only fully allocated self-owned bitmaps, a cloned prefix and a private
24-bit Xvfb/network-isolated namespace. It records the actual bound module
file hashes, not process maps. Orientation uses the real PE32-to-WOW
CreateDC16 path: positive AND negative heights must display subtitle pixels.
Baseline is expected RED (positive blank); patched pair expected GREEN.
The public fixture covers DIB1/4/8/24/32, compatible bitmap, clipping, blitting,
DIBINDEX and public D3DKMT P8; inspect public P8 physical rows to confirm the
retained top-down contract. These fixtures are not a game screenshot oracle.

For full acceptance of a new artifact, mount that exact image, compare every file
and symlink against the Close-fix input (only paired modules/new recipe files may
differ), then run its actual AppRun/MAGNUS.EXE in a separate disposable state.
Verify letter and sheet text visually, forest/mushroom/playground/sandbox
navigation, Escape -> ja -> Slut uden at gemme -> credits -> exit0 BEFORE
cleanup. Keep screenshots, module identities and receipts private, never in Git.
No debugger, Frida, attachment, process memory or process-map inspection is
needed. A denied runtime action must be handed to the main conversation with
its exact command, not retried through another access route.
