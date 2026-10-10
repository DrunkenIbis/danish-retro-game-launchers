# NST ReadIT Dansk 1.01.0028 — private AppImage

Recipe/build commit: `3dcd431`.

Artifact: `extras/dist/NST-ReadIT-Dansk-1.01.0028-x86_64.AppImage`

- Size: 420390080 bytes.
- SHA-256: `6a1cb1a7080d234e4d032f6d770832d1237ae9ddd32888b9f89d2ffa760bea3a`
- Runner: bundled GE-Proton7-43, reporting `wine-5.12-15762-ge9a47cbabb9 (Staging)`.
- No system Wine fallback. Host 32-bit Linux libraries remain required; clean-machine portability not tested.
- Private licensed installed prefix is embedded; do not redistribute.

## Verification

- Four recipe tests passed with the owner's original media/executable fixtures.
- Independent source review passed with no blocking security or logic findings.
- Shared-builder AppDir metadata validation passed.
- Finished artifact extracted successfully; root/shared desktop and icon assets are present.
- Embedded `ReadIT-clipboard.exe` matches the user-confirmed working copy byte-for-byte.
- Exact mounted AppImage `--check` passed.
- Exact mounted AppImage started with a fresh isolated writable state at `local/runtime/nst-appimage-verification/fresh`.
- `/proc` confirmed Wine preloader and paired wineserver came from that AppImage's mount, not host Wine.
- Fresh-state toolbar visually verified; Windows Play-button invocation generated 43 `waveOutWrite` calls and completed with `waveOutClose`.
- ReadIT's window Close action hid it rather than ending the process. The test was therefore stopped with only its paired wineserver; the outer AppImage exited and its mount disappeared. This is controlled cleanup, not a normal in-application Quit verification.
- Restarted the same artifact using the same state. Toolbar visually verified again; 43 `waveOutWrite` calls and `waveOutClose`, with no `err:` log entries.
- The repeat run remains open for owner confirmation of audible speech. Source-version speech is user-confirmed; packaged listening, normal Quit, default-state launch and another-machine testing remain separate unconfirmed checks.

Usage: copy text yourself with Ctrl+C, then press Play. The compatibility copy intentionally skips automatic Ctrl+C/SendKeys; the original installed EXE is retained unchanged.

Build/extraction logs, process provenance and playback logs remain private in `local/runtime/nst-appimage-verification/`. The SHA-256 sidecar is beside the artifact.
