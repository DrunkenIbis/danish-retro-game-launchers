# MM1: scaling feasibility — not a release

**Historical first pass.** CPU-based implementation and real-game tests were
subsequently performed; see `SOFTWARE-SCALING-TEST.md`. The Gamescope failure
below is no longer the stopping point. Normal real-game exit/input acceptance
is the remaining blocker, and no new artifact is approved.

No scaled AppImage was produced. Existing AppImages and launchers were left unchanged.

## Reference check

Quizkampen's retained physical and packaged launch routes use Wine-GE 7-43 and
`explorer /desktop=Quizkampen,800x600`. That is a fixed Wine desktop, not evidence
of aspect-preserving graphical scaling on maximize. It is not a scaling component
that MM1 can reuse.

Overboard has a genuine outer scaling route in `games/overboard/extras/display_runner.py`:
Gamescope `-S fit` surrounds a nested Xephyr display. However, its retained
`display-experiments.md` explicitly records tearing with Gamescope, a user-preferred
direct-Xephyr comparison, and **no scaling in that direct comparison**. Its Mint
report also uses a direct X11 fallback and explicitly does not validate maximized
scaling. This must not be presented as a proven portable scaling wrapper.

## Executed private feasibility probe

An existing local Xvfb binary was used, without installing anything, on a fresh
private display allocated by `-displayfd`. Its screen was 1280x800x24. The user's
host display was not changed or driven. No running QEMU process was found with
`ps -C qemu-system-x86_64`; no VM was started, stopped or driven.

Command (the allocated private display was `:2`):

```sh
DISPLAY=:2 SDL_VIDEODRIVER=x11 timeout 20 gamescope \
  --backend sdl -W 640 -H 480 -w 640 -h 480 -S fit -F nearest \
  -- /usr/bin/sleep 3
```

Executed twice, both exit **1 before the child starts**. Retained log:
`local/runtime/mm1-scaling-feasibility/gamescope-private-x11.log`.

Observed errors:

```text
No DRI3 support detected - required for presentation
physical device 8086:1912 queue doesn't support presenting on our surface
selecting physical device 'llvmpipe (LLVM 23.1.2, 256 bits)'
Missing required extension: VK_KHR_present_id
Missing required extension: VK_KHR_present_wait
Failed to create backend.
```

This blocks the available Gamescope SDL route on this private Xvfb/software
presentation surface. It does **not** prove that Gamescope fails on the user's
physical GPU or another compositor. No game rendering, maximize/restore, mapped
ABC clicks or normal game exit was validated in a scaling wrapper.

## Remaining implementation boundary

Shipping this existing wrapper would add an unverified Vulkan presentation
requirement, and the available isolated test path cannot even initialize it.
A CPU-only fixed-framebuffer presenter (including pointer/key forwarding, focus,
window-close lifecycle, dependencies and packaging) is a new implementation, not
an existing verified wrapper discovered in this repository. It was not implemented
or represented as working in this bounded feasibility pass. A different private
GPU-capable compositor/test surface could also be investigated, but was not tested.

Do not rebuild or publish a renamed artifact as a scaling fix on this evidence.
The physical Mint startup crash remains a separate unresolved problem.

Baseline file checked unchanged:

```text
81e79460414f2fe596f2b2f34079b870a2afb1e839b5551c267f138e16a1c385
/home/test/Hentet/Magnus-Myggen-Leg-og-Laer-Experimental-Mint-Windowed-x86_64.AppImage
```

No staged files, existing uncommitted window changes, game bytes or protections
were edited. At the probe, available host memory was 4.2 GiB and disk space 12 GiB.
