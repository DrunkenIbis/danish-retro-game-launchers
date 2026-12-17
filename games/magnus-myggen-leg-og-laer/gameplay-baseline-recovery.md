# Recovery of the earlier interactive baseline

Status: historical user-reported interaction recovered, not re-tested or stable gameplay acceptance.

## Primary history evidence

Session `20260928_122306_b7f2a1`, launch message 36384, process `proc_8714db307a43`, user message 36389: "spillet kører mennår jeg trykker på noget får jeg". The attached `/home/test/.hermes/images/clip_20260928_145446_12.png` shows Director Player 4.0 reporting `Not enough memory to load 'MMB03.dxr'`. The screenshot is black behind the modal; it is not visual evidence of the preceding gameplay. Message 36393 says the game then crashes; `paste_2_145506.txt` records read fault 000007b8 at 664039a8 (`lret`), Wine 5.12 GE, Windows 98. The exact clicked object is not identified in that historical message.

## Exact recovered setup

Root: `/home/test/danish-retro-game-launchers/local/runtime/magnus-myggen-leg-og-laer-ge743-fresh-20260928`
Prefix: root `/wineprefix32`, NOT fonts/shortpath/MM1-path/8bit experiments.
Runner: `/home/test/danish-retro-game-launchers/local/runners/lutris-GE-Proton7-43-x86_64`
CWD: prefix `/drive_c/Program Files/MAGNUS`
Windows version: win98.
Original MAGNUS.EXE, NE heap 0100, SHA256 f105696d890ed31d2c841906fa6d5314d815c637672dbe7ceeb2d6b7433b31d5.
Direct invocation, not Wine Explorer virtual desktop:

    wine 'C:\windows\system32\winevdm.exe' --app-name 'C:\Program Files\MAGNUS\MAGNUS.EXE' 'C:\Program Files\MAGNUS\MAGNUS.EXE'

Explicit historical environment: WINEPREFIX above, WINEARCH=win32, WINEDEBUG=+seh, LD_LIBRARY_PATH=<runner>/lib:<runner>/lib64. No private FONTCONFIG_FILE was added by this command. Host display, no Xephyr.
Log: root `/logs/game-single-cdemu.log`.
CD: D: -> /run/media/test/MAGNUS111; D:: -> /dev/sr1 (CDEmu). Historical readback after launch showed only C:, D:, Z: filesystem drives. The previous /dev/loop0 mount had just been removed. Therefore this specific interactive attempt was NOT a loop-only ISO test. The user's separate recollection of earlier loop-mount gameplay remains a distinct lead.

## Current read-only verification

The prefix still exists. Current EXE SHA256 and heap match the historical original; user.reg still reports win98. D:/D:: mappings match. Windows/MAGNUS.INI currently contains Path=C:\PROG~FBU\MAGNUS. The historical log remains present. This is not a byte-for-byte prefix snapshot comparison: other mutable state has not been proven unchanged.

## Reproduction boundary

Clone this stopped prefix, preserving original EXE, original install location, win98, normal fonts and direct launch. Do not add later font/heap/path/desktop/color experiments. First reproduce user interaction, then capture the specific click and resulting MMB03.DXR load/crash. Keep the recovered source prefix untouched.
