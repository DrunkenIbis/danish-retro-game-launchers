# Original cursor transport — exact Cursor-fix artifact

Artifact: `/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-fix-x86_64.AppImage`

SHA256: `8fc09ef171ca443e44a605b9649feb920cb80d89a702b2485e62e124f5141430`

## Root cause and implementation

The baseline presenter used XGetImage on the private Xvfb root. This returns the framebuffer but **not the server cursor**. Live baseline observation established that Wine changed from a 24×24 arrow (hotspot 3,1) to the game's 32×32 hand (4,0) over the ABC book, while the outer server retained its unrelated cursor (272 visible pixels). Paired baseline PNGs and raw cursor pixels are in `local/runtime/mm1-cursor-baseline/`.

`software_view.c` now samples XFixesGetCursorImage on the inner display and CPU-composites the actual premultiplied ARGB pixels after framebuffer scaling. Cursor size and hotspot scale with the content; the hotspot is anchored to the real outer pointer, not a quantized game position. Rendering clips to content, respects transparent/blank cursor images, clears previous sprites on every frame, and restores the host cursor in letterboxing, on leaving the content/window and on focus loss. No replacement artwork or guessed cursor identities. Inner input mapping remains the existing 640×480 mapping; stationary resize updates mapping without continuously injecting duplicate motion events.

XFixes is required explicitly, with a diagnostic on missing library/extension. `bundle_software_display.py` and `build_software_appimage.sh` include/audit its relocatable dependency closure. New `build_cursor_appimage.sh` copies the mounted palette-fixed baseline, compiles only the presenter, adds libXfixes and source/build metadata, audits every changed file, and uses the existing production AppImage builder. Existing display libraries must match rather than being silently upgraded.

Build AppDir: `local/runtime/mm1-cursor-package/Cursor.AppDir`.
`CURSOR-FIX-BUILD.json` lists exactly nine changed/added baseline files, plus that new manifest itself. Game/Wine/assets/palette correction unchanged. Seed MAGNUS.EXE remains SHA256 `8a65711e38fbc455cbe55f08c3baca1dc40623215eae3ace60dff568e7bdf420`.

## Verification

- Behavioral RED: the new real two-server fixture failed on baseline because expected green cursor pixels were still framebuffer colour. GREEN then passed.
- `test_software_cursor.py`: original test cursor image changes, different hotspots, transparent and premultiplied-half-alpha pixels, blank/show states, normal/large/noninteger/restored sizes, focus loss, letterbox, edge clipping, leaving the window, and host duplicate suppression. These are synthetic UI fixtures, not invented game artwork.
- The 38 previously scoped test executions passed: `test_scene_transition_edit test_prepare test_display_depth test_software_view test_appimage test_software_package` (includes inherited/repeated AppRun tests).
- Four private-X11 executions passed with the viewer from the **mounted exact output AppImage**: `test_software_cursor test_software_view_x11`. Covers real WM maximize/restore, click mapping, held-input release and supervisor cleanup. The supervisor test compiles its own current-source viewer; cursor and pixel/input tests use the exact packaged viewer.
- `local/runtime/mm1-cursor-acceptance/runtime-cursor-libraries.json`: live presenter maps show libXfixes and all display ELF libraries coming from the mounted AppImage, not host paths.
- No host package installation. Test-only Openbox RPMs were downloaded/extracted into `local/runtime/mm1-cursor-tools/` after discovering the previous tools had been removed. Original retained Xvfb and test-python were reused.

### Exact game evidence

The exact AppImage was launched on a private 1280×900 Xvfb/Openbox desktop. Natural intro, never Escape-skipped. A fresh owned prefix was used for run1; run2 reused this same test prefix after owned cleanup. No manual saves or VM disks were touched.

Evidence: `local/runtime/mm1-cursor-acceptance/`.

Run1:
- `normal-arrow-outer.png`, `normal-hand-outer.png`: authentic dynamic game cursor visible; host cursor has zero visible pixels.
- `abc-B-result-outer.png`: normal 640×480 click at 92,428 selected B/b.
- `abc-exit-hover-outer.png` → `returned-normal-outer.png`: bookshelf return at 588,455 changes cursor to original hand and actually returns to the room.
- `max-hand-outer.png`: maximized original hand on ABC. Client 1280×881, viewport 1174×881 at 53,0.
- `cursor-pixel-verification.json`: raw original cursor images/hotspots equal baseline; 0 wrong opaque pixels among 90 arrow pixels, 138 normal hand pixels, 486 enlarged hand pixels.

**Failure retained, not repaired:** run1's second ABC entry reached Wine's serious-problem dialog. `max-A-result-outer.png` and `max-exit-hover-outer.png` are therefore failure evidence, NOT successful A/exit evidence, despite their action-based filenames. First-run logs retained under `first-run-logs/`. No crash investigation was performed, and no claim that instability was fixed.

Run2:
- `run2-max-abc-ready-outer.png`: first ABC entry works maximized.
- `run2-max-A-result-outer.png`: actual A/a selection via mapped click at game 58,429.
- `run2-max-exit-hover-outer.png`: genuine hand at bookshelf return; `run2-max-returned-outer.png` proves the maximized return click worked.
- `run2-restored-abc-hover-outer.png`: restored 640×480 original hand/hotspot alignment.
- `run2-restored-help-hover-outer.png`: another original cursor with hotspot 6,7. Help click changes it back to arrow and removes the help control during the response (`run2-restored-help-result-outer.png`). This is the restored-window interaction evidence; audio content is not verified.
- The earlier restored B click did **not** show B/b; `run2-restored-B-result-outer.png` still shows A/a. Do not count it as a successful selection. Its cause was not investigated.

Outer PNGs contain the real CPU-composited cursor. Files named `inner-with-cursor` separately combine the independently captured XFixes cursor with the inner framebuffer for comparison; they are not claimed to be direct XGetImage captures.

## Preservation, boundaries and parent handoff

Baseline image hash remains `7102237c208c0433c79a0d0838a12292fa5e1cd18091b1d9fbcc7570f902bc5e`. Staged-diff digest remains `e8ae800e2c9caf3ef22c014dfb64d7497ee311bd66f9a2bdf50b957229c44ba0`. No commit/push, unrelated cleanup, native-project changes, host display settings or Win98 VM operations. About 4.5 GiB free after build/tests.

Cursor transport and the specified bounded UI interactions are verified, not overall game stability, all outdoor exits, normal quit, audio, saves or the unknown missing ABC video. The scene-return palette fix is retained unchanged; this task did not re-establish its full earlier pixel-count acceptance.

Baseline and run1 owned processes were stopped by terminating their exact presenter, allowing the existing supervisor to clean up. These are not normal game exits. Run2 is left on the **private** desktop for the parent agent's required final independent verification, with background session `proc_d6fabfc3cd2e` transferred to the parent. Presenter PID at handoff preparation: 27763. Parent should re-identify its exact cmdline before cleanup. No user desktop window is open. The parent owns final process cleanup and artifact acceptance.
