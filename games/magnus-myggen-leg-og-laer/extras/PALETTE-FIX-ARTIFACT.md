# Exact Palette-fix AppImage acceptance

Artifact `/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-fix-x86_64.AppImage`
SHA256 `7102237c208c0433c79a0d0838a12292fa5e1cd18091b1d9fbcc7570f902bc5e`, size433792192 bytes.
Companion `.README.txt` and `.sha256` files are beside it.

## Persistent integration
- scene_transition_edit.py is now standalone: exact original/prepared/final hashes, validated RID3833 resource descriptor, handler record, bound parameter/call bytes, complete normalized Lscr hash and expected output hash. Same-size single parameter edit; no reference-project imports or runtime development paths. Original and already transformed inputs tested; unknown hashes rejected; repeat transform idempotent.
- prepare_exe.py preserves existing legacy preparation then applies the scene transform atomically. Known previous prepared version migrates without changing its original backup. Already final version validates original backup and returns unchanged.
- build_appimage.sh includes the standalone helper; appimage_support.py's future prepared-runtime gate requires final hash.
- build_palette_appimage.sh copies the verified mounted old software image preserving timestamps and all private runtime dependencies. File-by-file audit allows only prepare_exe.py, scene_transition_edit.py and seed MAGNUS.EXE changes, then adds a build manifest. No recompiled Wine/display/helper runtime. Existing OPT/font/NLS/preloader/scaling fixes unchanged. The retained old appimage_support runtime state helper is unchanged in this artifact; the source-only preflight hash update affects future base-runtime builds, not the tested runtime path.
- host_software_probe.py supports explicit expected SHA256 for exact new-image tests; default old-image hash remains.

Build AppDir: `local/runtime/mm1-palette-package/AppDir`.
Build manifest: `AppDir/PALETTE-FIX-BUILD.json`.
Build command used mounted original, this new AppDir/cache and separate Hentet output. Existing builder downloaded appimagetool to the new private cache and completed successfully. No host install or cleanup.

## Tests actually run
`python3 -m unittest test_scene_transition_edit test_prepare test_display_depth test_software_view -v`:10 executions passed, including original preparation, legacy migration with backup unchanged, final idempotence, unsupported revision rejection,24-bit default and geometry.
`python3 -m unittest test_appimage test_software_package -v`:28 executions passed (includes inherited/repeated AppRun tests; not28 distinct scenarios).
Initial prepare tests failed because their old fixture path had been removed by prior cleanup; switched test-only source to retained original and reran successfully. TDD idempotence assertion was observed failing before the standalone implementation.

## Exact artifact game run
Evidence `local/runtime/mm1-palette-package/artifact-test/`:
- `environment.json`, `game.log`, `actions.jsonl`, paired PNG/JSON captures, `result.json`.
- Harness checked exact output hash and launched the AppImage, NOT AppDir, with fresh owned state.
- Installed EXE readback SHA256 `8a65711e38fbc455cbe55f08c3baca1dc40623215eae3ace60dff568e7bdf420`.
- Natural intro; initial room matches previous unmodified-image oracle on10800 wall pixels.
- `pair-letterB-inner-before.png`: visible B/b after normal640x480 click92,428.
- `pair-return1-inner-before.png`: first ABC return0/10800 wrong wall pixels.
- `pair-letterAmax-outer.png` and inner pair: visible A/a after mapped click58,429 while maximized3840x1011. Native viewport1348x1011 at1246,0. Black side letterboxing and composition visually checked.
- Restore640x480, wait, Escape from ABC; `pair-return2-inner-before.png`: second return0/10800, visible correct wall/furniture/characters. Both return counts compared against `local/runtime/mm1-transition-zero/baseline/pair-initial-inner-before.png`, not candidate-generated colours.
- Prior failed B acceptance is superseded ONLY for the newly observed B/b selection; exact reason for prior ignored click is not proven. Waiting and choosing B first avoids treating an in-progress A activity as readiness.

## Exit and remaining limits
After waiting in the room, two controlled Escape attempts did NOT show the expected Ja/Slut uden at gemme UI; `pair-quit-attempt-inner-before.png` remains the room. No guessed clicks were made on an invisible menu. Normal quit remains unverified.
Owned game process group explicitly SIGTERM'd:raw_exit=-15, elapsed336.827s, normal_exit_verified=false, crash_detected=false. Harness forced_cleanup=false records only its own timeout action and must NOT be called normal exit. Own game/Xvfb/viewer processes absent afterward; owned original mount stopped. Win98VM untouched.
Known intro-Escape issue, outdoor palettes, audio, saves and full playthrough remain outside acceptance. No claim these are fixed.

## Preservation
Old AppImage SHA256 still30687aa0810860aac9f4b7be5b61a64d4fc4d10d37861b14e1bb2adea57ea537.
Staged diff digest stille8ae800e2c9caf3ef22c014dfb64d7497ee311bd66f9a2bdf50b957229c44ba0.
No native-reference edits, manual saves, other projects, VM changes, commits/push or unrelated cleanup. Disk available4.2GiB after build/test.
