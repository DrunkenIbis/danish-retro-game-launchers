#!/usr/bin/env bash
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd -- "$HERE/../.." && pwd)"
RUNTIME="$(realpath -m -- "${NST_RUNTIME_DIR:-${RETRO_GAME_RUNTIME_DIR:-$REPO/local/runtime}/nordisk-syntetisk-tale}")"
WINE="${NST_WINE_BIN:-$REPO/local/runners/lutris-GE-Proton7-43-x86_64/bin/wine}"
SERVER="$(dirname -- "$WINE")/wineserver"
export WINEPREFIX="$RUNTIME/prefix-ge" WINEARCH=win32
export WINEDLLOVERRIDES='msi,msihnd,msimsg=n;mscoree,mshtml=' WINEDEBUG="${NST_WINEDEBUG:--all}"
APP="$WINEPREFIX/drive_c/Program Files/NST/ReadIT"
[[ -f "$APP/ReadIT.exe" && -f "$WINEPREFIX/system.reg" ]] || {
    printf 'NST installation missing. Run install.sh first.\n' >&2; exit 1;
}
[[ "$WINE" == /* && -x "$WINE" && -x "$SERVER" ]] || {
    printf 'Missing Wine runner or paired wineserver: %s\n' "$WINE" >&2; exit 1;
}
mkdir -p -- "$RUNTIME/logs"
exec 9>"$RUNTIME/.launch.lock"
flock -n 9 || { printf 'NST is already running.\n' >&2; exit 1; }
python3 "$HERE/prepare_clipboard.py" "$APP" >/dev/null
cd -- "$APP"
set +e
"$WINE" ./ReadIT-clipboard.exe "$@" >"$RUNTIME/logs/readit.log" 2>&1
result=$?
"$SERVER" -w
exit "$result"
