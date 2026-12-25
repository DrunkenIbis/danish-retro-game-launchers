# MM1 – Experimental Software Scaling

**Eksperimentel prøveversion, bygget efter ønske trods kendte fejl. Ikke en færdig eller fuldt fungerende udgave.**

## Ændringen

Spillet kører på et privat, fast 640×480-display. Et almindeligt ydre vindue
forstørrer grafikken med CPU-baseret nearest-neighbour-skalering. Maksimering
bevarer proportionerne og bruger sorte kanter; gendannelse viser igen det lille
vindue. Klikpositioner omregnes til spillets oprindelige koordinater.

Der kræves ikke Gamescope eller en Vulkan-kompatibel GPU. AppImage indeholder
Xvfb, tastaturdata/xkbcomp, præsentationsprogram og deres private ELF64-biblioteker.
Xvfb lytter ikke på TCP og kræver en separat, tilfældig X-auth-cookie. Det ydre
vindue kræver et tilgængeligt X11-display (eventuelt Xwayland under Wayland).
Eksisterende værtskrav fra basispakken – bl.a. bash, python3, flock, cp og timeout –
er uændrede. Ingen ekstra pakke installeres i systemet ved start.

## Kendte problemer – stadig til stede

- Mus/tastatur/fokus kan reagere upålideligt efter ABC-/vinduesforløb.
- Escape og vinduets lukkeknap forsøger spillets egen afslutning, men normal
  afslutning kan svigte. Denne udgave indeholder **ikke** en dokumenteret rettelse.
- Farve-/palettefejl efter ABC kan fortsat forekomme.
- Den særskilte opstartsfejl på fysisk Mint Cinnamon er **ikke løst eller afkræftet**.
- Lydkvalitet, gem/genindlæs og fuld gennemspilning er ikke godkendt for denne udgave.

Afprøvningen af CPU-prototypen viste rigtig skalering og ABC-navigation, men måtte
sluttes med målrettet procesoprydning; dette er ikke normal spilafslutning. En grøn
pixel/input-fixture-test betyder ikke, at alle spillets input-/afslutningsfejl er løst.

## Data og gamle udgaver

Standarddata ligger separat i:

```
~/.local/share/magnus-myggen-leg-og-laer-experimental-software-scaling/
```

Gamle AppImages og deres gemte spil ændres ikke. `MM1_APPIMAGE_STATE_DIR` kan fortsat
angive en særskilt datamappe. Brug en ny mappe til afprøvning, ikke gamle gemte data.
Det normale Wine32-runtime, den private preloader/loader, NLS-filerne og den
640×480 Wine-desktoprute med eksplicit winevdm er bevaret fra basispakken.

## Packaging notes

`build_software_appimage.sh` takes an existing verified MM1 AppDir and refuses to
overwrite the destination or output AppImage. It verifies the retained loader,
preloader and launch route before cloning with reflink support, then adds a
`SOFTWARE-SCALING.enabled` marker and the separate `display/` runtime. It also
requires the original wine.inf modification time to match the seed's update
stamp. A plain AppImage extraction can reset timestamps and trigger an unwanted
Wine prefix update; use the mounted original AppImage as BASE_APPDIR in that case.

`bundle_software_display.py` collects the ELF64 dependency closure into
`display/lib`, including libXtst (loaded dynamically). Every display tool executes
through its bundled loader; missing manifest libraries fail before execution,
without host-tool/library fallback. Private `xkbcomp` and keyboard data are used.
The retained Xvfb does not honor XKB_BINDIR: its unique NUL-terminated `/usr/bin`
compiler-directory string is narrowly relocated to `.` without changing ELF
layout. The wrapper sets its working directory to the private display bin folder
and passes the explicit private `-xkbdir`. This is a display-tool packaging change,
not a game/Wine/protection patch. A mismatching or nonunique string is refused.
GLX is disabled on this CPU-only inner X server, preventing a dependency on host
GPU vendor modules. Core X fonts use the server's built-ins.

`display/dependency-audit.json` records actual private-loader resolution;
`display/provenance.json` records library and original-Xvfb hashes. The game and
paired Wine runtime are not modified by the display bundler. Full portability on
physical Mint remains unverified even when dependency resolution is private.
