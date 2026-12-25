# Experimental Software Scaling AppImage — explicit user-requested package

The user explicitly requested a new AppImage after being told that real-game
input and normal exit were unreliable. This changes the earlier no-delivery
boundary: the prototype is now packaged **with those known limitations**, not
represented as repaired or fully working.

## Delivered file

```
/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-x86_64.AppImage
433788096 bytes (413.69 MiB)
SHA256 30687aa0810860aac9f4b7be5b61a64d4fc4d10d37861b14e1bb2adea57ea537
```

Adjacent `.README.md` and `.AppImage.sha256` files describe the limitations and
identity. `SOFTWARE-SCALING.md` is also embedded in the AppImage.

## Source integration

- `AppRun` dispatches through `software_display.py` only when the package includes
  `SOFTWARE-SCALING.enabled`; unmarked baseline behavior stays unchanged.
- The marked artifact defaults to separate state
  `magnus-myggen-leg-og-laer-experimental-software-scaling`, preserving old saves.
- `build_software_appimage.sh` takes a verified baseline AppDir, refuses output
  overwrite/overlap, verifies paired Wine/preloader/launch-route retention, and
  uses the existing shared AppImage compression pipeline.
- `bundle_software_display.py` compiles the CPU presenter and collects Xvfb,
  xkbcomp, XKB data and the ELF64 library closure into a separate `display/` tree.
- `software-display-tool` invokes only the private loader/binaries/libraries,
  checks a required-library manifest, fixes the working directory, selects the
  private keyboard data and disables inner GLX. No Gamescope or GPU requirement.
- The supplied Xvfb lacks an XKB_BINDIR override. The bundler narrowly relocates
  its one NUL-terminated `/usr/bin` xkbcomp-directory string to `.` without changing
  ELF size/layout. Tests reject absent or duplicate matches. The runtime log
  confirms the private xkbcomp wrapper actually executed. No game/Wine/protection
  bytes were patched.

## Verification

Final scoped test command selected only:

```
python3 -m unittest test_appimage test_fonts test_software_view test_software_view_x11 test_software_package -v
```

**34 tests passed**, log:
`local/runtime/mm1-software-view/packaging-tests-verified.log`.
This includes inherited compatibility tests; the count is unittest test executions,
not 34 distinct newly implemented behaviors. No blanket legacy discovery was run
for this packaging task.

The native fixture ran the private bundled Xvfb and presenter from an AppDir with
spaces in its path. Actual maximize/restore, pixel colors/letterboxing, input
coordinates, key release, authentication rejection and supervisor status/cleanup
passed. Temporarily withholding the private libXtst from the separate probe caused
exit1 (`missing-display-library-test.log`) despite the host library being available.
The original probe library was restored immediately.

`preserved-baseline-audit.json` compared **2255 files** across game, Wine libraries,
NLS/data and exact loaders/launch route against the mounted baseline: **zero byte
differences**. The preserved wine.inf mtime and seed update stamp both equal
1793836800.

The exact final AppImage was launched, not merely the source or AppDir, with fresh
private state and a private Xvfb/Openbox outer desktop. Evidence directory:

```
local/runtime/mm1-software-view/artifact-final-verified/
```

Observed and visually inspected:

- `normal.png`: actual bedroom, client 640x480.
- `max.png`: actual maximized client 1280x881, fixed inner640x480 and 1174x881
  aspect-fit viewport at x53.
- `abc-maximized.png`: mapped outer click (786,238) opened the ABC book.
- `restore.png`: full ABC view restored to 640x480, not clipped/black.
- `restored-A.png`: click (59,430) produced visible A/a after restore.
- `exit-attempt.png`: ABC return worked, palette corruption remained, Escape did
  not produce the normal quit dialog. **No input/normal-exit repair is claimed.**

The test was ended by SIGTERM to its exact supervisor; recorded **exit143**, not
normal game exit. Private display/Wine/test-WM processes were absent afterwards.
No manual VM was started, driven or stopped. No audio-quality validation occurred.

`runtime-display-maps.json` records actual maps of the final image's Xvfb and
presenter: respectively 32 and 9 mapped ELF files, **no external ELF library**.
The only non-private non-ELF mappings were `/etc/ld.so.cache` and Xvfb's SysV shared
memory. This is not a claim that the program never reads any host data. Static
private-loader audits are embedded under `display/dependency-audit.json`. No
build-directory path is required by the display launchers; all paths derive from
the mounted AppDir. Host shell/python/utilities and X11 access remain documented
requirements. Physical Mint portability/startup-crash acceptance is not established.

## Packaging issues actually found and corrected

1. A plain `--appimage-extract` had reset wine.inf mtime while preserving its
   bytes. The first candidate therefore triggered a long Wine prefix update
   instead of the baseline startup. The original mounted image's wine.inf hash
   matched the extraction, but its original mtime matched the seed update stamp.
   Added a regression and a fail-closed build preflight; rebuilt from the mounted
   original, preserving metadata. The failed candidate is retained under
   `local/runtime/mm1-software-view/failed-mtime-candidate.AppImage`, not delivered.
2. The private **test harness** read displayfd once and closed it before a
   separately written newline. This caused an intermittent Xvfb `Cannot write
   display number to fd` failure. A split-write fixture reproduced it; the harness
   now accumulates a bounded complete line. The packaged production supervisor
   already used a line-accumulation loop. This did not require changing the final
   AppImage bytes. Earlier failed attempt logs remain separate in
   `artifact-final-acceptance/`.

## Rebuild inputs used

The baseline was mounted read-only using the original Windowed AppImage's
`--appimage-mount`, then supplied as `BASE_APPDIR`. Do not reuse the ephemeral mount
path after unmounting; mount the original again. Source Xvfb was the retained
ELF with SHA256 `83ee48fef2a12fd70572e2c63d5278735ff0afbed06864165076ee27d3d1f9ff`.
The build used existing `/usr/bin/xkbcomp`, `/usr/share/X11/xkb`,
`/lib64/libXtst.so.6`, and the cached appimagetool from
`local/cache/kaptajn-kaper-2/appimagetool-x86_64.AppImage`. No system installation
or sudo operation was used. Final AppDir:

```
local/runtime/mm1-software-appimage-build/MM1 Software Preserved.AppDir
```

Original Windowed AppImage remains SHA256
`81e79460414f2fe596f2b2f34079b870a2afb1e839b5551c267f138e16a1c385`.
The staged-diff digest stayed
`e8ae800e2c9caf3ef22c014dfb64d7497ee311bd66f9a2bdf50b957229c44ba0`.
No commit or push was made. Existing unrelated staged/unstaged work was preserved.
