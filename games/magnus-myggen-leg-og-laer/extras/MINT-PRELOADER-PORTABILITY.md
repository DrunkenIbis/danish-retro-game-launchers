# MM1: Mint preloader portability correction

## Verified result

The new private AppImage runs on a **clean Linux Mint 22.3 Xfce live VM** without `/lib/ld-linux.so.2`, without an installed i386 libc and without guest Wine packages. The exact packaged file passed both fresh and reused state GUI runs: ABC entry/return, A/a and Æ/æ rendering across the two runs, outdoor → right-hand neighbor → return, normal exit, save, and loading the saved outdoor scene. Both packaged runs exited 0.

This is bounded gameplay acceptance, not full-game compatibility. Palette corruption remains after returning from ABC and as a top band on the first outdoor transition; the outdoor band clears after right-and-back. Captured guest audio contains nonzero PCM, but listening quality and speech intelligibility were not tested. TCG is slow and this was a live VM, not an installed Mint system.

## Artifact and provenance

New file (previous artifacts preserved):

`/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Mint-loader-fix-x86_64.AppImage`

- Bytes: `423929024`
- SHA256: `d91f9fd3305aa96708905585f0fbd1003664469fb8a176365bf149ff6f1bd08d`
- Both guest launches independently printed this hash before running it.
- Base was the retained NLS-fix image, hash checked before extraction: `e1462666a0f78a104f69cf985fb574fcc7566a76ca16e16cc524c93e7d2cc403`.
- The original installed runtime directory was absent. Its already-sanitized private seed, paired Wine runtime, dependencies and original AppImage runtime were recovered from that exact image; this build was a private repack, **not** a fresh complete build from installed distro Wine packages.
- Recovered AppDir: `/home/test/VMs/mint-mm1-test/share/Portability.AppDir`. Only the preloader entry was replaced with the canonical new helper. 7z refused the relative `dosdevices/c:` symlink and left an empty file; that extraction placeholder was replaced with the original `../drive_c` link. No host paths were added to the seed.
- Repacking used existing local appimagetool and original 193728-byte AppImage runtime, gzip with two compression workers. No game media or binaries were added to Git.

## Root cause and minimal fix

Wine 11.21 source inspected:

- `https://raw.githubusercontent.com/wine-mirror/wine/wine-11.21/dlls/ntdll/unix/loader.c`
- `https://raw.githubusercontent.com/wine-mirror/wine/wine-11.21/loader/preloader.c`

`init_paths()` binds `wineloader` to `ntdll_dir/wine` (loader.c:400). `preloader_exec()` constructs `<wine>-preloader` and execs it (439–455), rather than using the exported WINELOADER shell wrapper. `loader_exec()` sets `WINELOADERNOEXEC=1` (459–468), and `__wine_main()` consumes/unsets that flag to avoid another initial re-exec (2081–2083). The stock preloader maps the Wine ELF and then its literal PT_INTERP (preloader.c:1463–1468).

The retained Mint trace showed the first explicit bundled loader working, followed by stock `wine-preloader` opening `/lib/ld-linux.so.2` and receiving ENOENT. Merely exporting WINELOADER, bundling ld-linux, or repairing wineserver NLS was insufficient.

The new `wine-preloader-bundled` replaces only that sibling preloader entry in the AppDir. It:

1. Resolves the AppDir relative to its own installed location, supporting relocated paths with spaces.
2. Requires the exact sibling Wine target and a present private wine32 wrapper; otherwise fails closed.
3. Drops only the preloader's Wine-path argument, preserves the remaining arguments including empty ones, and sets `WINELOADERNOEXEC=1`.
4. Execs the existing private wine32 wrapper, which invokes the bundled i386 ELF loader with its private library path. The earlier bin-local wineserver/NLS fix remains intact.

**Tradeoff:** this bypasses the stock preloader's early address-range reservation. It is not a custom native preloader and does not claim equivalent memory layout on every kernel. The actual Win16 gameplay route above is the acceptance evidence for this experimental package. No Wine ELF patch, host `/lib` change, guest i386 installation or global LD_LIBRARY_PATH workaround was used.

Source changes are limited to the new helper, its install step in `build_appimage.sh`, and regression coverage in `test_appimage.py`; existing NLS modifications were preserved. `wine-bundled` and `appimage_support.py` were read but not changed by this correction.

## Test evidence

A regression test was run RED before adding the helper (missing re-exec helper), then GREEN. It exercises relocation with spaces, argument preservation, no-reexec flag, absent/private target rejection and missing wrapper rejection.

- `python3 -m unittest test_appimage test_fonts -v`: **11 passed**.
- Shell syntax checks for builder and both wrappers: passed.
- Full explicit suite `test_appimage test_patch test_prepare test_fonts` with `MM1_TEST_EXE` set to the recovered, hash-validated baseline: **22 passed, 1 error**. The error is the absent historical runtime capture `local/analysis/mm1-installer/error-status1/segment-062.bin`; no replacement memory dump was invented and the test was not disabled.
- The recovered baseline EXE was produced with the existing `prepared_baseline()` hash gate from the retained image's `.original`, yielding `65ce3dcc0b251f1ffc4f17b6ba8ee121fb32c8a970ed3a3b58778a67df057bb0`. It resides only in the private VM test folder.
- An initial unconfigured full-suite run hit the deleted historical EXE/corpus paths; the configured rerun above is the relevant final suite result.
- Existing staged Battlefield work was compared before/after as the exact cached binary diff and remained unchanged. Unrelated whitespace findings in another game's launch.sh were not repaired. No commit, staging or push was done.

## Retained private evidence

Base: `/home/test/VMs/mint-mm1-test/`

| Acceptance | Evidence relative to base |
|---|---|
| Baseline old-image failure | `screens/15-confirmed-missing-loader.png`, `share/mounted-loader-strace.log` |
| Separate modified-AppDir hypothesis reached game | `screens/20-probe-diagnostic.png`, `share/portability-probe.log` |
| Fresh exact new artifact A/a | `screens/27-fresh-ABC-A.png` |
| Fresh ABC return | `screens/29-fresh-ABC-return.png` |
| Fresh outdoor/neighbor/back | `screens/30-fresh-outdoor.png`, `31-fresh-right-neighbor.png`, `32-fresh-outdoor-return.png` |
| Save name and normal exit | `screens/35-save-name.png`, `36-fresh-saved-and-exited.png` |
| Reused saved-game list and restored outdoor scene | `screens/38-reused-start.png`, `39-reused-save-loaded.png` |
| Reused Æ/æ and ABC return | `screens/41-reused-ABC-ae.png`, `42-reused-ABC-return.png` |
| Reused outdoor/neighbor/back | `screens/43-reused-outdoor.png`, `44-reused-neighbor.png`, `45-reused-outdoor-return.png` |
| Reused normal exit without overwriting save | `screens/47-reused-save-dialog.png`, `48-reused-normal-exit.png` |
| Exact packaged runs, guest hash and exit0 | `share/mint-loader-fix-20261218-003442.log`, `share/mint-loader-fix-20261218-045541.log` |
| Guest still lacks system i386 loader/Wine | `share/mint-loader-fix-post-test.log` |
| Tests | `logs/portability-tests.log`, `logs/portability-configured-suite.log` |
| Audio capture, repaired container header only | `logs/reused-game-audio-normalized.wav`, `logs/reused-game-audio-analysis.json` |

The save-list file `share/mint-loader-fix-state/wineprefix32/drive_c/MM1/MMSYS1` was read back and contains `MintVM`; the saved scene was actually loaded in the second run, not merely inferred from this file.

Audio measurement starts at a file byte offset recorded **before the reused run**. That interval contains 278.19 seconds of stereo 44.1kHz signed 16-bit captured PCM, 15,740,306 nonzero samples, RMS 6451.41, peak 32768 and 68 full-scale samples. QEMU left zero RIFF/data size fields on quit; the original capture was preserved and a separate valid WAV header was written around the exact measured PCM. These are signal measurements, not a listening verdict.

The separate AppDir probe was intentionally terminated through the window manager after startup; it is **not** credited as a normal-exit test. Both subsequent exact AppImage runs used the game's Escape → Ja → save/exit UI and returned 0.

VM has been stopped to release RAM. The original verified `mint-live-loader-blocker` snapshot remains usable; test state/logs are persistent in the share. Resume and mount instructions remain in the VM README. All baseline failure evidence is preserved.
