# Nordisk Syntetisk Tale — NST ReadIT Dansk

Status: **User confirmed audible speech from the clipboard-compatible ReadIT copy.** Native MSI fixes initial startup; skipping the hanging VB6 SendKeys call fixes playback. `launch.sh` now prepares and starts this exact compatibility copy. A fresh manual restart through the updated wrapper remains to be confirmed.

## Use

Start `./games/nordisk-syntetisk-tale/launch.sh`, copy the desired text yourself with **Ctrl+C**, then press **Play**. Automatic copying of the active application's selection is intentionally disabled; ReadIT consumes the existing clipboard. The original installed `ReadIT.exe` is unchanged.

`prepare_clipboard.py` validates SHA-256 `8b118c6d22f1cdede40598efa1b9a86d0779bfb0302871bec173dc594098a7b5`, then creates `ReadIT-clipboard.exe`. At file offset `0x19a64`, the six-byte call `ff159c104000` to VB6 ordinal 599 (SendKeys) is replaced by `83c408909090`, discarding its two arguments without sending Ctrl+C or waiting. The adjacent UTF-16 argument is `^c`; stack sampling found execution trapped at this call after Play, with high CPU and no waveOut calls. In the compatibility-copy test the same Play control immediately produced waveOutOpen/waveOutWrite calls and the user confirmed sound. The preparation output was checked byte-for-byte against that tested copy, with unchanged bytes outside this site; unknown source versions are rejected. No licensing checks are modified.

## Original installation

Keep legally obtained `setup.exe`, `isscript.msi`, and any licence information outside Git. Default media directory is `local/sources/nordisk-syntetisk-tale/`.

```bash
NST_SOURCE_DIR=/home/test/Hentet/NST ./games/nordisk-syntetisk-tale/install.sh
```

The default runner is the repository's private `local/runners/lutris-GE-Proton7-43-x86_64/bin/wine`, with its paired wineserver. Override with an absolute `NST_WINE_BIN` path if needed. Runtime is `local/runtime/nordisk-syntetisk-tale/prefix-ge`; override its parent with `NST_RUNTIME_DIR`, or use the repository-wide `RETRO_GAME_RUNTIME_DIR` base.

The wrapper opens the original interactive installer; it does not automatically accept a licence or enter a serial. Finish installation in the visible wizard. Do not run a second installer while the first is open. First-time InstallShield preparation can take several minutes with no visible window.

## Verified investigation

- Original `setup.exe` is PE32; `isscript.msi` is InstallShield Developer 7.03's script engine.
- The installer identifies the product as **NST ReadIT Dansk**.
- System `wine32 --version`: `wine-11.0 (Staging)`. Fresh bootstrap timed out after 120 seconds in `wineboot.exe` / `rundll32 setupapi`. Only that prefix's wineserver was stopped; the failed prefix is preserved separately as `prefix`.
- Repository GE-Proton7-43 runner reports `wine-5.12-15762-ge9a47cbabb9 (Staging)`; fresh win32 bootstrap and paired server wait succeeded.
- Original setup launched directly from the source folder. English selected in its language dialog. InstallShield preparation progressed to the visible Welcome page.
- GUI automation could not advance Welcome: background and foreground pixel input left the page unchanged; foreground Alt+N was refused because X11 did not confirm the intended active window. This is an input-routing blocker, not a demonstrated NST compatibility failure.

## Compatibility preparation and launch

After closing the installer and all NST windows, run from the repository root:

```bash
python games/nordisk-syntetisk-tale/prepare_native_msi.py \
  --setup /home/test/Hentet/NST/setup.exe \
  --prefix "$PWD/local/runtime/nordisk-syntetisk-tale/prefix-ge" \
  --server "$PWD/local/runners/lutris-GE-Proton7-43-x86_64/bin/wineserver"
./games/nordisk-syntetisk-tale/launch.sh
```

The preparation requires Python 3 and `7z`. It refuses unknown installer hashes, extracts three original Microsoft Installer DLLs from the embedded CAB, and copies them to this dedicated prefix's system32. It waits up to five seconds for the paired Wine server to be stopped, and refuses to proceed if it remains active. Existing DLLs are backed up once beside the prefix. For this initial investigation the untouched entire installed prefix is additionally preserved as `prefix-installed-baseline`.

The exact cause of startup error 438 is Wine MSI automation logging `Unknown member L"ComponentPath"` for `WindowsInstaller.Installer`. The bundled Microsoft MSI2 provides this property. Native DLLs only beside ReadIT are insufficient: its COM registration loads `C:\\windows\\system32\\msi.dll` by absolute path. The launch wrapper sets `msi,msihnd,msimsg=n` for this process, while the installation wrapper retains Wine's builtin MSI. Do not apply global native MSI overrides or replace other projects' DLLs.

The fixed run loads the Danish RealSpeak/Nanna engine modules and displays ReadIT's play/stop/volume toolbar without the startup error. That initial check established visual startup only; subsequent audible speech was user-confirmed after the separate SendKeys fix. Installed product version: `1.01.0028`. `wine cmd /c ver` reports Windows 10.0.19043; no guessed Win98 compatibility setting was applied.

Original source SHA-256:

- `setup.exe`: `e0c16860711d8b6c84ab23bb9c88697ca66c2d269ac8ea40aa7c180ce71d26b5`
- `isscript.msi`: `1cc2c839b8ba08a5d06bcce9b6fa6c32f3f05e9750fc9d5dc1981aeb4e5b04af`

Tests (native override/isolation and real-media extraction/repeatability):

```bash
NST_TEST_SETUP=/home/test/Hentet/NST/setup.exe \
  python -m unittest discover -s games/nordisk-syntetisk-tale -p 'test_*.py' -v
```

All four tests passed with private fixtures supplied. Set `NST_TEST_EXE` to the original installed `ReadIT.exe` to include the exact clipboard-patch integration test. Without private fixture variables, the corresponding integration tests are skipped.

## Historical audio diagnosis (before the SendKeys fix)

The user later reported a spontaneous error 438 and no speech when pressing Play; the earlier toolbar-only verification is insufficient. During audio diagnosis, a Windows API probe confirmed CF_TEXT/CF_UNICODETEXT clipboard availability and readable text. A one-second 440 Hz WAV played successfully through Wine PlaySound; recording the default analog-output monitor returned peak 2500 and 21886 nonzero samples. This verifies Wine-to-PipeWire PCM output, not that the user's intended physical speaker was used. The system default was Built-in Audio Analog Stereo, with a Behringer UMC202HD also connected. ReadIT's diagnostic log had no waveOut calls during automated Play attempts; those attempts were not conclusively verified as completing the application's playback action. A Windows Notepad comparison was also attempted. Speech was unresolved at that stage; the later SendKeys diagnosis and user-confirmed fix above supersede this status.

## Private AppImage

After closing ReadIT, build with:

```bash
./games/nordisk-syntetisk-tale/extras/build_appimage.sh
```

Output: `games/nordisk-syntetisk-tale/extras/dist/NST-ReadIT-Dansk-1.01.0028-x86_64.AppImage`.

The package contains the user-confirmed installed prefix, clipboard-compatible executable and GE-Proton7-43 runner. It seeds writable data at `${XDG_DATA_HOME:-~/.local/share}/nordisk-syntetisk-tale-appimage/`; override with `NST_APPIMAGE_STATE_DIR`. The build preserves the source prefix, strips personal-folder/device symlinks from its staging copy, and requires a stopped Wine session. The installer is still interactive: packaging is reproducible from the prepared licensed installation, not an unattended installation from media.

Host requirements: Linux x86_64, X11/XWayland, PulseAudio-compatible audio service, 32-bit glibc loader and Wine's Linux shared-library dependencies, Bash, coreutils and util-linux flock. Wine itself is bundled; clean-machine portability is not yet verified. `--check` tests basic bundle/loader availability only. For hosts without FUSE, try `--appimage-extract-and-run`.

AppImage speech/restart validation is separate from the confirmed source installation. Native Linux-wide screen-reader integration is not implied.

Installation media, licence, prefix, logs, screenshots and packages must remain private and untracked. The package may contain installer-created licence state; do not upload or publish it.
