#!/usr/bin/env bash
# Preserve the palette-fixed image; replace only its display cursor transport.
set -Eeuo pipefail
HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
REPO=$(cd "$HERE/../../.." && pwd -P)
: "${BASE_APPDIR:?Mounted Palette-fix AppImage required}"
: "${APPDIR:?New private build directory required}"
: "${OUTPUT_APPIMAGE:?Separate Cursor-fix output path required}"
: "${CACHE_DIR:?Owned build-tool cache required}"
XFIXES_LIB=${XFIXES_LIB:-/lib64/libXfixes.so.3}
[[ ! -e $APPDIR && ! -L $APPDIR && ! -e $OUTPUT_APPIMAGE && ! -L $OUTPUT_APPIMAGE ]] || { echo 'Refusing overwrite' >&2; exit 1; }
export PYTHONDONTWRITEBYTECODE=1
python3 - "$BASE_APPDIR" "$APPDIR" "$OUTPUT_APPIMAGE" <<'PY'
import sys
from pathlib import Path
b,a,o=map(lambda s:Path(s).resolve(),sys.argv[1:])
for x,y in ((b,a),(b,o),(a,o)):
 assert x!=y and not x.is_relative_to(y) and not y.is_relative_to(x),'Overlapping paths'
assert (b/'PALETTE-FIX-BUILD.json').is_file(),'Palette-fixed baseline required'
assert int((b/'usr/share/wine/wine.inf').stat().st_mtime)==int((b/'game/seed/.update-timestamp').read_text()),'Use mounted image, not timestamp-reset extraction'
PY
mkdir -p "$APPDIR" "$CACHE_DIR" "$(dirname "$OUTPUT_APPIMAGE")"
cp -a --reflink=auto "$BASE_APPDIR/." "$APPDIR/"
cc -O2 -Wall -Wextra -Werror "$HERE/software_view.c" -lX11 -ldl -o "$APPDIR/display/bin/software-view.elf"
python3 - "$BASE_APPDIR" "$APPDIR" "$HERE" "$XFIXES_LIB" <<'PY'
import sys,hashlib,json,shutil
from pathlib import Path
b,a,h,fixes=map(Path,sys.argv[1:]);sys.path.insert(0,str(h))
from bundle_software_display import dependencies,audit
sha=lambda p:hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
allowed={'display/bin/software-view.elf','display/dependency-audit.json','display/required-libraries.txt','display/provenance.json'}
# No silent host dependency and no unrelated existing runtime upgrades.
for src in [fixes]+dependencies(fixes)+dependencies(a/'display/bin/software-view.elf'):
 dest=a/'display/lib'/src.name
 if dest.exists():assert sha(src)==sha(dest),'Existing display dependency differs: '+src.name
 else:shutil.copy2(src,dest);allowed.add(str(dest.relative_to(a)))
recipe=Path('recipe/games/magnus-myggen-leg-og-laer/extras')
for name in ['software_view.c','bundle_software_display.py','build_software_appimage.sh','build_cursor_appimage.sh']:
 dest=a/recipe/name;shutil.copy2(h/name,dest);allowed.add(str(recipe/name))
libs={p.name:sha(p) for p in (a/'display/lib').iterdir() if p.is_file()}
(a/'display/required-libraries.txt').write_text(''.join(n+'\n' for n in sorted(libs)))
provenance=json.loads((a/'display/provenance.json').read_text());provenance['libraries']=libs;provenance['cursor_transport']='XFixes original premultiplied cursor, CPU composite, no replacement artwork'
(a/'display/provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
audit(a)
changed=[]
for p in a.rglob('*'):
 rel=str(p.relative_to(a));q=b/rel
 if p.is_symlink():assert q.is_symlink() and p.readlink()==q.readlink(),rel
 elif p.is_file() and (not q.is_file() or sha(p)!=sha(q)):
  assert rel in allowed,rel
  changed.append(rel)
for p in b.rglob('*'):
 q=a/p.relative_to(b);assert q.exists() or q.is_symlink(),str(p)
assert sha(a/'game/seed/drive_c/MM1/MAGNUS.EXE')==sha(b/'game/seed/drive_c/MM1/MAGNUS.EXE')
(a/'CURSOR-FIX-BUILD.json').write_text(json.dumps({'changed_files':sorted(changed),'game_exe_unchanged_sha256':sha(a/'game/seed/drive_c/MM1/MAGNUS.EXE'),'experimental':True},indent=2)+'\n')
PY
PROJECT_NAME=magnus-myggen-leg-og-laer-experimental
DISPLAY_NAME='Magnus & Myggen: Leg og Lær (Experimental Palette Cursor fix)'
DIST_DIR=$(dirname "$OUTPUT_APPIMAGE")
source "$REPO/scripts/wine-appimage-builder.sh"
wine_appimage_init_defaults
wine_appimage_verify_appdir
wine_appimage_build_appimage
sha256sum "$OUTPUT_APPIMAGE"
