#!/usr/bin/env bash
# Repackage the verified software-scaling runtime with only the scene correction.
set -Eeuo pipefail
HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
REPO=$(cd "$HERE/../../.." && pwd -P)
: "${BASE_APPDIR:?Mounted original Software-Scaling AppImage required}"
: "${APPDIR:?New private build directory required}"
: "${OUTPUT_APPIMAGE:?New output path required}"
: "${CACHE_DIR:?New or owned build-tool cache required}"
[[ ! -e $APPDIR && ! -e $OUTPUT_APPIMAGE ]] || { echo 'Refusing overwrite' >&2; exit 1; }
export PYTHONDONTWRITEBYTECODE=1
python3 - "$BASE_APPDIR" "$HERE" <<'PY'
import sys,hashlib
from pathlib import Path
b,h=map(Path,sys.argv[1:]);sys.path.insert(0,str(h));from scene_transition_edit import PREPARED
assert hashlib.sha256((b/'game/seed/drive_c/MM1/MAGNUS.EXE').read_bytes()).hexdigest()==PREPARED
assert int((b/'usr/share/wine/wine.inf').stat().st_mtime)==int((b/'game/seed/.update-timestamp').read_text())
assert (b/'SOFTWARE-SCALING.enabled').is_file()
PY
mkdir -p "$APPDIR" "$CACHE_DIR" "$(dirname "$OUTPUT_APPIMAGE")"
cp -a --reflink=auto "$BASE_APPDIR/." "$APPDIR/"
DEST="$APPDIR/recipe/games/magnus-myggen-leg-og-laer/extras"
install -m644 "$HERE/prepare_exe.py" "$HERE/scene_transition_edit.py" "$DEST/"
python3 "$DEST/prepare_exe.py" "$APPDIR/game/seed/drive_c/MM1/MAGNUS.EXE"
# Make no other runtime, media, loader, display or font changes.
python3 - "$BASE_APPDIR" "$APPDIR" <<'PY'
import sys,json,hashlib
from pathlib import Path
b,a=map(Path,sys.argv[1:]);allowed={'recipe/games/magnus-myggen-leg-og-laer/extras/prepare_exe.py','recipe/games/magnus-myggen-leg-og-laer/extras/scene_transition_edit.py','game/seed/drive_c/MM1/MAGNUS.EXE'}
changed=[]
for p in a.rglob('*'):
 r=str(p.relative_to(a));q=b/r
 if p.is_symlink():assert q.is_symlink() and p.readlink()==q.readlink(),r
 elif p.is_file():
  digest=lambda x:hashlib.file_digest(x.open('rb'),'sha256').hexdigest()
  if not q.is_file() or digest(p)!=digest(q):
   assert r in allowed,r
   changed.append(r)
for p in b.rglob('*'):assert (a/p.relative_to(b)).exists() or (a/p.relative_to(b)).is_symlink(),str(p)
assert set(changed)==allowed,changed
(a/'PALETTE-FIX-BUILD.json').write_text(json.dumps({'changed_files':sorted(changed),'scene_change':'LearnReturn puppetTransition(9) to (0)','experimental':True},indent=2)+'\n')
PY
PROJECT_NAME=magnus-myggen-leg-og-laer-experimental
DISPLAY_NAME='Magnus & Myggen: Leg og Lær (Experimental Palette fix)'
DIST_DIR=$(dirname "$OUTPUT_APPIMAGE")
source "$REPO/scripts/wine-appimage-builder.sh"
wine_appimage_init_defaults
wine_appimage_verify_appdir
wine_appimage_build_appimage
sha256sum "$OUTPUT_APPIMAGE"
