# LearnReturn transition-disable: actual host A/B result

## Outcome

A same-size, source-bound scene-script edit fixes the measured bedroom palette regression in this bounded actual-game test. It is not yet a new packaged release or full input/exit acceptance.

| Actual host run | Initial wrong wall pixels /10800 | First ABC return | Second ABC return |
|---|---:|---:|---:|
| Unchanged Software-Scaling AppImage |0|9043|9043|
| LearnReturn transition type9→0 |0|0|0|

The oracle is the unchanged baseline's naturally reached initial room. Both candidate returns also visually show the normal yellow/brown room, furniture, bed, Magnus and Myggen, with no obvious clipping. This is not recolouring: every image, palette, other script and renderer is unchanged.

## Primary-source comparison and hypothesis

Article read: https://felsqualle.com/posts/2025/08/saving-the-masters-of-the-elements-part-4/
The author removes `puppetPalette("black palette",25)` in another title's Movie Script31 `startIntro`, even though `updateStage()` already follows it. The article reports a working native-Windows fix but does not supply a reusable MM1 compiler/patch implementation. It does NOT prove missing updateStage is MM1's cause.

Original MM1 parser output confirms:
- RID3833 LearnReturn enterFrame: puppetPalette("PalC5"), argc1, no explicit speed/fade parameter.
- RID4740 GoBack enterFrame and RID4872 GlobalEvent: dynamically selected palette, argc1, likewise no explicit speed parameter.
- Both LearnReturn and GoBack exitFrame use `puppetTransition(9)`, argc1. Only LearnReturn was changed in this experiment; initial intro path remains identical.

This tests a separate IMAGE transition, not the article's PALETTE fade. ScummVM's `TransitionType` enum identifies0 as None and9 as CenterOutSquare; its `b_puppetTransition` accepts the transition type as the single argument. These source references informed the hypothesis; the original game's successful runtime behaviour is the actual experimental evidence.
https://raw.githubusercontent.com/scummvm/scummvm/master/engines/director/types.h
https://raw.githubusercontent.com/scummvm/scummvm/master/engines/director/lingo/lingo-builtins.cpp

ScummVM commit ab3688ccaa405e7f0376dbe8070f055308054f7d was inspected through the GitHub commit API. It changes bitmap conversion to the active score/puppet palette in high-colour mode, not Wine. It was not applied here. No claim is made that Dark Eye ticket16565 establishes MM1 causality.

## Exact edit and validation

Persistent source: `scene_transition_edit.py`; tests: `test_scene_transition_edit.py` beside this report.
The transformer reads the hash-sealed original using the READ-ONLY reference parser, locates RID3833/exitFrame's unique puppetTransition call and checks the preceding integer9 and argc1. It only changes that integer operand to0, retaining opcode width, resource length, line metadata, branches, names, constants and all surrounding bytes.

Original reference SHA256: f105696d890ed31d2c841906fa6d5314d815c637672dbe7ceeb2d6b7433b31d5
Prepared AppImage EXE SHA256: c3d4c7c7e13d2900c7668b6946bc8882fb36ad21f0ce3770e3b4ab6b27290a38
Test candidate EXE SHA256: 8a65711e38fbc455cbe55f08c3baca1dc40623215eae3ace60dff568e7bdf420
Only changed file offset:1202420. The instruction becomes `4100` from `4109`.

Three structural tests passed: inert exact roundtrip and single-parameter delta; unsupported hash rejection; repeated-edit rejection. Initial test invocation failed on the missing module (implementation prerequisite, not a gameplay RED). Both handlers were re-decoded and compared instruction-by-instruction. Actual prepared candidate versus baseline resource audit checked3726 live mapped resources: only RID3833 and its enclosing RID0 RIFX container differ. All other resource spans are byte-identical.

Existing test_palette_restore was executed against new actual captures: baseline first return FAILED9043/10800; candidate first return PASSED; candidate second return PASSED. The retained second baseline return independently has9043 differences as well.

## Runtime procedure and limitations

Evidence root: `local/runtime/mm1-transition-zero/`.
- `baseline/`: exact unchanged AppImage, fresh owned prefix, natural intro, initial room, ABC and return twice, second entry maximized, restored afterward.
- `candidate-run/`: private diagnostic AppDir using the same mounted original runtime/assets, copied recipe, fresh owned prefix. After existing prepare_exe, only the checked scene transformer ran; its emitted hash is in game.log. No experimental Wine module was enabled.
- Candidate room→ABC→room twice completed. Second ABC entry was clicked at maximized3840×1011, viewport1246,0 1348×1011, inner640×480. A click at native58,429 produced the visible A/a activity. Restore returned to640×480 and Escape returned to the correct bedroom.
- A subsequent B click at94,429 was sent but its capture still shows A/a. B response is NOT verified (possible activity/input timing, cause not investigated). Therefore do not advertise complete input acceptance.
- No audio acceptance performed. No intro Escape, crash investigation, protection changes or global display changes.
- Baseline stopped by explicit SIGTERM to its verified owned process group: raw_exit=-15. Harness forced_cleanup=false only means its own deadline did not send the signal; this is NOT normal exit.
- Candidate stopped by the360-second harness deadline: raw_exit=-15, forced_cleanup=true, normal_exit_verified=false. Neither run logged a detected exception. No claim of crash repair.

Selected screenshots (relative to evidence root):
- baseline/pair-initial-inner-before.png
- baseline/pair-return1-inner-before.png
- baseline/pair-return2-inner-before.png
- candidate-run/pair-initial-inner-before.png
- candidate-run/pair-return1-inner-before.png
- candidate-run/pair-return2-inner-before.png
- candidate-run/pair-abc2-outer.png
- candidate-run/pair-letterA-inner-before.png
- candidate-run/pair-letterB-inner-before.png (still A, NOT successful B evidence)

`comparison.json` contains counts, byte/resource audit and explicit cleanup qualifications. Capture sidecars contain monotonic timestamps, geometry and bracketed inner/outer sample matches; moving pixels are not proof of clipping.

## Final state / packaging gate

All owned game/Xvfb/viewer processes are gone. The owned AppImage mount was stopped and verified unmounted. The private candidate.AppDir contains symlinks to that now-unmounted original and is NOT directly runnable until rebound; the candidate EXE remains in candidate-run/state/wineprefix32/drive_c/MM1/MAGNUS.EXE. No user state was touched.

No new AppImage built: B interaction and normal exit remain unverified, and the diagnostic transformer currently depends on the read-only original parser. Shipping integration needs a self-contained, tested build-time transform plus exact-artifact acceptance; do not silently ship the development-path hook.

Existing AppImage SHA256 remains30687aa0810860aac9f4b7be5b61a64d4fc4d10d37861b14e1bb2adea57ea537. Staged diff digest remains e8ae800e2c9caf3ef22c014dfb64d7497ee311bd66f9a2bdf50b957229c44ba0. Native project, Win98 VM, original media, existing images and manual saves unchanged. Final disk available6.0GiB. No commit/push or unrelated cleanup.
