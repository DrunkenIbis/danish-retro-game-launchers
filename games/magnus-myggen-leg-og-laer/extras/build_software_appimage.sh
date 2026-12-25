#!/usr/bin/env bash
# Add an explicitly experimental CPU display layer to an existing verified MM1
# AppDir. Preserve its game, paired Wine runtime, preloader shim and NLS layout.
set -Eeuo pipefail
HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
REPO=$(cd "$HERE/../../.." && pwd -P)
fail() { printf 'MM1 software build: %s\n' "$*" >&2; exit 1; }
PROJECT_NAME=magnus-myggen-leg-og-laer-experimental
DISPLAY_NAME='Magnus & Myggen: Leg og Lær (Experimental Software Scaling)'
APPDIR=${APPDIR:-$REPO/local/runtime/mm1-software-appimage-build/MM1-Software.AppDir}
DIST_DIR=${DIST_DIR:-$REPO/local/appimage-dist}
OUTPUT_APPIMAGE=${OUTPUT_APPIMAGE:-$DIST_DIR/Magnus-Myggen-Leg-og-Laer-Experimental-Software-Scaling-x86_64.AppImage}
CACHE_DIR=${CACHE_DIR:-$REPO/local/runtime/mm1-software-appimage-build/cache}
[[ ! -e $OUTPUT_APPIMAGE && ! -L $OUTPUT_APPIMAGE ]] || fail "Refusing to overwrite $OUTPUT_APPIMAGE"
[[ ! -e $APPDIR && ! -L $APPDIR ]] || fail "Refusing to overwrite $APPDIR"
: "${BASE_APPDIR:?Set BASE_APPDIR to the retained verified MM1 AppDir}"
: "${XVFB_BIN:?Set XVFB_BIN to the Xvfb binary to bundle}"
XKBCOMP_BIN=${XKBCOMP_BIN:-$(command -v xkbcomp)}
XKB_ROOT=${XKB_ROOT:-/usr/share/X11/xkb}
XTST_LIB=${XTST_LIB:-/lib64/libXtst.so.6}
XFIXES_LIB=${XFIXES_LIB:-/lib64/libXfixes.so.3}
APPDIR_ONLY=0
if [[ ${1:-} == --appdir-only ]]; then APPDIR_ONLY=1;shift;fi
(($#==0)) || fail 'Usage: build_software_appimage.sh [--appdir-only]'
source "$REPO/scripts/wine-appimage-builder.sh"
wine_appimage_init_defaults
python3 - "$BASE_APPDIR" "$APPDIR" "$OUTPUT_APPIMAGE" "$HERE" <<'PY'
import sys
from pathlib import Path
base,app,out,source=map(lambda s:Path(s).resolve(),sys.argv[1:])
for a,b in ((base,app),(base,out),(app,out),(app,source)):
    if a==b or a.is_relative_to(b) or b.is_relative_to(a):raise SystemExit('Overlapping build paths refused')
# AppImage --appimage-extract can reset mtimes. Wine treats wine.inf mtime as
# the update generation: preserving bytes alone is insufficient for this seed.
try:
    stamp=int((base/'game/seed/.update-timestamp').read_text().strip())
    if int((base/'usr/share/wine/wine.inf').stat().st_mtime)!=stamp:
        raise ValueError('mismatch')
except (OSError,ValueError):
    raise SystemExit('Baseline wine.inf timestamp differs from seed; use the mounted original AppImage, not an extraction with reset mtimes')
for rel in ('game/seed/system.reg','game/cdrom/MAGNUS.EXE','usr/bin/mm1-server-loader','usr/share/wine/nls/l_intl.nls'):
    if not (base/rel).is_file():raise SystemExit('Missing baseline dependency: '+rel)
for src,rel in [('wine-bundled','usr/bin/wine32'),('wine-bundled','usr/bin/wineserver'),('wine-preloader-bundled','usr/lib/wine-wow64/wine/i386-unix/wine-preloader')]:
    if (source/src).read_bytes()!=(base/rel).read_bytes():raise SystemExit('Baseline loader differs; explicit review required: '+rel)
if (source.parent/'launch.sh').read_bytes()!=(base/'recipe/games/magnus-myggen-leg-og-laer/launch.sh').read_bytes():
    raise SystemExit('Baseline launch route differs; explicit review required')
PY
mkdir -p "$APPDIR" "$DIST_DIR" "$CACHE_DIR"
cp -a --reflink=auto "$BASE_APPDIR/." "$APPDIR/"
python3 "$HERE/bundle_software_display.py" "$APPDIR" --xvfb "$XVFB_BIN" --xkbcomp "$XKBCOMP_BIN" --xkb-root "$XKB_ROOT" --xtst "$XTST_LIB" --xfixes "$XFIXES_LIB"
RECIPE="$APPDIR/recipe/games/magnus-myggen-leg-og-laer"
install -m755 "$HERE/AppRun" "$APPDIR/AppRun"
install -m644 "$HERE/software_display.py" "$RECIPE/extras/software_display.py"
for source_file in software_view.c software_view_geometry.h software-display-tool bundle_software_display.py; do
  install -m644 "$HERE/$source_file" "$RECIPE/extras/$source_file"
done
install -m644 "$HERE/SOFTWARE-SCALING.md" "$APPDIR/SOFTWARE-SCALING.md"
printf '%s\n' 'Experimental CPU display; known input/focus/normal-exit limitations accepted for this build.' > "$APPDIR/SOFTWARE-SCALING.enabled"
# Keep icon/Exec identities and the paired runtime intact; distinguish the label.
python3 - "$APPDIR" <<'PY'
from pathlib import Path
import sys
app=Path(sys.argv[1])
for p in list(app.glob('*.desktop'))+list((app/'usr/share/applications').glob('*.desktop')):
    rows=p.read_text().splitlines()
    p.write_text('\n'.join('Name=Magnus & Myggen: Leg og Lær (Experimental Software Scaling)' if r.startswith('Name=') else r for r in rows)+'\n')
PY
python3 "$HERE/bundle_software_display.py" "$APPDIR" --audit-only
wine_appimage_verify_appdir
"$APPDIR/usr/bin/wine32" --version
"$APPDIR/usr/bin/wineserver" --version
if [[ $APPDIR_ONLY == 0 ]]; then wine_appimage_build_appimage;fi
printf 'Experimental software AppDir: %s\n' "$APPDIR"
