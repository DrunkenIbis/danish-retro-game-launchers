#!/usr/bin/env bash
# Run the original NST ReadIT installer in its own private Wine prefix.
set -euo pipefail
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd -- "$HERE/../.." && pwd)"
ID=nordisk-syntetisk-tale
SOURCE="${NST_SOURCE_DIR:-${RETRO_GAME_SOURCE_DIR:-$REPO/local/sources}/$ID}"
RUNTIME="$(realpath -m -- "${NST_RUNTIME_DIR:-${RETRO_GAME_RUNTIME_DIR:-$REPO/local/runtime}/$ID}")"
WINE="${NST_WINE_BIN:-$REPO/local/runners/lutris-GE-Proton7-43-x86_64/bin/wine}"
SERVER="$(dirname -- "$WINE")/wineserver"
if [[ "${1:-}" == --help ]]; then
    printf 'NST_SOURCE_DIR=/path/to/NST %s\nOptional: NST_RUNTIME_DIR, NST_WINE_BIN (absolute path), RETRO_GAME_SOURCE_DIR, RETRO_GAME_RUNTIME_DIR\n' "$0"
    exit 0
fi
[[ $# == 0 ]] || { printf 'Unknown arguments; use --help.\n' >&2; exit 2; }
[[ -f "$SOURCE/setup.exe" && -f "$SOURCE/isscript.msi" ]] || {
    printf 'Original setup.exe and isscript.msi missing in %s\nSet NST_SOURCE_DIR to your original NST folder.\n' "$SOURCE" >&2; exit 1;
}
[[ "$WINE" == /* && -x "$WINE" && -x "$SERVER" ]] || {
    printf 'Missing Wine runner and paired wineserver: %s\n' "$WINE" >&2; exit 1;
}
export WINEPREFIX="$RUNTIME/prefix-ge" WINEARCH=win32
export WINEDLLOVERRIDES='mscoree,mshtml=' WINEDEBUG="${NST_WINEDEBUG:--all}"
mkdir -p -- "$RUNTIME/logs"
exec 9>"$RUNTIME/.install.lock"
flock -n 9 || { printf 'NST installer wrapper is already running.\n' >&2; exit 1; }
if [[ ! -f "$WINEPREFIX/system.reg" ]]; then
    timeout 120 "$WINE" wineboot -u >"$RUNTIME/logs/wineboot-ge.log" 2>&1
    timeout 40 "$SERVER" -w
    [[ -f "$WINEPREFIX/system.reg" ]] || { printf 'Wine bootstrap did not finish.\n' >&2; exit 1; }
fi
cd -- "$SOURCE"
printf 'Original NST installer; enter your licence locally if requested.\nLog: %s/logs/setup.log\n' "$RUNTIME"
set +e
"$WINE" "$PWD/setup.exe" >"$RUNTIME/logs/setup.log" 2>&1
result=$?
"$SERVER" -w
exit "$result"
