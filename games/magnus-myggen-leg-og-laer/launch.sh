#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"
GAME_ID="magnus-myggen-leg-og-laer"
SOURCE_BASE="${RETRO_GAME_SOURCE_DIR:-$REPO_ROOT/local/sources}"
RUNTIME_BASE="${RETRO_GAME_RUNTIME_DIR:-$REPO_ROOT/local/runtime}"
SOURCE_DIR="${MM1_SOURCE_DIR:-$SOURCE_BASE/$GAME_ID}"
RUNTIME_DIR="${MM1_RUNTIME_DIR:-$RUNTIME_BASE/${GAME_ID}-allocation-v1}"
ISO_PATH="${MM1_ISO_PATH:-$SOURCE_DIR/Magnus-Myggen-Leg-og-Laer.iso}"
CD_DIR="${MM1_CD_DIR:-$RUNTIME_DIR/cdrom}"
LOOP_DEVICE=""
USE_LOOP_CDROM="${MM1_USE_LOOP_CDROM:-0}"
PREFIX="${WINEPREFIX:-${MM1_WINEPREFIX:-$RUNTIME_DIR/wineprefix32}}"
WINE_BIN="${MM1_WINE_BIN:-}"
CD_DRIVE="${MM1_CD_DRIVE:-d}"
DESKTOP_SIZE="${MM1_DESKTOP_SIZE:-640x480}"
DESKTOP_NAME="${MM1_DESKTOP_NAME:-MagnusMyggenLegOgLaer}"
CENTER_WINDOW="${MM1_CENTER_WINDOW:-1}"
SAVE_DIR="${MM1_SAVE_DIR:-$PREFIX/drive_c/MM1}"
INSTALL_DIR="${MM1_INSTALL_DIR:-$PREFIX/drive_c/MM1}"
WINVER="${MM1_WINVER:-win98}"
MODE="${MM1_MODE:-game}"   # game (= patched installed copy), cdgame (= direct CD diagnostic), setup, stavedit, vfwsetup
EXE_HEAP="${MM1_EXE_HEAP:-0x2400}"
export MM1_EXE_HEAP="$EXE_HEAP"
PREPARE_ONLY="${MM1_PREPARE_ONLY:-0}"
[[ "${1:-}" != --prepare-only ]] || PREPARE_ONLY=1
DRY_RUN="${MM1_DRY_RUN:-0}"
NO_VIRTUAL_DESKTOP="${MM1_NO_VIRTUAL_DESKTOP:-1}"
LOCK_FILE="${MM1_LOCK_FILE:-$RUNTIME_DIR/.mm1-launch.lock}"

log() { printf '[MM1] %s\n' "$*"; }
fatal() { printf '[MM1] ERROR: %s\n' "$*" >&2; exit 1; }
need_cmd() { command -v "$1" >/dev/null 2>&1 || fatal "Mangler kommando: $1"; }

choose_wine() {
  if [[ -n "$WINE_BIN" ]]; then
    command -v "$WINE_BIN" >/dev/null 2>&1 || fatal "MM1_WINE_BIN findes ikke: $WINE_BIN"
    printf '%s\n' "$WINE_BIN"
  elif command -v wine32 >/dev/null 2>&1; then
    printf 'wine32\n'
  elif command -v wine >/dev/null 2>&1; then
    printf 'wine\n'
  else
    fatal 'Mangler wine/wine32'
  fi
}

acquire_launch_lock() {
  if command -v flock >/dev/null 2>&1; then
    mkdir -p "$(dirname "$LOCK_FILE")"
    exec 9>"$LOCK_FILE"
    flock -n 9 || fatal "Magnus & Myggen kører allerede. Stop evt. med: WINEPREFIX='$PREFIX' wineserver -k"
  fi
}

prepare_disc() {
  if [[ -f "$CD_DIR/MAGNUS.EXE" ]]; then
    if [[ -w "$CD_DIR/.windows-label" || ( ! -e "$CD_DIR/.windows-label" && -w "$CD_DIR" ) ]]; then
      printf 'MAGNUS_LEGOGLEAR\n' > "$CD_DIR/.windows-label"
    fi
    prepare_loop_cdrom || true
    return 0
  fi

  [[ -f "$ISO_PATH" ]] || fatal "Hverken cdrom/MAGNUS.EXE eller ISO blev fundet"
  need_cmd 7z
  log "Udpakker ISO til $CD_DIR"
  rm -rf "$CD_DIR"
  mkdir -p "$CD_DIR"
  # Denne WinISO-image giver 'Incorrect big-endian headers' med 7z efter at filerne er udpakket.
  # Accepter derfor exit-koden hvis MAGNUS.EXE faktisk kom ud.
  7z x -y -o"$CD_DIR" "$ISO_PATH" >/dev/null || true
  [[ -f "$CD_DIR/MAGNUS.EXE" ]] || fatal "MAGNUS.EXE blev ikke fundet i $CD_DIR"
  if [[ -w "$CD_DIR/.windows-label" || ( ! -e "$CD_DIR/.windows-label" && -w "$CD_DIR" ) ]]; then
    printf 'MAGNUS_LEGOGLEAR\n' > "$CD_DIR/.windows-label"
  fi
  prepare_loop_cdrom || log "Bruger udpakket CD-mappe som fallback: $CD_DIR"
}

prepare_loop_cdrom() {
  [[ "$USE_LOOP_CDROM" == "1" ]] || return 1
  command -v udisksctl >/dev/null 2>&1 || return 1
  command -v findmnt >/dev/null 2>&1 || return 1
  command -v losetup >/dev/null 2>&1 || return 1

  local dev mountpoint existing setup_out
  existing="$(losetup -j "$ISO_PATH" | awk -F: 'NR==1 {print $1}')"
  if [[ -n "$existing" ]]; then
    dev="$existing"
  else
    setup_out="$(udisksctl loop-setup -f "$ISO_PATH" 2>/dev/null || true)"
    dev="$(printf '%s\n' "$setup_out" | sed -n "s/.* as \(\/dev\/loop[0-9]*\).*/\1/p" | tail -1)"
  fi
  [[ -n "${dev:-}" && -b "$dev" ]] || return 1
  udisksctl mount -b "$dev" >/dev/null 2>&1 || true
  mountpoint="$(findmnt -n -o TARGET "$dev" 2>/dev/null | head -1)"
  [[ -n "$mountpoint" && -f "$mountpoint/MAGNUS.EXE" ]] || return 1
  LOOP_DEVICE="$dev"
  CD_DIR="$mountpoint"
  log "Bruger loop-mountet ISO som CD-ROM: $CD_DIR ($LOOP_DEVICE)"
}

prepare_prefix() {
  local wine="$1"
  export WINEPREFIX="$PREFIX"
  if [[ ! -f "$PREFIX/system.reg" ]]; then
    log "Initialiserer 32-bit Wine-prefix: $PREFIX"
    export WINEARCH=win32
    timeout "${MM1_WINEBOOT_TIMEOUT:-120s}" "$wine" wineboot -u >/dev/null 2>&1 || true
    command -v wineserver >/dev/null 2>&1 && WINEPREFIX="$PREFIX" wineserver -k >/dev/null 2>&1 || true
  fi
  [[ -f "$PREFIX/system.reg" ]] || fatal "Wine-prefix blev ikke initialiseret korrekt: $PREFIX"
  prepare_installed_copy
  # Preserve original MMSYS.DLL; the experimental fix is in MAGNUS.EXE only.
  mkdir -p "$PREFIX/dosdevices"
  rm -f "$PREFIX/dosdevices/${CD_DRIVE}:"
  ln -sfn "$CD_DIR" "$PREFIX/dosdevices/${CD_DRIVE}:"
  # Win16 GetDriveType/CD checks are happier when d:: points at the real
  # loop block device for the ISO.  If loop mounting failed, fall back to
  # registry-only CD-ROM mapping; do not create a text d:: marker file.
  rm -f "$PREFIX/dosdevices/${CD_DRIVE}::"
  if [[ -n "$LOOP_DEVICE" && -b "$LOOP_DEVICE" ]]; then
    ln -s "$LOOP_DEVICE" "$PREFIX/dosdevices/${CD_DRIVE}::"
  fi
  "$wine" reg add 'HKCU\Software\Wine' /v Version /d "$WINVER" /f >/dev/null 2>&1 || true
  "$wine" reg add 'HKCU\Software\Wine\Drives' /v "${CD_DRIVE}:" /d cdrom /f >/dev/null
  # Wine's mount manager reads the machine-wide drive type, not only HKCU.
  "$wine" reg add 'HKLM\Software\Wine\Drives' /v "${CD_DRIVE}:" /d cdrom /f >/dev/null
  repair_mci_avi_registration "$wine"
  write_wine_ini_files
  write_magnus_ini
}

prepare_installed_copy() {
  if [[ ! -f "$INSTALL_DIR/MAGNUS.EXE" ]]; then
    log "Opretter manuel installeret kopi i $INSTALL_DIR"
    mkdir -p "$INSTALL_DIR"
    # Copy the Win16 runtime pieces locally, like the original installer would.
    # Large media/resources may still be read from the real CD-ROM D:.
    cp -f "$CD_DIR"/*.{EXE,DLL,DXR,ICO,HLP,INI,WRI,TXT} "$INSTALL_DIR/" 2>/dev/null || true
    chmod -R u+rwX "$INSTALL_DIR"
  fi
  [[ -f "$INSTALL_DIR/MAGNUS.EXE" ]] || fatal "Kunne ikke oprette installeret kopi: $INSTALL_DIR/MAGNUS.EXE"
  chmod -R u+rwX "$INSTALL_DIR"
  python3 "$SCRIPT_DIR/extras/prepare_exe.py" "$INSTALL_DIR/MAGNUS.EXE"
}

write_wine_ini_files() {
  # The known-good Wine prefix for this Win16 Director title contains these
  # legacy Windows ini files. A fresh Wine 11 prefix may omit them; keep them in
  # generated runtime state instead of depending on stale external leftovers.
  mkdir -p "$PREFIX/drive_c/windows"
  cat > "$PREFIX/drive_c/windows/system.ini" <<'EOF'
[386Enh]
MinSP=4096
MaxBPs=512
device=

[NonWindowsApp]
CommandEnvSize=8192

[memory]
EOF
  cat > "$PREFIX/drive_c/windows/win.ini" <<'EOF'
[Desktop]
Wallpaper=(None)
Pattern=(None)

[memory]
ConventionalMemory=640

[windows]
load=
run=
EOF
}

repair_mci_avi_registration() {
  local wine="$1"
  # Director 4 asks Win16 MCI for AVIVIDEO during intro/scene transitions. Fresh
  # Wine 11 prefixes can miss the extension/type mapping, which shows up as:
  #   MCI_LoadMciDriver Couldn't load driver for type L"AVIVIDEO".
  "$wine" reg add 'HKLM\Software\Microsoft\Windows NT\CurrentVersion\MCI Extensions' /v avi /d AVIVideo /f >/dev/null 2>&1 || true
  "$wine" reg add 'HKLM\Software\Microsoft\Windows NT\CurrentVersion\MCI' /v AVIVideo /d mciavi32.dll /f >/dev/null 2>&1 || true
}

write_magnus_ini() {
  # Match the original installer: Path is the writable install directory;
  # LINGO.INI independently supplies the CD drive to the Director scripts.
  local win_install
  win_install="$(installed_windows_path)"
  mkdir -p "$SAVE_DIR" "$INSTALL_DIR" "$PREFIX/drive_c/windows"
  local ini
  for ini in "$PREFIX/drive_c/windows/MAGNUS.INI" "$PREFIX/drive_c/MAGNUS.INI" "$INSTALL_DIR/MAGNUS.INI"; do
    printf '[MAGNUS]\r\nPath=%s\r\n' "$win_install" > "$ini"
  done
  printf 'on startup\r\n  global gCDDrive\r\n  set gCDDrive = "%s"\r\n  openxlib "fileio"\r\nend startup\r\n' "${CD_DRIVE^^}" > "$INSTALL_DIR/LINGO.INI"
}

installed_windows_path() {
  python3 - "$PREFIX" "$INSTALL_DIR" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1]).resolve() / 'drive_c'
try:
    relative = Path(sys.argv[2]).resolve().relative_to(root)
except ValueError:
    raise SystemExit('MM1_INSTALL_DIR must be inside PREFIX/drive_c')
print('C:\\' + str(relative).replace('/', '\\'))
PY
}

select_exe() {
  case "$MODE" in
    game|installed) printf '%s\\MAGNUS.EXE\n' "$(installed_windows_path)" ;;
    cdgame) printf '%s:\\\\MAGNUS.EXE\n' "${CD_DRIVE^^}" ;;
    setup) printf '%s:\\\\SETUP.EXE\n' "${CD_DRIVE^^}" ;;
    stavedit) printf '%s:\\\\STAVEDIT.EXE\n' "${CD_DRIVE^^}" ;;
    vfwsetup) printf '%s:\\\\VFW\\\\SETUP.EXE\n' "${CD_DRIVE^^}" ;;
    *) fatal "Ukendt MM1_MODE=$MODE (brug game/cdgame/installed/setup/stavedit/vfwsetup)" ;;
  esac
}

start_center_helper() {
  [[ "$CENTER_WINDOW" == "1" ]] || return 0
  [[ -n "${DISPLAY:-}" ]] || return 0
  local width height title
  IFS=x read -r width height <<<"$DESKTOP_SIZE"
  title="$DESKTOP_NAME - Wine Desktop"
  python3 - "$title" "$width" "$height" >/dev/null 2>&1 <<'PY' &
import ctypes, ctypes.util, sys, time

title = sys.argv[1].encode('utf-8', 'replace')
w = int(sys.argv[2]); h = int(sys.argv[3])
lib = ctypes.cdll.LoadLibrary(ctypes.util.find_library('X11') or 'libX11.so.6')

class XWindowAttributes(ctypes.Structure):
    _fields_ = [
        ('x', ctypes.c_int), ('y', ctypes.c_int),
        ('width', ctypes.c_int), ('height', ctypes.c_int),
        ('border_width', ctypes.c_int), ('depth', ctypes.c_int),
        ('visual', ctypes.c_void_p), ('root', ctypes.c_ulong),
        ('class', ctypes.c_int), ('bit_gravity', ctypes.c_int),
        ('win_gravity', ctypes.c_int), ('backing_store', ctypes.c_int),
        ('backing_planes', ctypes.c_ulong), ('backing_pixel', ctypes.c_ulong),
        ('save_under', ctypes.c_int), ('colormap', ctypes.c_ulong),
        ('map_installed', ctypes.c_int), ('map_state', ctypes.c_int),
        ('all_event_masks', ctypes.c_long), ('your_event_mask', ctypes.c_long),
        ('do_not_propagate_mask', ctypes.c_long), ('override_redirect', ctypes.c_int),
        ('screen', ctypes.c_void_p),
    ]

ERROR_HANDLER = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)
def ignore_xerror(display, error_event):
    return 0
_err_cb = ERROR_HANDLER(ignore_xerror)

lib.XOpenDisplay.argtypes = [ctypes.c_char_p]
lib.XOpenDisplay.restype = ctypes.c_void_p
lib.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
lib.XDefaultRootWindow.restype = ctypes.c_ulong
lib.XDefaultScreen.argtypes = [ctypes.c_void_p]
lib.XDefaultScreen.restype = ctypes.c_int
lib.XDisplayWidth.argtypes = [ctypes.c_void_p, ctypes.c_int]
lib.XDisplayWidth.restype = ctypes.c_int
lib.XDisplayHeight.argtypes = [ctypes.c_void_p, ctypes.c_int]
lib.XDisplayHeight.restype = ctypes.c_int
lib.XInternAtom.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
lib.XInternAtom.restype = ctypes.c_ulong
lib.XGetWindowProperty.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_long, ctypes.c_long, ctypes.c_int, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.c_ulong), ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong))]
lib.XGetWindowProperty.restype = ctypes.c_int
lib.XFetchName.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(ctypes.c_char_p)]
lib.XFetchName.restype = ctypes.c_int
lib.XGetWindowAttributes.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(XWindowAttributes)]
lib.XGetWindowAttributes.restype = ctypes.c_int
lib.XMoveResizeWindow.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.c_int, ctypes.c_int, ctypes.c_uint, ctypes.c_uint]
lib.XMoveResizeWindow.restype = ctypes.c_int
lib.XMapRaised.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
lib.XMapRaised.restype = ctypes.c_int
lib.XFlush.argtypes = [ctypes.c_void_p]
lib.XSync.argtypes = [ctypes.c_void_p, ctypes.c_int]
lib.XSetErrorHandler.argtypes = [ERROR_HANDLER]

lib.XSetErrorHandler(_err_cb)
d = lib.XOpenDisplay(None)
if not d:
    raise SystemExit(0)
root = lib.XDefaultRootWindow(d)
screen = lib.XDefaultScreen(d)
sw, sh = lib.XDisplayWidth(d, screen), lib.XDisplayHeight(d, screen)
px = max(0, (sw - w) // 2)
py = max(0, (sh - h) // 2)
net_client_list = lib.XInternAtom(d, b'_NET_CLIENT_LIST', False)
actual_type = ctypes.c_ulong(); actual_format = ctypes.c_int()
nitems = ctypes.c_ulong(); bytes_after = ctypes.c_ulong(); prop = ctypes.POINTER(ctypes.c_ulong)()

def top_windows():
    rc = lib.XGetWindowProperty(d, root, net_client_list, 0, 4096, False, 0, ctypes.byref(actual_type), ctypes.byref(actual_format), ctypes.byref(nitems), ctypes.byref(bytes_after), ctypes.byref(prop))
    if rc != 0 or not prop:
        return []
    return [prop[i] for i in range(nitems.value)]

def window_name(win):
    out = ctypes.c_char_p()
    if lib.XFetchName(d, win, ctypes.byref(out)) and out.value:
        return out.value
    return b''

for _ in range(100):
    for win in top_windows():
        if window_name(win) == title:
            attr = XWindowAttributes()
            if lib.XGetWindowAttributes(d, win, ctypes.byref(attr)):
                lib.XMoveResizeWindow(d, win, px, py, w, h)
                lib.XMapRaised(d, win)
                lib.XSync(d, False)
                raise SystemExit(0)
    time.sleep(0.1)
PY
}

main() {
  local wine exe
  wine="$(choose_wine)"
  if [[ "$DRY_RUN" == "1" ]]; then
    log "Dry-run"
    log "ISO=$ISO_PATH"
    log "CD_DIR=$CD_DIR"
    log "PREFIX=$PREFIX"
    log "WINE=$wine"
    log "MODE=$MODE"
    log "EXE_HEAP=$EXE_HEAP"
    log "DESKTOP=${DESKTOP_NAME},${DESKTOP_SIZE}"
    log "CENTER_WINDOW=$CENTER_WINDOW"
    return 0
  fi
  acquire_launch_lock
  prepare_disc
  if [[ "${MM1_FONT_SCOPE:-1}" == 1 ]]; then
    need_cmd fc-match
    FONTCONFIG_FILE="$(python3 "$SCRIPT_DIR/extras/prepare_fonts.py" "$RUNTIME_DIR")"
    export FONTCONFIG_FILE
  fi
  # Keep the lock in this shell, not in persistent Wine helper processes.
  prepare_prefix "$wine" 9>&-
  # Reload drive-type mappings before the Win16 program starts.
  local wine_path wine_server
  wine_path="$(command -v "$wine")"
  wine_server="$(dirname "$wine_path")/wineserver"
  [[ -x "$wine_server" ]] || fatal "Mangler wineserver ved siden af $wine_path"
  WINEPREFIX="$PREFIX" "$wine_server" -k 9>&- || true
  WINEPREFIX="$PREFIX" timeout 20 "$wine_server" -w 9>&-
  if [[ "$PREPARE_ONLY" == 1 ]]; then
    log "Prepared installed tree: $INSTALL_DIR (no game launched)"
    return 0
  fi
  exe="$(select_exe)"
  export WINEDEBUG="${WINEDEBUG:--all}"
  log "Starter Magnus & Myggen: Leg og Lær ($exe)"
  start_center_helper 9>&-
  case "$MODE" in game|installed) cd "$INSTALL_DIR" ;; *) cd "$CD_DIR" ;; esac
  if [[ "${NO_VIRTUAL_DESKTOP}" == "1" ]]; then
    log "Starter direkte via winevdm uden Wine Explorer virtual desktop (MM1_NO_VIRTUAL_DESKTOP=1)"
    # Win16 NE-programmer skal startes via winevdm. Direkte `wine C:\\...EXE`
    # kan give "Bad EXE format", og Wine Explorer virtual desktop kan give
    # blankt vindue/OPTLOAD/X11 BadWindow for dette Director 4-spil.
    "$wine" 'C:\windows\system32\winevdm.exe' --app-name "$exe" "$exe" 9>&-
  else
    # Keep start /exec as wait owner and explicitly select the Win16 loader.
    # Passing only the NE executable reached gameplay but crashed on exit in
    # the Mint desktop control; explicit winevdm passed the same GUI route.
    log "Starter i Wine Desktop ${DESKTOP_SIZE} via eksplicit winevdm"
    "$wine" start /exec \
      explorer "/desktop=${DESKTOP_NAME},${DESKTOP_SIZE}" \
      'C:\windows\system32\winevdm.exe' --app-name "$exe" "$exe" 9>&-
  fi
}

main "$@"
