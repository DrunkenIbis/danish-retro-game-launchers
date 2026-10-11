# Privat CD-fri AppImage

Fil: `extras/dist/Star-Wars-Yoda-Stories-CD-Free-x86_64.AppImage`

SHA256: `12e80379c8a52a72280617aeaab8c0f58c93d5ed431c97b1939793134107ec5b`

Byg: `./games/star-wars-yoda-stories/extras/build_appimage.sh`

Builderen bruger repoets fælles `scripts/wine-appimage-builder.sh` og den stoppede CD-frie prefix som seed. Den inkluderer GE-Proton7-43-runneren, installerede spilfiler og original registry, men **ingen ISO, CD-mappe eller D:/Z:-mapping**. Personlige Wine-folderlinks erstattes med lokale tomme mapper i seed-kopien. Pakken er privat og indeholder ophavsretligt beskyttede spilfiler; den må ikke committes eller uploades som offentlig release.

Saves/state: `${XDG_DATA_HOME:-$HOME/.local/share}/star-wars-yoda-stories-cd-free-appimage/prefix`. Alternativ: `YODA_APPIMAGE_STATE_DIR=/absolut/mappe`. Første start kopierer seed til skrivbar state. De efterfølgende starter genbruger denne kopi.

## Testresultater

- Build og udpakning af den færdige AppImage lykkedes.
- `AppRun --check` bestod med den bundlede Wine-version.
- Desktopmetadata, root/hicolor-ikoner og .DirIcon findes i den udpakkede færdige pakke.
- Første start fra selve AppImage-filen med frisk isoleret state blev visuelt verificeret: Luke i skoven, R2-D2 og Dagobah-dialogen.
- `/proc` viste Wine-preloader og wineserver fra den aktuelle AppImage-mount, ikke system-Wine.
- Efter Wine-start var C: eneste drevmapping; ingen D:, Z: eller rå CD-device. Ingen optisk enhed i lsblk og CDEmu-device 0 tom.
- Spil-EXE er original og uændret. Ingen no-CD-patch.
- Interaktiv gameplay/lyd/gem-hent i denne AppImage, normal afslutning, genstart med samme state og standard-state-test afventer brugerens test. Kildespillets bekræftelse overføres ikke automatisk til pakken.

## Værtskrav og begrænsninger

Wine er bundlet, men dette er ikke en clean-machine-portabilitetstest. Linux x86_64 skal have 32-bit glibc-loader `/lib/ld-linux.so.2`, passende grafik-/lydbiblioteker, X11/XWayland, Bash, coreutils og flock. FUSE kan omgås med AppImages `--appimage-extract-and-run`. Ingen Lutris, ISO-mount eller CDEmu kræves af launcheren.

Builderen pakker den eksisterende installerede seed; original setup er fortsat en interaktiv guide, ikke en fuld unattended geninstallation.
