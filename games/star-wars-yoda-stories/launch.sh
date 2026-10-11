#!/usr/bin/env bash
set -Eeuo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$HERE/../.." && pwd)"
GAME_ID=star-wars-yoda-stories
ISO="${YODA_ISO:-${RETRO_GAME_SOURCE_DIR:-$REPO_ROOT/local/sources}/$GAME_ID/YODA.iso}"
RUNTIME="${YODA_RUNTIME_DIR:-${RETRO_GAME_RUNTIME_DIR:-$REPO_ROOT/local/runtime}/$GAME_ID}"
PREFIX="$RUNTIME/wineprefix32"
CD="$RUNTIME/cdrom"
GAME="$PREFIX/drive_c/Program Files/LucasArts/Yoda"
MODE="${1:-game}"
fatal() { printf '%s\n' "$*" >&2; exit 1; }
case "$MODE" in
    dry-run) printf 'ISO=%s\nRUNTIME=%s\nWINEPREFIX=%s\n' "$ISO" "$RUNTIME" "$PREFIX"; exit 0 ;;
    --help|-h) printf 'Brug: %s [game|prepare|setup|dry-run]\n' "$0"; exit 0 ;;
    game|prepare|setup) ;;
    *) fatal "Ukendt valg: $MODE" ;;
esac
installed() { [[ -s "$GAME/Yodesk.exe" && -s "$GAME/yodesk.dta" ]]; }
# Verify original media before creating a prefix. Installed games need no ISO.
if [[ "$MODE" != game ]] || ! installed; then
    [[ -f "$ISO" ]] || fatal "ISO mangler: $ISO"
    EXPECTED_SHA256=864e7e34c277021cd67ed1f1615e5562ba06ec92d9b4c16f0783d6017597b2b2
    actual="$(sha256sum "$ISO")"
    [[ "${actual%% *}" == "$EXPECTED_SHA256" ]] || fatal "Forkert ISO SHA256: $ISO"
fi
mkdir -p "$RUNTIME/logs"
RUNTIME="$(cd "$RUNTIME" && pwd)"
PREFIX="$RUNTIME/wineprefix32"; CD="$RUNTIME/cdrom"
GAME="$PREFIX/drive_c/Program Files/LucasArts/Yoda"
exec 9>"$RUNTIME/.launch.lock"
flock -n 9 || fatal 'Spillet eller installationen kører allerede.'
if [[ "$MODE" != game ]] || ! installed; then
    if [[ ! -f "$CD/.verified-yoda-v1" ]]; then
        [[ ! -e "$CD" ]] || fatal "Ufuldstændig CD-mappe; bevar/flyt den før nyt forsøg: $CD"
        staging="$(mktemp -d "$RUNTIME/cdrom-stage.XXXXXX")"
        # Only game + original installer; bonus Making Magic is not needed.
        7z x -y -o"$staging" "$ISO" 'Yoda/*' setup.exe Yodaplay.exe AUTORUN.INF >"$RUNTIME/logs/extract.log"
        [[ -s "$staging/Yoda/Yodesk.exe" && -s "$staging/Yoda/yodesk.dta" ]] || fatal 'ISO mangler spilfiler'
        printf 'YODA\n' >"$staging/.windows-label"
        touch "$staging/.verified-yoda-v1"
        mv "$staging" "$CD"
    fi
fi
if [[ "$MODE" == prepare ]]; then printf 'CD-filer verificeret og klar: %s\n' "$CD"; exit 0; fi
WINE="${YODA_WINE_BIN:-$REPO_ROOT/local/runners/lutris-GE-Proton7-43-x86_64/bin/wine}"
[[ -x "$WINE" ]] || fatal "Wine-runner mangler: $WINE (se README.md)"
WINE="$(realpath "$WINE")"
SERVER="$(dirname "$WINE")/wineserver"
[[ -x "$SERVER" ]] || fatal "Parret wineserver mangler: $SERVER"
export WINEPREFIX="$PREFIX" WINEARCH=win32 WINEDEBUG="${YODA_WINEDEBUG:--all}"
export WINEDLLOVERRIDES='mscoree,mshtml='
if [[ ! -f "$PREFIX/system.reg" ]]; then
    timeout 120 "$WINE" wineboot -u >"$RUNTIME/logs/wineboot.log" 2>&1 || fatal 'wineboot fejlede; se logs/wineboot.log'
    timeout 30 "$SERVER" -w || fatal 'Wine bootstrap afsluttede ikke'
fi
if [[ "$MODE" == setup ]] || ! installed; then
    [[ ! -e "$PREFIX/dosdevices/d:" || -L "$PREFIX/dosdevices/d:" ]] || fatal 'D: er ikke et symlink'
    ln -sfnT "$CD" "$PREFIX/dosdevices/d:"
    "$WINE" reg add 'HKCU\Software\Wine\Drives' /v d: /d cdrom /f >"$RUNTIME/logs/drive.log" 2>&1
    printf 'Gennemfør original setup med standardmappen. Fravælg online-registrering og start af spillet.\n'
    cd "$CD"
    status=0
    "$WINE" 'D:\setup.exe' >"$RUNTIME/logs/setup.log" 2>&1 || status=$?
    "$SERVER" -w
    [[ "$status" == 0 ]] || fatal "Setup afsluttede med $status"
    installed || fatal 'Installationen mangler Yodesk.exe/yodesk.dta. Kør setup igen.'
    [[ "$MODE" != setup ]] || exit 0
fi
cd "$GAME"
status=0
"$WINE" Yodesk.exe >"$RUNTIME/logs/game.log" 2>&1 || status=$?
"$SERVER" -w
exit "$status"
