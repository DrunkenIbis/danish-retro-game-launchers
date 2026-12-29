# MM1 baseline history

## Current experimental baseline: DIRDIB R3

`Magnus-Myggen-Leg-og-Laer-Experimental-DIRDIB-r3-x86_64.AppImage`  
SHA256: `8dde35a245ddbbca1d868b8e2919f771c09b05d242974986a4495c1ec5b57c6b`

R3 retains R2 and adds bottom-up 1-bit DIRDIB drawing. The rebuilt Wine modules match the gameplay-tested pair. The final package, without module overlays, reached the pond bottom and collected the worm after 70 seconds. Its test harness timed out during exit; no clean exit is claimed for that run. Earlier fresh-game testing of the same pair required saving and reloading after a black background near the sandbox. This is not a full-game or portability pass. R2 is retained as rollback and builder input. Existing user saves were not migrated.

Build: `dirdib_build.py rebuild --source SOURCE --build BUILD --work NEW_MODULES`, then `dirdib_build.py package --image R2 --modules NEW_MODULES --work NEW_PACKAGE_WORK --output NEW_IMAGE --tool EXTRACTED_APPIMAGETOOL`. The builder verifies the inputs and module hashes and refuses overwrite.

## Historical baseline — Publication-fix R2

User-approved promotion of the logging-free destination-surface publication fix.

Artifact: `/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-Subtitle-Publication-fix-r2-x86_64.AppImage`

SHA256: `aeb6bf269d47d3835cee84d7301f78752304ef8f6ea43459810feca2b81feed8`.

Automatic game-scoped activation; no diagnostic logger, arm file or manual test activation. Subtitle correction retained. Independent review passed with no blocking security or logic findings after fixture I/O and cleanup corrections.

Exact R2 packaged artifact passed fresh normal intro, bedroom Escape/No/resume, readable letter subtitle, bedroom reentry Escape/No/resume, exterior Yes/NoSave/credits and natural exit0 before cleanup. Corrected packaged fixtures passed enabled/disabled cases; 12 explicit package tests passed. Evidence: `/home/test/Appimage windows games/mm1-publication-release-r2/RESULT.md` and `verification.json`.

This supersedes the bedroom Escape failure below, not every historical game defect. Tree-hole crash, palette bands, earlier freezes, ABC second-entry crash/missing-video issues, full playthrough, audio and save/reload remain unresolved or unaccepted. The user reports that the second-machine run “virker ret godt” (works quite well); this is positive user-reported experience, not exhaustive portability or full-game acceptance. This is an experimental working baseline, not a fully validated release.

Current recipe: [UPLOAD-PUBLICATION-FIX.md](UPLOAD-PUBLICATION-FIX.md), using `publication_build.py`. Preserve its pinned input and all earlier artifacts; do not feed the output into its own recipe. No user save/state migration, commit or push accompanies this promotion.

## Historical Subtitle-fix status (superseded)


Status: explicitly user-approved working baseline, NOT fully accepted or stable/release-ready.
The user approved promotion despite the disclosed Escape/input failure; that
approval is not a passing exit or full-playability gate.

## Historical Subtitle-fix working baseline

`/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-Subtitle-fix-x86_64.AppImage`
SHA256 `01eeb39d22556ac1ee0b4a8ee8ca29e1577184377c2e7ced6061bb31196a0d79`.
The paired Wine subtitle correction is now the documented experimental default.
Original CPU-composited cursor, palette/game corrections and close recovery are
inherited unchanged from Close-fix. See [current build route](APPIMAGE.md) and
[subtitle source recipe and acceptance limits](SUBTITLE-FIX.md).

Fresh exact-artifact letter and sheet dialogues were readable, with intervening
forest/mushroom/playground navigation. Subsequent Escape attempts and a scene-exit
click were unresponsive. Cleanup exit130 was forced, NOT normal game exit.
Private evidence: `/home/test/Appimage windows games/mm1-subtitle-fresh-ui-test/RESULT.md`.
An earlier private-overlay normal quit passed, but does not override this fresh
exact-artifact failure. Cause and whether it is a regression remain unproven.

## Retained build input — NOT the current working baseline

`/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-fix-x86_64.AppImage`
SHA256 `e8a63ba8c13cbf7731cae0732050f4c346a87b8e81162289fddc108b9b2c255c`.
Preserve this image unchanged. `subtitle_build.py` MUST keep this Close-fix hash
as `BASE_SHA`; the new Subtitle-fix output must never become its own build input.
Earlier Cursor-fix (`8fc09ef171ca443e44a605b9649feb920cb80d89a702b2485e62e124f5141430`)
and palette-only artifacts remain historical provenance, not current defaults.

## Historical Subtitle-fix reports and acceptance gates
- Escape/scene-exit input nonresponse after the fresh dialogue route; normal quit gate failed/pending.
- Known tree-hole crash and outdoor upper palette band remain unresolved.
- Earlier freezes, second-ABC-entry Wine crash and ABC missing-video report (filename unknown) are not claimed fixed.
- Intro-Escape, audio, save/reload, full playthrough and second-machine portability are not accepted.

This promotion changes documentation only: no rebuild, artifact overwrite,
desktop/default-state change, commit or push.

## Retained artifact
`/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-fix-x86_64.AppImage`
SHA256 `7102237c208c0433c79a0d0838a12292fa5e1cd18091b1d9fbcc7570f902bc5e`,433792192 bytes. Companion README/checksum retained. User reports supersede any interpretation of earlier short tests as proof of overall stability.

Exact-artifact controlled acceptance previously measured0/10800 incorrect wall pixels before ABC and after two returns; A/B selections and maximize/restore worked. See PALETTE-FIX-ARTIFACT.md and LEARNRETURN-TRANSITION-TEST.md. These reports are historical bounded tests, not freeze/video acceptance.

## Historical Subtitle-fix source recipe

Use `subtitle_build.py rebuild` then `subtitle_build.py package` as documented in
[SUBTITLE-FIX.md](SUBTITLE-FIX.md), with the retained Close-fix input and fresh
work/output paths. The old builders below are provenance stages, not substitutes
for the paired-module subtitle recipe. Game assets remain private and outside Git.

## Historical reproduction and publication scope
- Production route: AppRun -> software_display.py / software_view.c -> launch.sh -> prepare_exe.py -> scene_transition_edit.py.
- Existing loader/font/NLS/preloader helpers already tracked are retained unchanged.24-bit inner display remains default.8-bit opt-in support is experimental, not enabled by this baseline.
- build_software_appimage.sh creates the software layer from a compatible original AppDir; build_palette_appimage.sh creates a separate output from the known previous software image mounted read-only. Source/game media and external build dependencies must be supplied locally; Git contains no game binaries/ISO/media.
- Palette builder validates source EXE and Wine timestamp, copies the previous runtime unchanged except the two preparation helpers and seed EXE, records its manifest and uses the existing shared AppImage builder. User-provided absolute build paths are required; do not overwrite existing output.
- Original preparation, prepared migration, final idempotence and unknown-input rejection are tested. The single validated LearnReturn transition operand is changed9→0; no palette replacement.
- Host interaction/capture helpers are optional test tools, not launch dependencies. They require python-xlib and Pillow. Use explicit test modules, never blanket discovery.
- Nonproduction graphics instrumentation, Wine prototypes and investigation scripts/docs remain locally preserved outside this publication set; none is silently activated. The separate publication manifest lists exclusions. Native reference project is read-only and not part of this repository change.

## Preservation order
Prepare/review isolated publication index first; parent performs the scoped commit. Only after a verified commit may a separately reviewed generated-data allowlist be applied. No deletion, commit or push is performed by this preparation task. Preserve user states/saves, VM disks/ISOs, original media, all Git-eligible sources/docs, and active paths.
