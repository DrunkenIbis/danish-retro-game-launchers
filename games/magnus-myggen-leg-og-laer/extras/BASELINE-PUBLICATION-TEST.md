# Baseline publication verification

This is preservation of the experimental software-scaling/palette-fix baseline, not a freeze/video fix. User reports of a freeze after some play time and an ABC missing-video error are recorded in BASELINE-STATUS.md; filename unknown.

## Isolated publication test

Starting repository HEAD: `fe2eb5053d8f3de51bac6bf25886d4c2d09da821` (main).
The publication index was initialized from HEAD and populated only with explicitly listed MM1 files. Root README and every other game's staged/unstaged changes were excluded. All unchanged dependencies were taken from HEAD, not the dirty working tree. A fresh checkout-index snapshot preserved executable modes.

From the isolated publication snapshot, explicit modules:
`test_scene_transition_edit test_prepare test_display_depth test_software_view test_appimage test_software_package`
returned38 passing test executions. This includes inherited/repeated AppRun tests; it is not38 unique gameplay scenarios. Corpus tests used the retained original game read-only; the test corpus is not published.
A separate untouched HEAD snapshot ran its existing test_appimage suite:9 executions passed. New modules absent in HEAD were tested in the publication snapshot only. No broad test discovery or live game/debugger experiment was run for preservation.

## Review

- Isolated diff whitespace check passed.
- Publication scan found no NUL/binary files, secret-assignment matches, shell=True/os.system, dynamic eval/exec or pickle-load patterns. This scan is not a comprehensive security proof.
- Largest included file is launch.sh,15754 bytes. No media, ISO, executable binaries, credentials, prefix registries or raw logs/dumps were staged.
- Runtime paths/imports were checked: software supervisor and presentation are self-contained; scene transform has no native-reference import. Optional host capture helpers require python-xlib/Pillow and the included test_software_view_x11 utilities.
- Shared installer/build helpers are unchanged HEAD dependencies; the snapshot suite passed without unrelated scripts/iso-installer.sh working-tree changes.
-8-bit opt-in code is retained but inactive by default. Wine prototype patches/instrumentation are excluded and preserved locally, not enabled by publication.
- The current preserved artifact's hash was read back as7102237c208c0433c79a0d0838a12292fa5e1cd18091b1d9fbcc7570f902bc5e.
- Code review is self-review only; parent review is still required. No independent child reviewer was used.

## Limits requiring honest baseline labeling

The tests do not establish resolution of the user's freeze or missing-video report. Normal game exit remains unverified. Legacy build entry points and local test fixtures require their documented inputs; the exact published artifact is retained separately and is not committed. Runtime/acceptance artifacts referenced by historical reports may later be removed only through the separately approved post-commit cleanup manifest.

No commit, push or cleanup is performed by this preparation task. The isolated index/file manifest and cleanup dry-run live outside the publication tree under local/mm1-baseline-publication/.
