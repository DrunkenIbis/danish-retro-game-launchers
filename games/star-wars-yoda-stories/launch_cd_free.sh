#!/usr/bin/env bash
set -Eeuo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
export YODA_RUNTIME_DIR="${YODA_CD_FREE_RUNTIME_DIR:-${RETRO_GAME_RUNTIME_DIR:-$ROOT/local/runtime}/star-wars-yoda-stories-cd-free}"
GAME="$YODA_RUNTIME_DIR/wineprefix32/drive_c/Program Files/LucasArts/Yoda"
[[ -s "$GAME/Yodesk.exe" && -s "$GAME/yodesk.dta" ]] || {
    printf 'CD-fri kopi mangler; se CD-FREE.md. Originalinstallationen ændres ikke.\n' >&2
    exit 1
}
# Never enter media preparation or installer mode from this launcher.
exec "$HERE/launch.sh" game
