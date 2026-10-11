# Star Wars: Yoda Stories (1997)

Original Windows-udgave fra den angivne YODA.iso. Opskriften bruger samme private source/runtime-layout som resten af repoet.

## Start

```bash
cd /home/test/danish-retro-game-launchers
./games/star-wars-yoda-stories/launch.sh
```

## Første installation

Krav: Bash, Python 3 (tests), `7z`, `curl`, `sha256sum`, `flock`, `timeout` samt Wine-runneren **lutris-GE-Proton7-43-x86_64** med dens parrede wineserver. Runneren findes lokalt under `local/runners/lutris-GE-Proton7-43-x86_64/`; den er ikke inkluderet i Git. En anden installation kan vælges med `YODA_WINE_BIN=/absolut/sti/bin/wine`.

```bash
./games/star-wars-yoda-stories/install.sh --download
# Alternativt med den allerede hentede ISO:
./games/star-wars-yoda-stories/install.sh --existing
```

Installeren downloader/importerer med repoets fælles `scripts/iso-installer.sh`. Launcheren kontrollerer derefter ISO'ens SHA256, udpakker Yoda-spillet og original setup og opretter en separat 32-bit Wine-prefix. Gennemfør original InstallShield-setup med **standardmappen** `C:\Program Files\LucasArts\Yoda`. Fravælg online-registrering og automatisk start ved afslutning; launcheren starter spillet bagefter.

Vigtigt: setup skal køre som `D:\setup.exe` med CD-mappen som arbejdsmappe. Start fra en Linux/Z:-sti registrerede spillet, men kopierede ikke spilfilerne i vores første forsøg.

```bash
./games/star-wars-yoda-stories/install.sh --existing --no-launch  # kun medieimport
./games/star-wars-yoda-stories/launch.sh prepare                 # checksum + udpakning
./games/star-wars-yoda-stories/launch.sh setup                   # original installationsguide
./games/star-wars-yoda-stories/launch.sh dry-run                 # stier, ingen ændringer
python games/star-wars-yoda-stories/test_launch.py
```

## Private filer

- ISO: `local/sources/star-wars-yoda-stories/YODA.iso`
- Prefix og gemte spil: `local/runtime/star-wars-yoda-stories/wineprefix32/`
- Spil: `wineprefix32/drive_c/Program Files/LucasArts/Yoda/`
- Logfiler: `local/runtime/star-wars-yoda-stories/logs/`

`RETRO_GAME_SOURCE_DIR` og `RETRO_GAME_RUNTIME_DIR` ændrer basemapperne. `YODA_ISO` og `YODA_RUNTIME_DIR` angiver konkrete stier. En installeret launcher genudpakker ikke CD'en og kræver ikke ISO-filen ved normal start. D:-mappingen bevares dog; fuld CD-uafhængighed er ikke særskilt verificeret.

## Verifikation

- Downloadens SHA1 matcher Archive.org-metadata; `7z t` godkender ISO'en.
- Original installation fuldført efter korrekt D:-mapping.
- Alle 82 originale spilfiler uden for `Yoda/Install` er byte-identiske med den færdige ISO.
- Spillet viser Luke i skoven og inventory på Linux; brugeren bekræfter: **“spillet starter perfekt”** fra den færdige launcher.
- Bevægelse, lyd, gem/hent og en fuld mission afventer brugerbekræftelse. Ingen påstand om fuldt verificeret gameplay.
- Privat CD-fri AppImage er bygget med bundlet Wine; frisk start visuelt verificeret. Se [APPIMAGE.md](APPIMAGE.md) for fil, checksum og resterende tests.

Se [notes.md](notes.md) for runner, hashes og begrænsninger.
