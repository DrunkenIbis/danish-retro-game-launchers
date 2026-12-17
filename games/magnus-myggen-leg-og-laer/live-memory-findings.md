# MM1: live Win16 investigation

## Scope

Read-only inspection of the `wineprefix32-mm1-path` process while the user-confirmed `Where is magnus?` dialog remained open after an uninterrupted intro. Game files and memory were not patched. GDB attached briefly and detached after each read. No gameplay success is claimed.

## Evidence

- Trace: `local/runtime/magnus-myggen-leg-og-laer-ge743-fresh-20260928/logs/game-mm1-path-no-skip.log`.
- `C:\MM1\magnus0.dxr` opens successfully. Changing the folder name did not eliminate the dialog. Attempts to open the installation directory itself continue with the new name.
- GDB initially lacked symbols. Explicitly loading the active runner's `lib/wine/i386-windows/krnl386.exe16` at its mapped `.text` address exposed `LOCAL_GetBlock`, `ldt_copy`, `INSTANCEDATA`, `LOCALHEAPINFO`, and `LOCALARENA`. This enabled inspection without guest calls or code changes.
- The loader trace identifies segment 78 with handle `05ae`. The live selector `05af` maps to base `0x010d4740`, limit `0x67ff`. Bytes at offset `0x234c` decode as `les %es:(%bx),%bx`, matching the preceding user-supplied crash instruction. Its nearby instructions dereference far pointers and issue an indirect far call. This identifies the code location, not the origin of the invalid pointer.
- Live heap selectors `06d7`, `0717`, `08e7`, `094f`, `0967`, `098f`, and `0caf` all have limit `0xffff`. These are separate local heaps, not simply the EXE's initial heap field.
- Read-only arena walks using the symbol-verified layouts reached each heap's last arena. Selector `06d7`: largest free payload 404 bytes, total free payload 1140 bytes. Selector `0caf`: largest free payload 1128 bytes, total free payload 1220 bytes. The log includes failed requests of 528 bytes in `06d7` and 1696 bytes in `0caf`.
- Other heaps have substantial free space at the dialog snapshot. The snapshot is later than the logged allocations; do not equate current free space with allocation-time state. Failed allocation attempts may be recoverable probes or trigger fallback to another heap. The log count alone does not establish the fatal call.

## Interpretation and next gate

The installed DXR is not simply absent. There is concrete local-heap pressure and a matching unpacked crash instruction. It remains unproven which allocation, if any, first causes an unrecoverable Director failure. Increasing the EXE header heap blindly does not target the separately allocated heaps observed here.

Next gate: capture the caller/Win16 stack at an allocation failure during a fresh reproduction and distinguish fallback/retry from the failure leading to the dialog. Use the live unpacked segment for static analysis; the packed on-disk segment is not equivalent. Preserve the original executable and do not substitute or rename DXR assets without a traced requirement.
