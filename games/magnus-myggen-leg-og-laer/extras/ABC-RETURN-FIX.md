# ABC return regression: bounded private-font fix

## Correction of earlier evidence
The previous account combined two different runs. Retained
`counter-preserve-ui24/action-05.png` shows the outdoor scene, but this run had
missing-glyph squares. Retained `counter-preserve-fontscope/action-05.png` shows
a Wine crash, not an outdoor scene. That correct-glyph run never established
successful return. Thus the failure was not introduced by the fresh installer
or AppImage alone. This correction supersedes the older combined-route claim.

## Controlled observations
Private Xvfb640x480x24, same installed EXE/allocation patch, same clicks, no debugger:
- `abc-matched-old`: three-family scope reproduced return crash.
- `abc-font-unscoped`: returned/outside, but missing glyphs remain.
- `abc-font-heap4000`: changing only heap2400 to4000 failed at OPTLOAD startup;
  rejected, not a shipped patch.
- `abc-font-only-sans`: correct A/a AND return/outside.
- `abc-font-only-serif`: correct A/a AND return/outside.
- `abc-font-only-mono`: return/outside also completed.
All three one-family variants passed the return route; therefore do not blame
Mono specifically. The combined collection exposes a failure that a bounded
single-family collection avoids. The precise internal corruption mechanism is
not proven; local-heap diagnostics alone are not a complete diagnosis.

## Persisted compatibility fix
`prepare_fonts.py` now selects the four styles of Liberation Sans only and removes
its previously generated Mono/Serif copies from the private font directory.
Host fonts are untouched. The patch-helper EXE hash and heap2400 stay unchanged.
Packaging support uses the same bounded font list, prunes old private copies and
removes cached obsolete family entries. The old AppImage has NOT been rebuilt
or revalidated with this fix.

## Fresh installer acceptance
`iso-install-sans-fixed`: canonical install.sh from the user's original ISO into
an empty runtime completed, then bedroom -> ABC -> A/a -> bedroom -> outdoor.
The ISO hash stayed unchanged. Visually inspected action-02 and action-04.
`iso-install-sans-repeat`: a stopped copy of that installed runtime was prepared
again, then two ABC entry/return cycles and outdoor navigation completed. Danish
Æ/æ was visually confirmed in action-04; final outdoor scene in action-10.
Do not infer every attempted letter from click coordinates alone.
`iso-install-sans-migration`: cloned the previously failing verification6 runtime,
ran the normal updated installer/launcher, and visually confirmed the outdoor
scene after ABC return. The cleanup of old private font copies repairs that
existing installation too; this was not only a fresh-prefix success.

A final independent clean run, `iso-clean-launch-wtm_nups`, asserted the runtime
was absent before installation. No existing prefix, extracted CD or font cache
was copied. Canonical install.sh completed from the original ISO, launch.sh
reached the bedroom, and screenshots verified A/a, return and outdoor navigation.
The ISO hash stayed unchanged; the game remained running until intentional test
cleanup, with no remaining owned Wine/Xvfb processes afterward.

19 explicit automated tests passed after the changes; MAGNUS.EXE retains SHA256
c3d4c7c7e13d2900c7668b6946bc8882fb36ad21f0ce3770e3b4ab6b27290a38.

The graphics/palette discoloration remains. Audio, save/reload and normal UI exit
remain unverified. These tests establish the specific return-route fix, not full
game compatibility. The old AppImage also has an independent first-state Wine
configuration-update problem; leave it separately tracked.

Raw logs, actions, integrity records and screenshots are retained under
`local/analysis/mm1-installer/` in the named directories above.
