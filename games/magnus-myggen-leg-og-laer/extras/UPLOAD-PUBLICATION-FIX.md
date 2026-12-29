# MM1 upload publication — logging-free R2 working baseline

Status: independent R2 review passed (sa-0-a5b4e427); user-approved experimental working baseline. Bounded packaged gameplay passed, not exhaustive acceptance. The user reports that the second-machine run “virker ret godt” (works quite well); this is user-reported experience, not a fully enumerated portability or playthrough test.

## Artifact

Final review candidate: `/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-Palette-Cursor-Close-Subtitle-Publication-fix-r2-x86_64.AppImage`

SHA256: `aeb6bf269d47d3835cee84d7301f78752304ef8f6ea43459810feca2b81feed8`

The earlier accepted logging-free image (same name without `-r2`) remains preserved with SHA256 `bc299e4b4f5d505e3569a6fea6853da59658f2ae2c2dd57ce995a86ac877b1e9`. R2 updates the embedded fixture C checked-I/O handling, Python cleanup and corresponding manifest. Read-only mounted comparison verified all 2670 entries under AppRun/usr/display/game have identical contents, modes and symlink targets; no runtime change was introduced.

Preserved Subtitle baseline: `01eeb39d22556ac1ee0b4a8ee8ca29e1577184377c2e7ced6061bb31196a0d79`.

The packaged gdi.exe16 remains `c8b968f460976a5a401d26f01c97efc57806fe37272c5e2a9a5c649c315b03c6`; the new win32u.so is `dbf7d1974feb40b608f7c2784a260ec64c8539d84e36225b7202a1c64fbc2872`.

## Production behavior

AppRun sets `MM1_FLUSH_GDI_UPLOAD=1` for its bundled MM1 process tree. No host Wine installation, system environment, registry or other launcher is modified. After a successful SetDIBitsToDevice operation, the private Wine component finds the actual destination window-driver surface, holds an independent reference, releases the DC, flushes only that surface and releases its reference. The API result and last-error are preserved. Memory DCs and dummy/absent window surfaces are unaffected.

There is no MM1PUB logger, trace counter, arm file, test-stage dependency, global flush, timer change, message pumping or GdiFlush change in this patch. The normal runtime no longer waits for a test operator to enable the correction. The existing Subtitle patch and matching ntgdi.h/gdi.exe16 pairing are retained.

## Rebuild and package

Use `publication_build.py rebuild --source SOURCE --build BUILD --work NEW_WORK`. SOURCE and BUILD must be the hash-verified retained Wine11.21 source/configuration. It applies `wine-11.21-bottom-up-p8.patch` then `wine-11.21-mm1-upload-publication.patch` to owned source copies, makes a mandatory reflink build clone, and compiles through read-only source overlays with SOURCE_DATE_EPOCH1798403817. All source/configuration, patched-source and module hashes are enforced. The resulting component pair reproduced exactly in two independent build copies.

Use `publication_build.py package --image SUBTITLE_BASELINE --modules NEW_WORK --work NEW_PACKAGE_WORK --output NEW_IMAGE --tool EXTRACTED_APPIMAGETOOL`. The input image hash and Subtitle provenance are mandatory. The builder owns its mount, preserves seed/wine.inf timestamps, overlays the pinned module pair and canonical AppRun, freezes recipe sources and component receipts, and publishes with a no-overwrite hardlink. It never copies or edits the large original AppDir or user state. Whole-AppImage byte-for-byte repeatability across packaging times is not claimed; exact final artifact hash is above.

Actual retained work and full receipts: `/home/test/Appimage windows games/mm1-publication-release/`.

## Verification

- Explicit Python test allowlist covers publication policy, fail-closed paths/pair checks and existing Subtitle/Close packaging; no broad discovery/import of legacy game tests.
- `run_publication_fixtures.py --image IMAGE --sha256 HASH --seed DISPOSABLE_FIXTURE_PREFIX --output NEW_OUTPUT` exercises the **packaged** modules without overlays. Both enabled/disabled cases exit0. Memory DC upload stays independent; enabled target-window publication matches exact source pixels in both window/root captures; unrelated-window dirt remains pending until an ordinary message pump. API returns and last-error are unchanged.
- Exact R2 package: the explicit `python3 -m unittest test_publication_package test_subtitle_package test_close_package -v` allowlist passed all 12 tests (own exit0). The corrected packaged fixtures passed both cases with server reaped and no cleanup errors. Receipts and review handoff: `/home/test/Appimage windows games/mm1-publication-release-r2/`.
- Actual R2 package run: `/home/test/Appimage windows games/mm1-publication-release-r2/game/main-replay-20261228-225938-943750/`. Earlier image acceptance remains retained under `mm1-publication-release/game/main-replay-20261228-222041-935626/`.
- State directory started empty; packaged AppRun created its own seed. No module overlays, arm files, injected publication environment or Wine module tracing were used by the game harness. AppRun alone enabled the policy.
- Visual acceptance in the same process: normal intro/bedroom; Escape→visible No→resume; exterior mailbox/letter pickup with readable Danish subtitle; return-bedroom Escape→No→resume; exterior Escape→Yes→NoSave→credits. Actual exit.json0 and pre-cleanup launcher0 establish natural exit, not a harness termination.
- The known mottled exterior/credits palette bands are not claimed fixed by this publication change.

All original images, retained evidence, saves and unrelated staged work remain preserved. The user requested scoped baseline commit/push before another video-guided walkthrough. This preparation performs neither publication nor gameplay. Tree-hole crash, palette bands, earlier freezes and ABC crash/missing-video reports remain unresolved; audio, save/reload and full playthrough are not exhaustively accepted. See [BASELINE-STATUS.md](BASELINE-STATUS.md).
