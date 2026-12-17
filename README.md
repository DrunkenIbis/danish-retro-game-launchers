# Retro Game Launchers

Compatibility recipes for running old Windows, DOS, and Windows 3.x games on Linux using Wine, DOSBox-Staging and Lutris.

This repository is intended to contain only recipes:

- launch wrappers
- Lutris installer/config files
- DOSBox configs
- install and troubleshooting notes
- small compatibility helper scripts
- metadata/checksums/reference links

This repository must not contain game files, CD/DVD images, cracks, serials, no-CD patches, Wine prefixes, extracted discs, installed game directories, or large runtime/build artifacts.

## Layout

```text
games/<game-id>/
  README.md
  recipe.yml
  launch.sh              # when a canonical launcher is known
  lutris.yml             # when a canonical Lutris recipe is known
  notes.md
  extras/                # original/alternate configs or helpers

templates/
  wine-iso/
  dosbox/
  windows-3x-dosbox/

docs/
  setup.md
  legal.md
  lutris.md
  wine.md
  dosbox.md
  troubleshooting.md
```

## Local private files

Put your own legally obtained game files outside Git. Recommended:

```text
~/retro-game-files/<game-id>/
~/retro-game-runtime/<game-id>/
```

Or, for local work inside this checkout, use ignored folders:

```text
local/sources/<game-id>/
local/runtime/<game-id>/
local/logs/<game-id>/
```

Most wrappers should support:

```sh
RETRO_GAME_SOURCE_DIR=~/retro-game-files RETRO_GAME_RUNTIME_DIR=~/retro-game-runtime ./games/<game-id>/launch.sh
```

## Current migrated recipes

Legend: ✅ = script exists in the recipe and is the current working/migrated path; — = not added yet.

| Game | Installer script | Launch script | AppImage script |
|---|---:|---:|---:|
| Atomic Bomberman (1997) | ✅ | ✅ main menu verified | ✅ main menu verified |
| Battle Beast | — | ✅ | — |
| [Battlefield 1942 — WWII Anthology](games/battlefield-1942/) | ⚠️ original installation documented; scripted end-to-end rebuild pending | ✅ 1.61b + SiMPLE, diskfri gameplay brugerbekræftet | ✅ privat AppImage, frisk/genbrugt tilstand gameplay-bekræftet; bundlet Wine og oprydning verificeret |
| [Battlefield 1942: The Road to Rome](games/battlefield-1942/ROAD-TO-ROME.md) | ✅ original CD 3 installer i separat kopi; kræver installeret grundspil | ✅ separat diskfri SiMPLE-launcher, gameplay brugerbekræftet | ✅ egen privat AppImage; frisk/genbrugt gameplay bekræftet, bundlet Wine og oprydning verificeret |
| [Battlefield 1942: Secret Weapons of WWII](games/battlefield-1942/SECRET-WEAPONS.md) | ✅ original CD 4 installer i separat kopi; kræver installeret grundspil | ✅ separat diskfri SiMPLE-launcher, gameplay brugerbekræftet | ✅ egen privat AppImage; frisk/genbrugt gameplay bekræftet, bundlet Wine og oprydning verificeret |
| [Battlefield Vietnam](games/battlefield-vietnam/) | ✅ original Windows setup, three CDs; officiel 1.21 + separat SiMPLE | ✅ original-CD v1.0/1.21 og diskfri SiMPLE-gameplay brugerbekræftet | ✅ privat AppImage: frisk/genbrugt tilstand, gameplay/lyd/menu-exit bekræftet på testværten |
| [Bud Tucker in Double Trouble](games/bud-tucker-in-double-trouble/) | ✅ original DOS CD-installation | ✅ brugerbekræftet gameplay/lyd fra lokale filer uden CD/image | ✅ bundlet DOSBox; friske og eksisterende brugerdata gameplay-bekræftet; normal afslutning |
| Den Lyserøde Panter: Hokus Pokus Panter | ✅ | ⚠️ Visible Wine game scene; manual playthrough not verified | ✅ |
| Det Magiske Jordbær | ✅ | ✅ | ✅ |
| [FlipOut!](games/FlipOut/) | ✅ original CD-autorun | ✅ brugerbekræftet gameplay/styring fra lokale originalfiler; ingen CD, monteret ISO eller CDEmu nødvendig | — ikke bygget/testet |
| Galactic Warrior Rats | ✅ | ✅ hangar/shop verified; user visually confirmed expected working state | — |
| Gold and Glory: The Road to El Dorado | ✅ | ✅ user-confirmed working in a centered 640×480 Wine-GE desktop; original ISO CD mapping retained | ✅ AppImage smoke-tested with bundled Wine-GE |
| Global Operations | ✅ | ⚠️ blocked by SafeDisc/SecDrv before gameplay | — |
| Gys på Regneslottet | ✅ | ✅ user-confirmed working; CPU/audio-stutter fix | ✅ bundled DOSBox; launch verified and user-confirmed |
| Harald Hårdtand: Kampen om de rene tænder | ✅ | ✅ first-level movement/shooting verified; user-confirmed working | ✅ bundled DOSBox; gameplay verified; fresh/default-state tests exited normally (0) |
| [Kaptajn Kaper — 1.5 / Version 1 Release 5 (DOS)](games/kaptajn-kaper-2/) | ✅ download + checksum | ✅ brugerbekræftet | ✅ bundlet DOSBox; pakke/metadata kontrolleret, gameplay ikke gentestet efter brugerens ønske |
| [Kaptajn Kaper — 1.3 / Version 1 Release 3 (GitHub-kilde)](games/kaptajn-kaper-source/) | ✅ Git + BASIC-datageneratorer | ✅ inputrettelse; bevægelse, F1 og kamplyd brugerbekræftet; Esc ikke testet | ✅ genbygget med rettelsen; hashes/metadata/version kontrolleret; ingen gentaget gameplay-test efter ønske |
| Magnus & Myggen: Den Store Skattejagt | ✅ | ⚠️ Centered Wine desktop; gameplay not screenshot-verified | — |
| [Magnus & Myggen: Leg og Lær](games/magnus-myggen-leg-og-laer/) | ✅ frisk installation fra egen ISO og efterfølgende launch verificeret | ⚠️ **Experimental**: ABC A/a, Æ/æ og retur/udendørs verificeret med Sans-only; farvebånd ved første besøg forsvandt efter naboscene og retur; lyd, gem/hent og normal afslutning ikke verificeret | ⚠️ privat Sans-only AppImage bygget; frisk state, ABC-retur og udendørs verificeret via fast FUSE-mount i sandbox; almindelig dobbeltklik-start og portabilitet ikke verificeret; pakkekode stadig lokal |
| Magnus & Myggen: Midnatsmysteriet | — original download setup completed manually | ✅ 800×600 window verified; five launcher tests pass | ✅ Download-based; bundled Wine/CD data; user-confirmed gameplay; first isolated test exited 0; portability/repeat-start checks pending |
| Magnus & Myggen: Mysteriet om det talende solur | ✅ original setup completed | ✅ user-confirmed working; clean launcher exit | ✅ bundled Wine/menu verified; full AppImage gameplay not yet confirmed |
| Magnus & Myggen: Quizkampen (Q112DK / download Q122DK) | ✅ original setup fra CD og download-ISO | ✅ begge udgaver brugerbekræftet; Wine-GE 800×600 og CDEmu | ✅ Q112DK-AppImage brugerbekræftet med bundlet Wine/ISO; Q122DK endnu ikke pakket; host CDEmu/VHBA kræves; [detaljer](games/magnus-myggen-quizkampen-superstarter/Q112DK_APPIMAGE.md) |
| Magnus & Myggen: Skumlesens Hævn | ✅ Original installation fra CD og verificeret download | ✅ Brugerbekræftet uden fysisk CD | ✅ Bundled Wine-GE; download-baseret pakke brugerbekræftet med ekstern ISO/installation skjult; normal afslutning |
| [Magnus & Myggen: Skumlesens Skygge](games/magnus-myggen-skumlesens-skygge/) | ⚠️ original CD-installation udført; automatisk geninstallation mangler | ✅ samlet `launch.sh` uden Lutris; original-CD, gameplay/mus/lyd og genvej brugerbekræftet; lokal privat Wine-runner | — ikke bygget/testet |
| Overboard! / Shipwreckers! | ✅ original CD installation | ✅ user-approved gameplay and windowed 16-bit intro/scaling fix; see [display notes](games/overboard/DISPLAY-FIX.md) | ✅ rebuilt with bundled Wine-GE/Xephyr; scaled intro visually verified; normal exit (0); host Gamescope and CDEmu/VHBA required |
| Peddersen og Findus i værkstedet | ✅ | ✅ gameplay verified | ✅ AppImage smoke-tested |
| Den Lyserøde Panter: På hemmelig mission i udlandet / Passport to Peril | ✅ | ✅ | — |
| Pyrus | — | ✅ | — |
| Uden at prale, det er Harry | ✅ | ✅ | ✅ |
| Yo! Joe! Beat the Ghosts | — | ✅ | — |

