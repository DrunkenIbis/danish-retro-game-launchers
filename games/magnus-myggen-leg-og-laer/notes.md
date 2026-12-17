# Notes

Migrated from: `/home/test/lutris_game_scripts_Magnus_Myggen_Leg_og_Laer`

Only top-level recipe files were moved. Runtime folders, ISOs, BIN/CUE images, extracted discs, Wine prefixes, logs, screenshots, bundled runners and installed game assets were intentionally left out of this Git-ready recipe tree.

## Current status (supersedes historical blockers below)

The allocation-v1 installer, Sans-only ABC return fix and private AppImage
packaging are now published. Fresh ISO installation and the documented ABC and
outdoor routes passed. The first-entry palette defect remains, with a verified
neighboring-scene round-trip workaround. See README.md and the reports in extras.
Audio, save/load, normal exit and ordinary double-click portability remain open.
The following sections preserve historical evidence, not current acceptance.

## Follow-up 2026-09-28 — reduced-font experiment, user-reported gameplay

Superseded outcome: the reduced-font retry failed. The user supplied an unhandled 16-bit page-fault dump: read access `0x0000fff0`, `05af:234c`, instruction `lesw %es:0x0(%bx),%bx`, Wine `5.12-15762-ge9a47cbabb9 (Staging)`, Windows 95. Retry log: `logs/game-fonts-retry.log` under the test root below. The earlier response “Jeg kan spille videre uden fejl” does not establish a stable workaround; font reduction did not prevent a subsequent crash. The fault location differs from the earlier 32-bit `lret` dump, but its owning NE module and root cause are not established. Earlier Windows 95 and 640×480 window tests also produced the memory error. Repository launcher and AppImage remain unverified/blocked.

Test state (all paths below relative to the repository):

- Runner: `local/runners/lutris-GE-Proton7-43-x86_64`.
- Baseline prefix: `local/runtime/magnus-myggen-leg-og-laer-ge743-fresh-20260928/wineprefix32-shortpath`.
- Isolated test copy: sibling `wineprefix32-fonts`; original game at `C:\MAGNUS`, Windows 95 mode, CDEmu D:, Wine desktop `Magnus640,640x480`.
- Set `FONTCONFIG_FILE` to sibling `font-test/fonts.conf`, with only its private `fonts` directory and `cache`; no host fontconfig include. Linux fonts were not removed or modified.
- Readback of `HKCU\Software\Wine\Fonts\External Fonts` showed 11 entries including Arial. This is the external-font registration count, not a count of every font Wine can enumerate.
- Original EXE SHA-256 in the test copy: `f105696d890ed31d2c841906fa6d5314d815c637672dbe7ceeb2d6b7433b31d5`.
- Started via `wine start /exec explorer /desktop=Magnus640,640x480 'C:\windows\system32\winevdm.exe' --app-name 'C:\MAGNUS\MAGNUS.EXE' 'C:\MAGNUS\MAGNUS.EXE'` with cwd the installed MAGNUS directory, `WINEARCH=win32`, and runner lib/lib64 in `LD_LIBRARY_PATH`.
- Evidence: sibling `logs/game-fonts.log` and `logs/fonts-window.png` (intro visually inspected). The user was instructed not to click or skip during the intro and then to try the previously failing activity. They reported continued gameplay without error.
- A subsequent gameplay screenshot could not be captured because the game window was already absent. Do not describe this as assistant-visually-verified gameplay or infer why the window closed.

Remaining: reproduce from a documented clean preparation, repeat launch, verify activity transitions, sound and save/load. Test font isolation independently of the no-click startup instruction before claiming root cause. Actual 8-bit display mode remains untested. Do not promote the legacy launcher/AppImage to working based on this separate prefix.

## Review 2026-09-28 — blocked, not playable-verified

Scope: current repository recipe, existing local ISO and existing runtime; host `wine32 --version` returned `wine-11.0 (Staging)`. No fresh-prefix installation, full playthrough, audio, save/load or portable AppImage verification was completed.

### Executed checks

- `install.sh --existing --no-launch`: exit 0, required ISO paths validated. This is media validation, not proof that original Windows setup completed. The recorded SHA-256 was not rechecked.
- `MM1_DRY_RUN=1 launch.sh` with inherited WINEPREFIX and MM1_EXE_HEAP removed: exit 0, Wine32, mode `game`, displayed heap `0x2400`.
- Actual launch with MM1_EXE_HEAP unset: log records `init_heap: 0x2400 -> 0x8000`. The resolved shell default is not passed to Python, whose environment fallback is `0x8000`. Source defect remains open.
- Actual launch with explicit `MM1_EXE_HEAP=0x2400`: log records `init_heap: 0x8000 -> 0x2400`. Both launches report loop-mounted ISO `/run/media/test/MAGNUS11` via `/dev/loop0` and installed-copy winevdm startup. Both processes ultimately returned 0; the user reported closing the game. Neither exit code establishes gameplay.
- User-provided screenshot shows a black MAGNUS window with the blocking dialog: “For at spille Magnus og Myggen skal den originale CD sidde i drev C: (Er dette ikke et CD-ROM drev eller er det det forkerte drev, bør programmet installeres igen).” This confirms C:, not D:. Why the game resolves C: remains unproven; do not infer that the ISO itself is wrong or change protection code.
- The explicit-`0x2400` `+seh` trace includes `EXCEPTION_ACCESS_VIOLATION` with read address `FFFFFFFF`. These traced exceptions alone do not prove an unhandled crash; the old blanket “crash fixed” claim is not revalidated.
- `extras/build_appimage.sh --appdir-only --no-download`: exit 1, `Mangler launcher: .../extras/magnus_myggen_leg_og_laer_launch.sh`. No AppDir/AppImage was built. Legacy builder inputs still point beside the builder rather than at current recipe/runtime paths.
- `extras/run_once_test.sh` and `extras/test_cd_variants.py` target the old `/home/test/lutris_game_scripts_Magnus_Myggen_Leg_og_Laer` tree and were not used as acceptance tests for this recipe.

### Private evidence

- `local/logs/magnus-myggen-leg-og-laer/review-20260928/launcher-before.log`
- `local/logs/magnus-myggen-leg-og-laer/review-20260928/launcher-explicit-2400.log`
- User screenshot: `/home/test/.hermes/images/clip_20260928_130949_1.png` (external private evidence; not committed).

Automated screen inspection was blocked by tool-approval timeouts; the visual finding above comes from the user's supplied screenshot, not an automated playthrough. No game files, screenshots or runtime artifacts were added to the recipe.

### Remaining acceptance gates

1. Fix and regression-test shell/Python heap-default consistency without changing NE flags.
2. Diagnose the C:-versus-D: discrepancy against legitimate media and original installation state; preserve originals and avoid CD-check bypasses.
3. Verify actual playable interaction beyond intro/dialogs, then sound, exit and repeat launch. Until then status stays blocked.
4. Migrate the builder inputs only after launcher acceptance, then independently verify bundled runtime, fresh/reused state and gameplay before restoring an AppImage success mark.
