#!/usr/bin/env bash
# Private experimental package: requires an installed runtime from owned media.
set -Eeuo pipefail
SCRIPT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
GAME_DIR=$(cd "$SCRIPT_DIR/.." && pwd -P)
REPO_ROOT=$(cd "$GAME_DIR/../.." && pwd -P)
PROJECT_NAME=magnus-myggen-leg-og-laer-experimental
DISPLAY_NAME='Magnus & Myggen: Leg og Lær (Experimental)'
APPDIR=${APPDIR:-$REPO_ROOT/local/runtime/mm1-appimage-build/$PROJECT_NAME.AppDir}
DIST_DIR=${DIST_DIR:-$REPO_ROOT/local/appimage-dist}
CACHE_DIR=${CACHE_DIR:-$REPO_ROOT/local/cache/$PROJECT_NAME}
MM1_RUNTIME_DIR=${MM1_RUNTIME_DIR:-$REPO_ROOT/local/runtime/magnus-myggen-leg-og-laer-allocation-v1}
OUTPUT_APPIMAGE=${OUTPUT_APPIMAGE:-$DIST_DIR/Magnus-Myggen-Leg-og-Laer-Experimental-x86_64.AppImage}
source "$REPO_ROOT/scripts/wine-appimage-builder.sh"
wine_appimage_init_defaults
while (($#)); do
  case $1 in
    --appdir-only) APPDIR_ONLY=1 ;;
    --no-download) DOWNLOAD_APPIMAGETOOL=0 ;;
    -h|--help) printf '%s\n' 'Usage: build_appimage.sh [--appdir-only] [--no-download]' 'Set MM1_RUNTIME_DIR to a stopped, prepared owned-ISO runtime (cdrom, wineprefix32, fonts).' 'Optional: APPDIR DIST_DIR CACHE_DIR OUTPUT_APPIMAGE APPIMAGETOOL_BIN'; exit 0 ;;
    *) wine_appimage_fatal "Unknown argument: $1" ;;
  esac
  shift
done
wine_appimage_validate_base_tools
for tool in flock timeout readlink; do wine_appimage_need "$tool"; done
# Refuse overlapping/destructive output paths before the shared reset helper.
python3 "$SCRIPT_DIR/appimage_support.py" preflight "$MM1_RUNTIME_DIR" "$APPDIR" "$DIST_DIR" "$CACHE_DIR" "$GAME_DIR"
WINE_ELF=/usr/lib/wine-wow64/wine/i386-unix/wine
SERVER_ELF=$(readlink -f "$(command -v wineserver)")
[[ -x $WINE_ELF && -x $SERVER_ELF ]] || wine_appimage_fatal 'Matching system Wine32/server missing'
[[ $("$WINE_ELF" --version) == wine-11.21* && $("$SERVER_ELF" --version 2>&1) == 'Wine 11.21' ]] || wine_appimage_fatal 'This experimental seed requires Wine 11.21 (including Win16 support)'
exec 9>"$MM1_RUNTIME_DIR/.mm1-launch.lock"
flock -n 9 || wine_appimage_fatal 'Source runtime is running'
WINEPREFIX="$MM1_RUNTIME_DIR/wineprefix32" timeout 3 "$SERVER_ELF" -w 9>&- || wine_appimage_fatal 'Source wineserver still active'
wine_appimage_reset_dirs
RECIPE="$APPDIR/recipe/games/magnus-myggen-leg-og-laer"
mkdir -p "$RECIPE/extras" "$APPDIR/game/seed"
install -m755 "$GAME_DIR/launch.sh" "$RECIPE/launch.sh"
for helper in prepare_exe.py scene_transition_edit.py experimental_patch.py optload_codec.py prepare_fonts.py appimage_support.py; do
  install -m644 "$SCRIPT_DIR/$helper" "$RECIPE/extras/$helper"
done
cp -a --reflink=auto "$MM1_RUNTIME_DIR/wineprefix32/." "$APPDIR/game/seed/"
cp -a --reflink=auto "$MM1_RUNTIME_DIR/cdrom" "$MM1_RUNTIME_DIR/fonts" "$APPDIR/game/"
python3 "$SCRIPT_DIR/appimage_support.py" sanitize "$APPDIR/game"
# This is a win32 prefix: omit the unrelated 1.5GB Wine64 DLL tree.
# Shared dependency bundling below also collects the matching 64-bit server ABI.
mkdir -p "$APPDIR/usr/lib/wine-wow64" "$APPDIR/usr/share/wine"
cp -a --reflink=auto /usr/lib/wine-wow64/. "$APPDIR/usr/lib/wine-wow64/"
cp -a --reflink=auto /usr/share/wine/. "$APPDIR/usr/share/wine/"
# The distro wine32 shell script is not relocatable; use explicit paired ELFs.
install -m755 "$SERVER_ELF" "$APPDIR/usr/bin/mm1-wineserver.elf"
# Wine dlopens these font/audio/X11 libraries; ldd alone cannot discover them.
for lib in libfontconfig.so.1 libfreetype.so.6 libXrender.so.1 libXrandr.so.2 libXi.so.6 libXcursor.so.1 libXfixes.so.3 libasound.so.2 libpulse.so.0; do
  [[ -f /usr/lib/$lib ]] || wine_appimage_fatal "Missing 32-bit runtime library: $lib"
  wine_appimage_copy_one_dep "/usr/lib/$lib"
  wine_appimage_collect_deps_from_binary "/usr/lib/$lib"
done
wine_appimage_collect_runtime_deps
python3 "$SCRIPT_DIR/appimage_support.py" libraries "$APPDIR"
# Keep a real loader copy beside wineserver, not a symlink: /proc/self/exe
# must resolve inside usr/bin for Wine's ../share/wine/nls lookup.
install -m755 "$APPDIR/lib64/ld-linux-x86-64.so.2" "$APPDIR/usr/bin/mm1-server-loader"
install -m755 "$SCRIPT_DIR/wine-bundled" "$APPDIR/usr/bin/wine32"
cp "$APPDIR/usr/bin/wine32" "$APPDIR/usr/bin/wineserver"
# ntdll re-execs its sibling preloader for both startup and child processes.
# The stock preloader reopens Wine's absolute /lib/ld-linux.so.2 PT_INTERP.
install -m755 "$SCRIPT_DIR/wine-preloader-bundled" "$APPDIR/usr/lib/wine-wow64/wine/i386-unix/wine-preloader"
install -m755 "$SCRIPT_DIR/AppRun" "$APPDIR/AppRun"
printf '#!/usr/bin/env bash\nexec "$(cd "$(dirname "$0")/../.." && pwd)/AppRun" "$@"\n' > "$APPDIR/usr/bin/$PROJECT_NAME"
chmod +x "$APPDIR/usr/bin/$PROJECT_NAME"
install -m644 "$SCRIPT_DIR/APPIMAGE.md" "$APPDIR/EXPERIMENTAL.md"
wine_appimage_write_desktop_file
wine_appimage_write_icon "$MM1_RUNTIME_DIR/cdrom/MAGNUS.ICO"
wine_appimage_verify_appdir
"$APPDIR/usr/bin/wine32" --version
"$APPDIR/usr/bin/wineserver" --version
chmod -R a-w "$APPDIR/game"
wine_appimage_log 'EXPERIMENTAL: Sans-only ABC return fix verified in source; graphics/audio/portability remain experimental.'
if [[ $APPDIR_ONLY == 0 ]]; then wine_appimage_build_appimage; fi
wine_appimage_summarize
