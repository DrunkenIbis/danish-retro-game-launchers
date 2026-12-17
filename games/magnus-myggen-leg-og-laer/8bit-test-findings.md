# Xephyr 8-bit experiment

Status: failed; no gameplay acceptance.

A separate `wineprefix32-8bit` copy of `wineprefix32-mm1-path` was launched with the same Wine-GE runner, private fontconfig and CDEmu D: mapping, on Xephyr display :91 (`-screen 640x480x8`). XDefaultDepth independently returned 8. No external MAGNUS.DIR was added.

The intro started without automated input. The user reported an error appearing earlier than usual. A capture on :91 showed the Magnus title image behind Wine's `winevdm.exe has encountered a serious problem` dialog. The screenshot also showed abnormal palette rendering, though screenshot colormap handling has not been independently excluded.

`logs/game-8bit.log` under the Wine-GE fresh test root records the terminal unhandled page fault at 05af:234c, with ES=08df, following a local-heap allocation failure for 32 bytes in selector 08df. This is the same segment:offset observed in earlier non-8-bit crashes, but does not prove an identical cause. Many earlier logged access violations are handled DOS interrupt emulation, not separate fatal crashes.

Evidence capture: `/home/test/.hermes/cache/scratch/mm1-8bit-error-now.png` (temporary).

## 24-bit nested-server control

A fresh `wineprefix32-xephyr24` copy of the same baseline was launched on Xephyr :92 (`-screen 640x480x24`), retaining the Wine-GE runner, fonts, CD mapping, working directory and Wine desktop command. XDefaultDepth returned 24. After 100 seconds without input, a capture showed the familiar `Where is magnus?` file chooser rather than the early crash. `logs/game-xephyr24.log` contained no `Unhandled page fault` at inspection time and confirmed successful opening of `C:\MM1\magnus0.dxr`. Capture: `/home/test/.hermes/cache/scratch/mm1-xephyr24-result.png`.

This single paired observation associates the earlier crash with the 8-bit configuration rather than nested Xephyr alone; it does not prove causality without repetition. 24-bit Xephyr reproduces the baseline loading failure, not working gameplay.

Conclusion: verified 8-bit X display did not resolve the failure. The simultaneous change from the host X display to Xephyr means this single test does not isolate color depth from nested-server behavior. No original game files were modified, and no launcher setting should be promoted from this failed experiment.
