# Magnus & Myggen: Leg og Lær

## Current experimental baseline — Cursor-fix

The preserved baseline is `Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-fix-x86_64.AppImage`, SHA256 `8fc09ef171ca443e44a605b9649feb920cb80d89a702b2485e62e124f5141430`. See [baseline status](extras/BASELINE-STATUS.md), [current build route](extras/APPIMAGE.md) and [cursor acceptance](extras/CURSOR-FIX-ARTIFACT.md).

The original game cursor is transported through XFixes and CPU-composited with its original pixels/hotspot; no replacement artwork. Arrow, hand, help and navigation interactions were observed at normal/maximized/restored sizes. Actual scene-return clicks worked. The palette correction, game files and paired Wine runtime are unchanged; no experimental Wine patch is enabled.

**Unresolved:** freezes after some play time, a Wine crash on a second ABC entry, an ABC missing-video message (filename unknown), the first outdoor scene's top colour band, and unverified normal quit. Audio, saves and full playthrough are not accepted by this baseline. This is not a stable release.

The previous palette-only image (`7102237c208c0433c79a0d0838a12292fa5e1cd18091b1d9fbcc7570f902bc5e`) remains a historical comparison. Its two correctly coloured ABC returns are earlier evidence, not a new stability claim. Historical sections below describe earlier preparation stages; the unchanged final EXE hash is `8a65711e38fbc455cbe55f08c3baca1dc40623215eae3ace60dff568e7bdf420`.

Experimental ISO installer and Wine launcher. Supply your own original ISO;
no game files, external `MAGNUS.DIR`, or downloaded replacement executable are required.

## Install and run

From the repository root:

```sh
./games/magnus-myggen-leg-og-laer/install.sh --existing --iso /path/to/your.iso --no-launch
MM1_ISO_PATH=/path/to/your.iso ./games/magnus-myggen-leg-og-laer/launch.sh
```

Without `--iso`, the source is
`local/sources/magnus-myggen-leg-og-laer/Magnus-Myggen-Leg-og-Laer.iso`.
The shared ISO installer remains in use, including `--existing`, `--iso`, and
`--cd /dev/sr0`. No automatic media download is configured.

For this game **`--no-launch` prepares the installed tree**, not just the ISO.
`install.sh --prepare-only` is an alias for `--no-launch`.
`launch.sh --prepare-only` (or `MM1_PREPARE_ONLY=1`) prepares an existing source
without launching the game. Preparation still runs Wine initialization and
registry commands, so it requires a usable Wine display/session.

The new default runtime is
`local/runtime/magnus-myggen-leg-og-laer-allocation-v1/`; the historical runtime
is not reused. Explicit `MM1_RUNTIME_DIR`, `MM1_WINEPREFIX`, `WINEPREFIX`,
`MM1_CD_DIR`, and `MM1_INSTALL_DIR` overrides can deliberately select other
locations: avoid pointing these at an old working installation.

Dependencies: Bash, Python 3, 7z, Wine with Win16 support and matching wineserver,
coreutils (including timeout), fontconfig (`fc-match`) and Liberation Sans
fonts (`liberation-fonts` on Fedora / `fonts-liberation` on Debian-family systems).
The launcher copies these system fonts into its private runtime and sets a private
FONTCONFIG_FILE **before the first Wine initialization**. Host fonts are not changed.
`MM1_FONT_SCOPE=0` disables this, but glyph squares can return. Existing prefixes
previously initialized with all host fonts are not automatically repaired.
`MM1_WINE_BIN` selects the runner. The default install location is `C:\MM1`.
The installed directory is the game's working directory; MAGNUS.INI points
there and LINGO.INI independently sets `gCDDrive = "D"`. The ISO is extracted
and mapped as D: by default; optional loop mounting is off by default.
MMSYS.DLL remains original. MCI AVI registration and legacy Wine INIs are prepared.

## Revision-locked experimental allocation fix

`MM1_EXE_HEAP=0x2400` is explicitly exported. Other heap sizes are rejected by
this revision-locked recipe. The helper validates the executable after preparing
that NE heap value against SHA-256
`65ce3dcc0b251f1ffc4f17b6ba8ee121fb32c8a970ed3a3b58778a67df057bb0`.
It decodes the OPTLOADER segment and proves the three selected literal origins
are unique before changing only file offsets `0x30d5d..0x30d5f` from `a3220f`
to `909090`. The required final SHA-256 is
`c3d4c7c7e13d2900c7668b6946bc8882fb36ad21f0ce3770e3b4ab6b27290a38`.

`MAGNUS.EXE.original` preserves the private copy before heap/allocation edits.
Rerunning preparation is idempotent and verifies that backup; unknown revisions,
changed backups, linked executables and unsupported heap values fail closed.
The ISO itself is never patched. No CD-check or licence bypass is included.

## Evidence and limitations

**Current source fix:** the private font collection is now Liberation Sans only.
A fresh real-ISO installation passed ABC with correct A/a, return to the bedroom
and the outdoor transition. A second launch passed two entry/return cycles and
visibly displayed Æ/æ. See [extras/ABC-RETURN-FIX.md](extras/ABC-RETURN-FIX.md).
The earlier claim that the old correct-font clone passed return was inaccurate:
its retained screenshot shows a crash. Only the missing-glyph variant passed then.
The private AppImage has since been rebuilt with the Sans-only fix; its tested
route and remaining limitations are described below.

**Graphics:** the first tree-house exterior visit uses the wrong palette
(`PalC5` instead of `PalD5`) in the top 45 image rows. The extracted original
background is intact. In a direct route without ABC, going right to the neighboring
scene and back removed the band: all 28,620 sampled top-band pixels then matched
the original. This is a tested workaround, not a permanent rendering fix. See
[palette transition findings](extras/PALETTE-TRANSITION-FINDINGS.md).
Audio, save/load, normal UI exit and full-game playability remain unverified.

Historical evidence before the bounded-font fix:

The actual installer was exercised from the original ISO with an empty runtime
(`local/analysis/mm1-installer/iso-install-verification6/`). Installation completed,
the bedroom appeared, and selecting A in ABC visibly produced A/a rather than
squares. The original ISO hash remained unchanged. This test then **crashed on
return from ABC**, with a visible Wine crash dialog and an unhandled read at
FFFFFFFF / instruction 0000234C. Do not equate the harness exit0 (successful
capture/cleanup) with game success. This installer is experimental, not a fully
playable release. Color errors remain; sound, saving and normal quit are unverified.

Fresh-prefix testing also found two issues hidden by the historical prefix:
register D: as cdrom under **HKLM\\Software\\Wine\\Drives** as well as HKCU, and
close the launch-lock descriptor in Wine helper processes so preparation does
not falsely lock the subsequent launch. No CD check is patched or suppressed.
The earlier missing-glyph cloned-prefix route could return/outside; the
correct-glyph three-family variant crashed there too. Historical notes describe
older branches and should not be read as claims for this new default runtime.

`MM1_MODE=cdgame` is an unpatched direct-CD diagnostic and can still crash.
`MM1_DRY_RUN=1` prints configuration without preparing files.

## Automated tests

The tests use your private retained corpus, not redistributable game fixtures:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=games/magnus-myggen-leg-og-laer/extras \
  python3 -m unittest test_patch test_prepare test_fonts -v
bash -n games/magnus-myggen-leg-og-laer/launch.sh games/magnus-myggen-leg-og-laer/install.sh
```

Default corpus: `local/analysis/mm1-installer`; override with `MM1_TEST_CORPUS`
and optionally `MM1_TEST_EXE`. Wrapper tests stub Wine and the ISO lister; they
verify preparation, config, working directory, heap export and no-launch routing,
not real Wine gameplay. Use these named test modules rather than broad discovery:
older diagnostic scripts in extras execute experiments at import time.

## AppImage / Lutris

**Latest Mint validation:** the separate `Experimental-Mint-loader-fix` image
passed fresh and reused state runs in a clean Linux Mint 22.3 Xfce live VM
without installed Wine or a system i386 loader: ABC entry/return, A/a and Æ/æ,
outdoor navigation, save/load and normal exit. The bundled preloader helper
removes the remaining host-loader dependency. Palette defects remain; audio
signal was measured but listening quality was not verified. This is bounded
experimental acceptance, not full-game compatibility. See
[Mint preloader portability](extras/MINT-PRELOADER-PORTABILITY.md) for the
artifact hash, implementation tradeoff and test limitations.

**NLS portability correction:** a second-machine `wineserver: failed to load
l_intl.nls` failure was reproduced with host Wine data hidden and corrected by
relocating the private server loader. The rebuilt `Experimental-NLS-fix` image
passed Wine command execution and visually verified intro startup with host Wine
data hidden. Testing on the reporting machine remains pending. See
[NLS portability fix](extras/NLS-PORTABILITY-FIX.md) for the new hash and scope.

A private **423924928-byte Sans-only AppImage** was rebuilt from the clean-ISO
runtime. The actual image was FUSE-mounted read-only at a fixed path inside a
private sandbox, with original source/analysis directories hidden and fresh
writable state. Startup, ABC A/a, return to the bedroom and the outdoor transition
were visually verified. The former ABC return crash did not occur on that route.
See [AppImage verification](extras/APPIMAGE-SANS-VERIFICATION.md) for the hash,
procedure and scope. The palette issue above remains on first entry.

The earlier extract-and-run fresh-state test stalled at Wine configuration
update. The successful fixed-path FUSE test does **not** close that observation:
ordinary double-click startup and cross-distribution portability remain unverified.
The artifact remains **Experimental**, not a fully playable release.

The replacement builder, bundled-Wine launcher, packaging helpers and tests are
now published; see [build instructions](extras/APPIMAGE.md). Rebuilding requires
your own ISO, a prepared stopped runtime and the documented host prerequisites.
No copyrighted game files, ISO, extracted resources or private AppImage are
published in Git.
