# MM1 exterior palette transition investigation

The original LocD5 background is intact. Original ISO resource bytes and the
AppImage-seeded embedded movie match; retained background audit evidence is in
local/analysis/mm1-installer/background-audit/.

## Observed mechanism at the displayed pixels

The band occupies source rows 0 through 44. For all 138 distinct pixel indices
sampled there, rendered RGB exactly matches PalC5 (CLUT chunk724, CASt89), not
LocD5's PalD5 (CLUT626). Every occurrence of each source color maps consistently
to the same incorrect color. Thus this is stale/wrong palette use in that area,
not random corruption of the background's pixel indices.

## Actual AppImage control

In local/runtime/mm1-palette-direct-return/, the FUSE-mounted AppImage was launched
in a private Xvfb640x480x24 sandbox using a separate copied test state.
Route: bedroom -> exterior -> right neighboring scene -> left back to exterior.
No ABC activity was entered in this run.

- reuse-action-01.png: first exterior entry still has the band. Only45 of28620
  top-band pixels match the decoded original (636 columns by45 rows).
- reuse-action-04.png: after returning from the neighboring scene, all28620
  sampled top-band pixels match the original exactly. The band is gone.

This establishes both that ABC is not necessary to trigger the band and that
revisiting the same background can render it correctly without changing files.
Going to the neighboring scene and back is an observed temporary workaround,
not a persistent engine fix.

## Limits and rejected shortcuts

A moved/resized-window test at800x600 also showed the band; changing display
resolution alone did not remove it. A no-move800x600 variant crashed and did not
provide equivalent successful scene coverage, so it cannot exclude window/DC
origin effects. Do not claim that result as normal gameplay acceptance.

Wine upstream gdi.exe16 CreateDC16 source was inspected: dib/dirdib creates a
bitmap from memory and supplies a color table. This is a plausible observation
point, not proof that this function causes the stale palette. No target call or
return has yet been traced to establish the exact faulty update/cache owner.

No game resources, executable instructions, Wine binaries or launcher behavior
were changed by this investigation. Remaining work is to correlate palette
selection/realization and DIB creation/redraw for the first entry versus reentry.
