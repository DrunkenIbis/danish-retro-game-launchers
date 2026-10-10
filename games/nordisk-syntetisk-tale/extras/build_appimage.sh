#!/usr/bin/env bash
set -Eeuo pipefail
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
GAME_DIR="$(cd -- "$SCRIPT_DIR/.." && pwd)"
REPO="$(cd -- "$GAME_DIR/../.." && pwd)"
PROJECT_NAME=nordisk-syntetisk-tale
DISPLAY_NAME='NST ReadIT Dansk 1.01.0028'
RUNTIME="${NST_RUNTIME_DIR:-${RETRO_GAME_RUNTIME_DIR:-$REPO/local/runtime}/$PROJECT_NAME}"
PREFIX="$RUNTIME/prefix-ge"
RUNNER="${NST_PACKAGE_RUNNER:-$REPO/local/runners/lutris-GE-Proton7-43-x86_64}"
[[ -s "$PREFIX/system.reg" && -x "$RUNNER/bin/wine" ]]
WINEPREFIX="$PREFIX" timeout 5 "$RUNNER/bin/wineserver" -w || { printf 'Close NST before building.\n' >&2; exit 1; }
python3 "$GAME_DIR/prepare_clipboard.py" "$PREFIX/drive_c/Program Files/NST/ReadIT"
mkdir -p "$SCRIPT_DIR/build" "$SCRIPT_DIR/dist"
WORK="$(mktemp -d "$SCRIPT_DIR/build/nst.XXXXXXXX")"
trap 'rm -rf -- "$WORK"' EXIT
APPDIR="$WORK/$PROJECT_NAME.AppDir"
DIST_DIR="$SCRIPT_DIR/dist"
CACHE_DIR="$WORK/cache"
OUTPUT_APPIMAGE="$DIST_DIR/NST-ReadIT-Dansk-1.01.0028-x86_64.AppImage"
[[ ! -e "$OUTPUT_APPIMAGE" ]] || { printf 'Preserve existing output before rebuilding: %s\n' "$OUTPUT_APPIMAGE" >&2; exit 1; }
source "$REPO/scripts/wine-appimage-builder.sh"
wine_appimage_init_defaults
wine_appimage_validate_base_tools
APPIMAGETOOL_BIN="${NST_APPIMAGETOOL:-$REPO/local/cache/gys-paa-regneslottet/appimagetool-x86_64.AppImage}"
python3 - "$APPIMAGETOOL_BIN" <<'PY'
import hashlib,sys
from pathlib import Path
assert hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() == 'b90f4a8b18967545fda78a445b27680a1642f1ef9488ced28b65398f2be7add2', 'Unexpected appimagetool'
PY
DOWNLOAD_APPIMAGETOOL=0
wine_appimage_reset_dirs
cp -a "$PREFIX" "$APPDIR/game/prefix"
cp -a "$RUNNER" "$APPDIR/usr/wine-ge"
python3 - "$APPDIR/game/prefix" <<'PY'
from pathlib import Path
import shutil,sys
root=Path(sys.argv[1]).resolve()
# Never follow personal-folder links; replace them with empty local folders.
for p in (root/'dosdevices').iterdir():
    if p.is_symlink(): p.unlink()
(root/'dosdevices/c:').symlink_to('../drive_c')
for p in list((root/'drive_c/users').rglob('*')):
    if p.is_symlink():
        p.unlink()
        p.mkdir()
for user in (root/'drive_c/users').iterdir():
    temp=user/'Temp'
    if temp.is_dir():
        shutil.rmtree(temp)
        temp.mkdir()
for p in root.rglob('*'):
    if p.is_symlink() and not p.resolve().is_relative_to(root):
        raise SystemExit(f'Escaping seed link: {p}')
PY
install -m755 "$SCRIPT_DIR/AppRun" "$APPDIR/AppRun"
printf '#!/usr/bin/env bash\nexec "$(cd "$(dirname "$0")/../.." && pwd)/AppRun" "$@"\n' > "$APPDIR/usr/bin/$PROJECT_NAME"
chmod +x "$APPDIR/usr/bin/$PROJECT_NAME"
wine_appimage_write_desktop_file
printf '\nX-AppImage-Version=1.01.0028-clipboard1\n' >> "$APPDIR/$PROJECT_NAME.desktop"
cp "$APPDIR/$PROJECT_NAME.desktop" "$APPDIR/usr/share/applications/$PROJECT_NAME.desktop"
# Use the original executable's icon resource when available.
if command -v wrestool >/dev/null && command -v magick >/dev/null; then
    wrestool -x -t14 "$PREFIX/drive_c/Program Files/NST/ReadIT/ReadIT.exe" > "$WORK/readit.ico"
    magick "$WORK/readit.ico[0]" -resize 256x256 "$WORK/readit.png"
    wine_appimage_write_icon "$WORK/readit.png"
else
    wine_appimage_write_icon
fi
cp "$GAME_DIR/README.md" "$APPDIR/README.md"
wine_appimage_verify_appdir
wine_appimage_build_appimage
(cd "$DIST_DIR" && sha256sum "$(basename "$OUTPUT_APPIMAGE")" > "$(basename "$OUTPUT_APPIMAGE").sha256")
