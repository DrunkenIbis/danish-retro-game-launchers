# MM1 titlebar-X investigation and close-recovery fix

## Final status after continuation

Implemented and tested a **close-recovery** fix, not a repair of the game-internal first-X/ABC stall. First X still requests the game's normal quit/save flow. Repeated X without intervening game input opens a native nonblocking warning: `Tvangsluk spillet? Ikke-gemte fremskridt mistes.` Only an explicit press+release on `Tvangsluk` force-closes. `Annuller` or Escape dismisses it. Further X clicks and clicks outside the panel do not consent. The presenter returns75; the supervisor logs the unsaved-progress warning, runs its owned process-group/exact Wine-prefix cleanup and returns75 (never disguises this as normal exit0).

**Separate delivered test artifact:**
`/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-fix-x86_64.AppImage`

SHA256 `e8a63ba8c13cbf7731cae0732050f4c346a87b8e81162289fddc108b9b2c255c`, size433808576 bytes. Accepted Cursor-fix baseline is unchanged at SHA256 `8fc09ef171ca443e44a605b9649feb920cb80d89a702b2485e62e124f5141430`. No commit/push; unrelated staging preserved; user process175460 remained alive and was never interacted with.

### Exact new-image verification

Evidence roots under `/home/test/Appimage windows games/`:

- `mm1-close-fixed-force/`: actual first WM decoration X left the bedroom without a quit prompt, matching the earlier stall. A second actual X displayed the independent readable warning. `Annuller` left the window open; two new X clicks reopened the warning; explicit `Tvangsluk` ended the actual image with **exit75 before harness cleanup**. A Wine-side BadWindow on teardown is retained in game.log; no survivor remained.
- `mm1-close-fixed-normal/`: bedroom exit reached home exterior; actual WM X opened the game's own confirmation; `nej` resumed the scene. Another X opened the normal prompt; repeated X displayed the native overlay above it. Escape dismissed only the native overlay, leaving the game prompt intact. `ja` → `Gem spil` → `Slut uden at gemme` → credits completed with **exit0 before harness cleanup**.
- `mm1-close-final-verification.json`: both exit receipts, artifact hashes, no owned survivors (checked both cmdlines and exact WINEPREFIX in /proc), user PID still present.
- Mounted new-image C source, Python supervisor and compiled presenter SHA256 values were checked against working-tree/build outputs and matched exactly.

### Persistent source and automated verification

Modified `software_view.c`, `software_display.py`; added `test_software_close.py`, `test_close_package.py`, `build_close_appimage.py` and this report. No original game binary patch. Source regression RED failed because repeated real-WM close left black pixels instead of the native confirmation; after implementation the test passed, including a SIGTERM-ignoring child requiring bounded SIGKILL escalation. Cancel preserves the ordinary child exit code. Existing real pixel/input/resize/focus/cursor tests remain passing.

Final command with the private-Xvfb/Openbox environment below:
`/usr/bin/python3 -m unittest test_software_close test_software_view_x11 test_software_cursor test_software_view test_software_package test_close_package -v`

**27 tests passed, zero skips (28.237s)**. An earlier concurrent-build suite missed the confirmation in one case; the harness now explicitly waits for mapped/reparented WM frames and spaces distinct titlebar clicks. The final complete suite passed twice after timing hardening; the last run also tests a third X and an outside-panel click cannot force-close. The embedded test file predates this test-only readiness hardening; production C/Python sources in the delivered artifact match the final working tree.

### No-large-copy build recipe

`build_close_appimage.py` copies only the ~79KiB baseline extras directory, overlays current C/Python/recipe files and rebuilt viewer into a private bwrap read-only view of the mounted baseline, then packages it with existing appimagetool. No full AppDir or prefix copy, no global cleanup. It checks baseline hash, seed/wine.inf timestamp, exact display-library hashes, disk headroom, existing outputs including dangling symlinks, and publishes atomically without overwriting. Build succeeded despite retained squashfs/FUSE `lgetxattr ... No data available. Ignoring` warnings. About2.6GiB remained free.

Build invocation (base mount is ephemeral; rediscover if needed):

```sh
/usr/bin/python3 games/magnus-myggen-leg-og-laer/extras/build_close_appimage.py \
  --base /home/test/.hermes/cache/scratch/.mount_MagnusHKzAKq \
  --base-image /home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-fix-x86_64.AppImage \
  --work '/home/test/Appimage windows games/mm1-close-build' \
  --output /home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-fix-x86_64.AppImage \
  --tool /home/test/danish-retro-game-launchers/local/runtime/mm1-software-appimage-build/cache/appimagetool-squashfs-root/AppRun
```

The existing work/output intentionally cause this exact invocation to refuse a rerun; choose new paths. Original build_cursor_appimage.sh remains unchanged. The new recipe includes both changed C and Python rather than silently omitting the supervisor. This incremental route from the exact mounted Cursor-fix baseline is the validated build route; it is not evidence that a full rebuild from current repository sources reproduces all inherited runtime/game components or that all gameplay is stable.

## Retained baseline findings

Before the continuation instruction, no production fix had been applied. The reproducible **cannot close** failure is a missing escalation route, not a blocking wait in the Python supervisor:

- `software_view.c:142-146` handles every WM_DELETE_WINDOW by injecting Escape press+release into the private game. It deliberately keeps the outer window alive.
- `software_display.py:85-88` only notices child exit, presenter exit, private-server exit or an external signal. It receives no close-request notification. As long as the game and presenter remain alive, it waits indefinitely.
- Thus a stalled/ignoring game can never be closed with X, including repeated X. A forced presenter exit does reach existing scoped cleanup. Current normal-close test actually asserts the viewer remains alive after X.
- No evidence justifies changing the Escape pulse duration as the fix. Held Escape also failed after the reproduced stall, while the existing instantaneous X path worked in the responsive outdoor control.

## Actual game evidence

Artifact: `/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-fix-x86_64.AppImage` (context-pinned hash `8fc09ef171ca443e44a605b9649feb920cb80d89a702b2485e62e124f5141430`). Launched the actual image, not a reconstructed AppDir. Reused only owned `mm1-walkthrough-test/route-run2/state` to avoid another prefix copy. No save command, user state or host display input was used.

All evidence below is under `/home/test/Appimage windows games/`:

1. `mm1-close-baseline/`: bedroom rendered. Actual Openbox decoration X did not produce quit prompt; held Escape and known bedroom exit click also did not respond. **Contaminated startup:** Openbox initially failed due to the wrong library directory and was started after the game. Do not rely on this run alone. Initial controller cleanup also reported a client-close-after-X-server-shutdown error; fixed the harness ordering for subsequent runs.
2. `mm1-close-control/`: WM available from startup. After natural intro, bedroom exit615,407 visibly reached home exterior. Actual WM titlebar X opened `Vil du slutte nu?`. `nej`421,327 removed the prompt and animation continued. Escape opened the prompt again. `ja`386,327 opened `Gem spil`; `Slut uden at gemme`445,350 led through credits to **game/AppImage exit0 before cleanup**, recorded in `result.json`. This verifies titlebar X, cancel, ordinary Escape and normal exit for this route.
3. `mm1-close-first-action/`: corrected WM startup. Natural intro; screenshot confirms bedroom. **First input was actual titlebar X**, with no preceding gameplay click. No quit prompt appeared. A subsequent held Escape and known-good bedroom exit615,407 failed; presenter still transported the cursor. Private X tree had focus on mapped MAGNUS and no mapped confirmation/save window. This reproduces the reported unresponsive scene after X-first, but the game-internal stall producer has not been traced. Do not claim every X freezes or that a hidden modal was proven.

Commands and per-action screenshots are retained in each run. Controller source is `/home/test/.hermes/cache/scratch/mm1-close-probe.py`; startup is bounded to900 seconds. Forced cleanup runs are not normal-exit successes.

## Nonresponsive-child diagnostic

Reproducer: `/home/test/Appimage windows games/mm1-close-unresponsive.py`.
Output: `mm1-close-unresponsive/result.json`.

Real private Xvfb/Openbox, current Python supervisor, packaged viewer, child that deliberately ignores SIGTERM:

- Actual decoration X twice: child, supervisor and presenter all remained alive/mapped.
- Explicit SIGTERM to owned supervisor: exited143 in5.047508 seconds, child reaped, private runtime directory removed. Existing escalation to SIGKILL works for this fixture once cleanup is actually entered.
- This is a baseline diagnostic, not a passing fixed-behavior regression. No fabricated Wine result: the fixture child is an ordinary Python process.

Existing real-X11 suite rerun with bundled Xvfb and local Openbox:
`/usr/bin/python3 -m unittest test_software_view_x11 -v` — **3 tests passed**, including original close-as-Escape and supervisor child-exit cleanup. Environment variables: MM1_TEST_XVFB=`/home/test/.hermes/cache/scratch/.mount_MagnusHKzAKq/usr/bin/mm1-Xvfb`, MM1_TEST_WM=`/home/test/danish-retro-game-launchers/local/runtime/mm1-cursor-tools/usr/bin/openbox`, MM1_TEST_WM_LIB=`/home/test/danish-retro-game-launchers/local/runtime/mm1-cursor-tools/usr/lib64`. These mount paths are ephemeral; rediscover before reuse.

## Initial recommendation (superseded by implemented continuation above)

Recommend preserving first-X graceful Escape behavior, but a subsequent X opens an **outer/native**, nonblocking confirmation with explicit **Force close / Cancel** and unsaved-progress warning. Force close must notify/exit the presenter with a distinct status and let the supervisor perform bounded, exact-prefix/process-group cleanup. No automatic kill timer: the game may legitimately be waiting at a save prompt or user may have cancelled. Confirmation must not depend on the stalled Wine child, nor freeze the presenter loop while waiting for an invisible modal.

At this initial stage, approval of the close policy was requested before implementation. That gate and the request to defer the build were superseded by the continuation and verified separate artifact above. Fixing the missing recovery route does not by itself fix the underlying first-X game stall or ABC.

The initial packaging warning remains relevant to the old route: `build_cursor_appimage.sh` copies only selected C/build files into the recipe, so a Python-only working-tree edit would otherwise not reach the image. The implemented `build_close_appimage.py` route above preserves BOTH changed C and Python sources and installs the new supervisor.
