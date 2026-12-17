# Candidate: expose the original embedded MAGNUS movie

Status: runtime experiment FAILED to resolve loading; structurally validated extraction is NOT a gameplay fix.

## New evidence

Breakpoint capture at Wine's LOCAL_GetBlock error branch plus STACK16FRAME parsing resolves the first eight observed failed LocalAlloc16 calls to runtime return address 04bf:04ac (MAGNUS.EXE segment 48). The unpacked routine at 04bf:0466 checks the return value at 04af and returns null on failure. Its caller at 02e0 iterates a linked list of heaps and tries a new heap at 034f. Therefore initial local-heap errors are recoverable attempts, not sufficient proof of the reason for the file dialog. GDB's cross-mode unwind warning is not proof of stack corruption.

MAGNUS0.DXR, which opens successfully in the trace, contains strings GoBack and magnus. This alone does not decode the script's complete semantics.

MAGNUS.EXE contains a named embedded C:\M&M\MAGNUS.DIR movie in an XFIR/MV93 container at file offset 0xa783f. The container ends exactly at the executable's end. Its mmap contains 6426 used entries, including 3726 live resources whose tags and bounds validate. Offsets in imap/mmap are absolute within the EXE and require rebasing for standalone extraction. The final zero-sized THUM entry has its size word overwritten by the projector footer pointing to a valid PJ93 header; the candidate restores that word to zero.

## Proposed runtime-only addition

Add a standalone `MAGNUS.DIR` extracted from the original executable beside `MAGNUS.EXE`, in a separate stopped-prefix copy. Preserve EXE, MAGNUS0.DXR, MAGNUS1.DXR, Windows mode, fonts and media mappings. Do not fabricate a movie by renaming MAGNUS0.DXR. This tests whether an external copy of the actual named embedded movie avoids the failing lookup/reload path. The exact cause of that path remains unproven.

Helper: `extras/extract_embedded_movie.py`; refuses existing output and modifies no input. Run against the local original EXE with an explicit output path. Extraction has been executed, not just sketched.

Source EXE SHA256: f105696d890ed31d2c841906fa6d5314d815c637672dbe7ceeb2d6b7433b31d5
Candidate SHA256: 33d9a886cb7e2148576356fc43bf50524987a3a916fbe93da2f0a820eda49a56
Candidate length: 27922918 bytes.
Private scratch candidate: `/home/test/.hermes/cache/scratch/MM1-extracted-MAGNUS.DIR` (temporary, not committed).

## Executed follow-up

The candidate was added only to `wineprefix32-external-movie/drive_c/MM1/MAGNUS.DIR` under the Wine-GE test root. Original EXE and DXR files were preserved. `logs/game-external-movie.log` shows `OpenFile16 (C:\MM1\magnus.dir): OK` followed by close, without a content read in that observed interval. A captured Wine window showed Director's `Not enough memory to load 'magnus'` dialog. No gameplay acceptance: external extraction does not resolve the failure and should not be promoted into the normal launcher.

A follow-up hardware breakpoint intended to inspect DOS free-space results produced no result before the debugger detached. It does NOT validate or disprove a disk-space-overflow hypothesis; runtime selectors/code addresses must be resolved afresh for each run.

A separate `wineprefix32-wine11` copy was prepared to compare system `wine32` (11.0 Staging) with Wine-GE (5.12). Both bounded `wineboot -u` attempts timed out (90 and 60 seconds); no valid Wine 11 gameplay comparison was obtained. Treat this as a prefix-upgrade/startup blocker, not proof that the game fails under Wine 11.

Actual 8-bit display remains untested: Xephyr/Xvfb are absent and passwordless sudo is unavailable. Do not conflate 640x480 Wine desktop size with 256-color mode. Current status remains blocked; no verified fix or AppImage acceptance.
