# Cursor baseline publication verification

Preparation HEAD: `dafc1b69728616b92fa4eba374eec07332228457`, branch `main`.
Live origin/main was `fe2eb5053d8f3de51bac6bf25886d4c2d09da821`; the sole
existing outgoing commit is the preceding MM1 palette/software baseline.
No unrelated outgoing commit was found. This preparation does not commit/push.

## Exact isolated publication snapshot

A separate index initialized from HEAD includes only the MM1 cursor sources,
tests, optional verification helper and baseline/build documentation. Unchanged
dependencies were checked out from HEAD, not the mixed working directory.
Root README, other games, shared installer edits, Wine prototypes and unrelated
investigation helpers are excluded and preserved. No game assets, image, ISO,
screenshot, audio/video, credentials or runtime dump is included.

Executed with `/usr/bin/python3`, `PYTHONDONTWRITEBYTECODE=1`, snapshot extras on
`PYTHONPATH`, and `MM1_TEST_CORPUS` pointing to the private retained corpus:

```text
python3 -m unittest test_scene_transition_edit test_prepare test_display_depth \
  test_software_view test_appimage test_software_package -v
HEAD snapshot:        Ran 38 tests in 15.015s — OK
Publication snapshot: Ran 38 tests in 15.189s — OK
```

These are test executions including inherited/repeated AppRun tests, not 38
unique gameplay scenarios. No tests skipped. No blanket legacy discovery.

Explicit `test_software_cursor test_software_view_x11` executions:
- Mounted exact Cursor-fix presenter: 4 tests, 13.950s, OK, no skips.
- Publication source presenter: 4 tests, 11.498s, OK, no skips.

Private authenticated Xvfb servers and extracted Openbox were used; no game,
user desktop, video or VM was controlled. Xvfb came from the mounted image.
The packaged cursor/pixel tests used `MM1_TEST_PACKAGED_VIEWER`; the supervisor
test always compiles the snapshot source, and readiness uses a synthetic child.
Tests cover cursor pixels/hotspot/alpha, focus, clipping, sizes, real WM
maximize/restore, click mapping, held-input release and supervisor cleanup.

## Artifact-to-source binding

The existing image SHA256 was read back as
`8fc09ef171ca443e44a605b9649feb920cb80d89a702b2485e62e124f5141430`.
Its embedded `software_view.c`, geometry header, `bundle_software_display.py`,
`build_software_appimage.sh`, `build_cursor_appimage.sh`, `prepare_exe.py` and
`scene_transition_edit.py` equal the publication snapshot byte-for-byte.
Recompiling with `cc -O2 -Wall -Wextra -Werror ... -lX11 -ldl` produced the same
presenter bytes as the mounted image:
`2e0738b0533e5822dfce2fcdf9fb528df6aed4171413026ef664f4d82bd2191f`.
The seed EXE hash remains
`8a65711e38fbc455cbe55f08c3baca1dc40623215eae3ace60dff568e7bdf420`.
The mounted build manifest records nine changes/additions plus its own manifest.
Current loader resolution was checked read-only for all display executables,
libXtst and libXfixes; dependencies resolved within the mounted display bundle.
No redundant image copy or full rebuild was made.

**Inherited difference, not hidden:** the mounted `software_display.py` retains
the fixed 24-bit supervisor from the palette artifact. HEAD/source also offers
an explicit 8-bit opt-in; its default is still 24-bit. The incremental cursor
builder deliberately preserves that inherited runtime. Therefore the exact
image matches the changed cursor build sources, not every file in the source
repository. No Wine prototype or 8-bit mode is activated. A fresh from-ISO build
is not represented as an exact replica or independently runtime-accepted here.

## Review and handoff

- Both changed build scripts passed `bash -n`.
- Presenter compiled with warnings treated as errors.
- Isolated diff passed whitespace checks. Added-line scan found no credential
  assignment, shell=True/os.system, eval/exec or pickle-load pattern; this is
  a bounded static scan, not a comprehensive security proof.
- All included changes are text. Runtime imports/build dependencies reviewed.
- Unrelated normal staged-diff SHA256 remained
  `e8ae800e2c9caf3ef22c014dfb64d7497ee311bd66f9a2bdf50b957229c44ba0`.
- Preparation review is by this worker; no additional independent reviewer was
  available. Parent review remains required before committing the exact index.

The current README/build documentation makes cursor transport part of the normal
software build and records the validated incremental route. Historical palette
reports remain unchanged. Current freeze, second-ABC Wine crash, missing-video,
outdoor colour band and normal-quit limitations remain open. No gameplay or
stability revalidation is implied by these packaging/source tests.
