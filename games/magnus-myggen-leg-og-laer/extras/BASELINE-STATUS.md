# Experimental Cursor-fix baseline

Status: preservation baseline, NOT stable/release-ready.

## Current baseline

`Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-fix-x86_64.AppImage`
SHA256 `8fc09ef171ca443e44a605b9649feb920cb80d89a702b2485e62e124f5141430`.
Original dynamic cursor pixels/hotspots are transported with XFixes and composed
by the CPU presenter; no replacement artwork or Wine prototype is enabled.
Game/Wine/palette correction remain unchanged. See [current build route](APPIMAGE.md),
[cursor artifact acceptance](CURSOR-FIX-ARTIFACT.md) and
[publication verification](CURSOR-PUBLICATION-TEST.md).
Normal/maximized/restored cursor and bounded click interactions are accepted,
not full game stability. A second ABC entry produced a Wine crash; freezes,
unknown missing ABC video, outdoor top colour band and normal quit remain open.
The following palette-only details are historical provenance, not the current artifact.

## Unresolved user reports (latest)
- Freezes after some play time; timing and cause not established.
- ABC reports a missing video file; exact filename is unknown.
- Normal game exit remains unverified; last controlled test ended via targeted SIGTERM.
- Intro-Escape and outdoor palette issues are not claimed fixed. Audio/save/full playthrough remain unverified.

No new fix experiments are part of this preservation milestone.

## Retained artifact
`/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-fix-x86_64.AppImage`
SHA256 `7102237c208c0433c79a0d0838a12292fa5e1cd18091b1d9fbcc7570f902bc5e`,433792192 bytes. Companion README/checksum retained. User reports supersede any interpretation of earlier short tests as proof of overall stability.

Exact-artifact controlled acceptance previously measured0/10800 incorrect wall pixels before ABC and after two returns; A/B selections and maximize/restore worked. See PALETTE-FIX-ARTIFACT.md and LEARNRETURN-TRANSITION-TEST.md. These reports are historical bounded tests, not freeze/video acceptance.

## Reproduction and publication scope
- Production route: AppRun -> software_display.py / software_view.c -> launch.sh -> prepare_exe.py -> scene_transition_edit.py.
- Existing loader/font/NLS/preloader helpers already tracked are retained unchanged.24-bit inner display remains default.8-bit opt-in support is experimental, not enabled by this baseline.
- build_software_appimage.sh creates the software layer from a compatible original AppDir; build_palette_appimage.sh creates a separate output from the known previous software image mounted read-only. Source/game media and external build dependencies must be supplied locally; Git contains no game binaries/ISO/media.
- Palette builder validates source EXE and Wine timestamp, copies the previous runtime unchanged except the two preparation helpers and seed EXE, records its manifest and uses the existing shared AppImage builder. User-provided absolute build paths are required; do not overwrite existing output.
- Original preparation, prepared migration, final idempotence and unknown-input rejection are tested. The single validated LearnReturn transition operand is changed9→0; no palette replacement.
- Host interaction/capture helpers are optional test tools, not launch dependencies. They require python-xlib and Pillow. Use explicit test modules, never blanket discovery.
- Nonproduction graphics instrumentation, Wine prototypes and investigation scripts/docs remain locally preserved outside this publication set; none is silently activated. The separate publication manifest lists exclusions. Native reference project is read-only and not part of this repository change.

## Preservation order
Prepare/review isolated publication index first; parent performs the scoped commit. Only after a verified commit may a separately reviewed generated-data allowlist be applied. No deletion, commit or push is performed by this preparation task. Preserve user states/saves, VM disks/ISOs, original media, all Git-eligible sources/docs, and active paths.
