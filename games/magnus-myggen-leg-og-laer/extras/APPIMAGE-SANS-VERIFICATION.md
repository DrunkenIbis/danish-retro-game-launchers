# Sans-only AppImage rebuild and colour check

Supersedes the artifact-specific results in APPIMAGE-VERIFICATION.md for this new build.

Artifact: local/appimage-dist/Magnus-Myggen-Leg-og-Laer-Experimental-x86_64.AppImage
Size: 423924928 bytes
SHA256: f33b2622264bb9d7c56ee900d042e00d26d389d66985f899b0f610b06ca419b9
Seed: local/analysis/mm1-installer/iso-clean-launch-wtm_nups/runtime

Built through extras/build_appimage.sh using the current Sans-only helpers and matching bundled Wine. The actual AppImage was FUSE-mounted, then exposed read-only at /opt/mm1-package in a private bwrap/Xvfb sandbox. Original ISO/source and analysis directories were hidden. New writable state was seeded; no previous test state was reused. This is a fixed-mount-path test of the actual image, not evidence that arbitrary double-click/extract-and-run first startup is repaired.

Observed and visually inspected:
- First launch reached the game.
- fresh-action-02.png shows correct ABC A/a.
- Return from ABC and outdoor transition completed without the previous crash.
- fresh-action-04.png still shows the sharply bounded orange/green/red corrupted band across the top. Packaging does not fix that graphics defect.
- 19 explicit unit tests passed after rebuilding; owned Wine/Xvfb processes were absent after intentional cleanup.

Logs, harness and screenshots: local/runtime/mm1-appimage-sans-colour-test/.
No claim of full playability, cross-distribution support, audio/save/normal UI exit.
The prior extract-and-run first-state configuration hang remains a separate unclosed observation; the successful fixed FUSE mount does not prove that route.

Removed only previous disposable mm1-appimage-test*/state directories and the generated build AppDir to recover disk space. Original ISO, source installations, logs and screenshots were retained. No new commit or push was performed.

Follow-up scene transition: in mm1-appimage-next-scene-right, clicking the right
edge of the tree-house exterior reached another outdoor scene. Visually inspected
reuse-action-05.png and reuse-action-06.png: the horizontal corrupted top band is
absent in this next scene. This does not prove all graphics defects are repaired
or, in that particular test, establish whether the band reappears upon returning. The earlier gate click
in mm1-appimage-next-scene did not change scenes and is not transition evidence.

A subsequent direct bedroom → exterior → neighboring scene → exterior test
(without ABC) confirmed that returning clears the band; all 28,620 sampled
top-band pixels matched the original. See
[palette transition findings](PALETTE-TRANSITION-FINDINGS.md).
