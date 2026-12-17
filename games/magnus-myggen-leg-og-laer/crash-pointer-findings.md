# Captured faulting far pointer

Status: reproducible 8-bit crash captured; NOT a fix or proven cause of the 24-bit file chooser.

The separate wineprefix32-8bit test was repeated on Xephyr :91 with GDB catching SIGSEGV only when CS:IP equals 05af:234c. Cast pointer-typed GDB registers to unsigned int before bitwise masks; the first attempt without these casts failed its breakpoint condition and stopped on an unrelated handled DOS interrupt. The corrected retry captured the intended fault and saved code, ES and stack dumps before detaching.

Evidence: Wine-GE test root logs/crash-breakpoints.log and logs/game-crash-debug.log. Scratch helpers mm1-crash.gdb and mm1-crash-launch.py; dumps mm1-crash-code.bin, mm1-crash-es.bin, mm1-crash-stack.bin under /home/test/.hermes/cache/scratch.

At the fault: CS=05af, IP=234c, ES=08df, BX=b35a, DX=0c7f, SI=011c, SS=0697, BP=d95a. ES has base 047c3140 and limit ffff. The bytes at ES:BX are 14 00 0c 00: the instruction `les bx, es:[bx]` tries to load far pointer 000c:0014. The source four bytes lie within the current ES segment limit; an out-of-bounds source offset is not the explanation in this capture. The attempted replacement selector 000c is suspicious (null LDT index), consistent with the segment-load fault. The preceding instruction at 2349 loads ES:BX through DX:SI; following instruction at 234f would far-call through [BX+8]. This resembles an indirect dispatch chain; its higher-level object semantics are not yet established.

The origin/lifetime of the data at 08df:b35a remains unknown. Do not patch the pointer, skip the instruction, or infer that every preceding local-heap allocation failure is fatal. Next diagnostic is tracing the preceding pointer chain and its allocation/lifetime, preferably also reproducing in the 24-bit failure path before generalizing.

After debugger detach, a fresh screenshot mm1-crash-debug-result.png showed the Wine crash dialog over the title image. No gameplay. No game binary or data file changes were made.
