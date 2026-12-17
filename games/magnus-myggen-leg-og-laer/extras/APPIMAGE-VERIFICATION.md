# MM1 AppImage verification

Artifact: local/appimage-dist/Magnus-Myggen-Leg-og-Laer-Experimental-x86_64.AppImage
Size:425456832 bytes
SHA256:76f1db3390fc3bc211a5cef7b60e325771358ced2621a4714fcb8b26856d19e5

Actual shared appimagetool build completed. The image was run with --appimage-extract-and-run in a private bwrap/Xvfb640x480x24 environment; original local/sources and local/analysis paths were hidden. This tests the exact packaged bytes, not just the build AppDir. FUSE launch was not tested.

19 explicit automated tests passed (test_appimage, test_patch, test_prepare, test_fonts); shell syntax and scoped git diff --check passed.

Evidence under local/runtime/mm1-appimage-test:
- First attempt stopped on read-only .windows-label permission. Canonical launch.sh now checks label-file writability instead of directory alone; source rebuilt into this artifact.
- Reuse test initially remained at Wine configuration update with a45-second window. A subsequent120-second reuse run reached bedroom/ABC; reuse-action-02.png visibly shows A/a. reuse-action-03.png shows the known Wine crash on return.
- reuse-processes.json confirms wine-preloader and DLL mappings from the AppImage's extracted location. It also shows a host /usr/share/wine/nls/l_intl.nls mapping; dependency closure alone does not establish zero host-data reliance.
- local/runtime/mm1-appimage-test-fresh: empty state still at Wine configuration update at120seconds, then intentionally stopped. This is a startup blocker, not accepted first launch.
- local/runtime/mm1-appimage-test-nomono: disabling optional mscoree/mshtml in test environment did not solve first startup; not promoted into AppRun.

No claim of sound/save/quit, general portability or complete playability. The package is a private experimental artifact, not a finished release. No AppImage upload or new commit/push performed.

Build-specific fixes: wineserver --version writes stderr; capture2>&1. Usr-merged distro dependency symlinks may be copied under AppDir/lib while their actual targets live under AppDir/usr/lib; resolve verified host library aliases during bundling and materialize them before closed-loader dependency audit.
