# MM1 CPU scaling implementation: functional prototype, release blocked

**Historical prototype report.** The user subsequently explicitly requested an
experimental AppImage despite these known failures. Packaging and exact-artifact
results are recorded in `SOFTWARE-SCALING-ARTIFACT.md`; input/normal-exit failures
have not been reclassified as fixed.

## Outcome

The CPU-only outer window is implemented and compiled. This is **not merely a
Gamescope feasibility report**. It genuinely enlarges the fixed 640x480 game
framebuffer, preserves aspect ratio, letterboxes, and reverses pointer coordinates.
However, real-game normal-exit/input acceptance did not pass. **No new AppImage was
built or delivered, and the production AppRun/launch.sh were not changed by this
work.** Do not promote the prototype based on its fixture tests alone.

## Persistent source

- `software_view.c`: native Xlib CPU capture/presentation, nearest interpolation,
  resizable ordinary window, aspect-fit rectangle, reverse pointer mapping,
  clamped motion, ignored letterbox presses, forwarded releases, key mapping,
  held-key/button release on focus loss. Window Close requests Escape in the game
  instead of forcibly destroying the game.
- `software_view_geometry.h`: separately tested rectangle and coordinate functions.
- `software_display.py`: owns a private 640x480x24 Xvfb server, an authentication
  cookie in a private temporary directory, presenter and game child. Uses
  `-nolisten tcp`, never `-ac`, exact caller-selected Wine prefix for cleanup.
- `test_software_view.py`, `test_software_view_x11.py`: actual compiled geometry,
  rendered colors, black bars, real Openbox maximize/restore, mapped XTest clicks,
  key release on focus loss, close-to-Escape, rejected missing authentication,
  child exit status and cleanup.
- `verify_software_game.py`: private-display acceptance harness, with screenshot,
  click, key and WM maximize/restore actions. Not a user-facing launcher.

The runtime binary is `local/runtime/mm1-software-view/software-view`.
The header/helper and supervisor tests were first executed without the new source
and failed for the missing implementations, then passed after implementation.

## Dependencies and isolation

No host package installation or sudo operation was used. Xlib headers/compiler,
libX11 and libXtst were already available. An existing locally retained Xvfb was
run from:

```
/home/test/rea-test/runtime/flying-heroes-reference-runtime-gcw17/tools/usr/bin/Xvfb
```

Openbox, openbox-libs and imlib2 RPMs were downloaded and extracted under
`local/runtime/mm1-software-view/wm` for the private **test** window manager.
python-xlib and six were installed with `uv pip --target` only under
`local/runtime/mm1-software-view/test-python`; Pillow was already available.
Neither the presenter nor production supervisor requires python-xlib or Pillow.
No Vulkan/GPU dependency was added. Display dependencies are not yet packaged.

The outer test desktop was private Xvfb + Openbox, 1280x900. The actual maximized
presenter client was 1280x881, presenting a 1174x881 viewport at x=53. Restored
client dimensions were 640x480. The inner screen stayed 640x480 throughout.
This does not establish Cinnamon/physical Mint acceptance.

## Verified fixture results

`local/runtime/mm1-software-view/fixture-test.log`: **3 tests passed**.
The final explicitly scoped suite (`test_appimage test_fonts test_software_view
 test_software_view_x11`) passed **15 tests**; log `scoped-tests.log`.

Actual images: `fixture-evidence/normal.png`, `maximized.png`, `restored.png`.
The maximized image was visually inspected: four colored quadrants are enlarged,
with black side bars. Assertions compare actual rendered pixels and actual
forwarded input event coordinates, not only planned command strings.

Reproduce from repository root:

```sh
export PYTHONPATH="$PWD/local/runtime/mm1-software-view/test-python:$PWD/games/magnus-myggen-leg-og-laer/extras"
export MM1_TEST_XVFB=/home/test/rea-test/runtime/flying-heroes-reference-runtime-gcw17/tools/usr/bin/Xvfb
export MM1_TEST_WM="$PWD/local/runtime/mm1-software-view/wm/usr/bin/openbox"
export MM1_TEST_WM_LIB="$PWD/local/runtime/mm1-software-view/wm/usr/lib64"
export MM1_TEST_EVIDENCE="$PWD/local/runtime/mm1-software-view/fixture-evidence"
python3 -m unittest test_appimage test_fonts test_software_view test_software_view_x11 -v
```

A broad legacy discovery attempt is **not green**: 32 tests, 1 failure, 11 errors,
recorded in `full-tests.log`. Old patch/prepare tests require the absent retained
`local/analysis/mm1-installer/transition-shortpath/prefix/drive_c/MM1/MAGNUS.EXE`.
Also, historical `test_cd_variants.py` performs fixed-home-path work at import,
not isolated unit testing. It created INI/log files at its obsolete absent runtime
and then failed for missing paths/wrapper (exit127, NO_SHOT). Those newly generated
files were moved intact to `local/runtime/mm1-software-view/legacy-import-output`;
the old script was not edited. Do not repeat blanket discovery without auditing
legacy import-time scripts. No screenshot/input target was found by that script.

## Real exact-AppImage tests: unmet criterion

Both runs invoked the **actual original AppImage**, not a fabricated fixture or
only its extracted AppDir, through the CPU supervisor, with separate fresh states:

```
/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Mint-Windowed-x86_64.AppImage
SHA256 81e79460414f2fe596f2b2f34079b870a2afb1e839b5551c267f138e16a1c385
```

Run 1 evidence: `local/runtime/mm1-software-view/game-acceptance/`.
- Actual intro/bedroom rendered in the 640x480 outer window (`menu.png`).
- Normal-size ABC book click opened the ABC scene (`abc-normal.png`).
- Actual maximize enlarged graphics; mapped book-return click at (1135,825)
  returned to bedroom (`bedroom-maximized.png`).
- Mapped shelf click at (786,238) reopened ABC (`abc-maximized.png`).
- Actual restore returned to 640x480 (`restore.png`), and the books click returned
  to bedroom (`restored-bedroom.png`).
- Subsequent Escape, further ABC click and help attempts did not produce the
  required response. Direct inner Escape also did not recover normal exit.
- Existing palette corruption after ABC was visible. No claim it was fixed.

Run 2 evidence: `local/runtime/mm1-software-view/game-acceptance-slow/`.
- Fresh bedroom rendered. Escape initially did not open quit confirmation.
- Diagnostic addition of Openbox on the **inner private display** was followed by
  a successful Escape quit-confirmation dialog (`inner-wm-escape.png`). This is one
  recovered interaction, not proof that inner WM alone fixes the problem.
- Cancelled quit, entered ABC and clicked A: actual A/a rendered in normal size
  (`abc-A-ready.png`).
- Maximized view enlarged A/a correctly. The attempted B click did **not** change
  the board to B/b (`abc-B-max-ready.png` still shows A/a). A longer outer click
  and a direct inner B click also left A/a; this does not establish a pointer
  mapping root cause.
- Mapped maximized book-return worked, but subsequent normal-exit Escape did not.
  Explicit inner WM activation and a two-second direct inner Escape hold also did
  not achieve normal exit.

**Concrete release blocker:** reliable real-game keyboard/focus/input behavior
and normal in-game exit after the resize/ABC sequence remain unverified/failed.
The independent fixture passes cannot override this. No tested implementation
currently satisfies the complete acceptance contract.

Both runs were ended by explicit supervisor SIGTERM for cleanup, **exit143, not
normal game exit**. Private Xvfb/Openbox/presenter/Wine processes were verified
absent afterwards. No VM was started, driven or stopped. No game/protection code
was edited. The original AppImage hash was reverified unchanged after testing.
No audio quality, physical Mint startup-crash fix or portable dependency closure
is claimed. No commit/push was made; pre-existing staged and window changes remain.
