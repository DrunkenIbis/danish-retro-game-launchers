# Verificerede fund

- Kilde: https://archive.org/download/yoda_20220125/YODA.iso
- ISO: 510736384 bytes; label YODA.
- SHA256: `864e7e34c277021cd67ed1f1615e5562ba06ec92d9b4c16f0783d6017597b2b2`
- SHA1: `2813a14e4bdf0ef1de1a5bde53d5fda70f69fcfb` (matcher Archive.org-metadata).
- `7z t`: Everything is Ok, 1002 filer og 51 mapper.
- Setup og Yodesk.exe er PE32. Root-setup starter en ældre InstallShield-kæde.
- Runner: `local/runners/lutris-GE-Proton7-43-x86_64/bin/wine`; faktisk version `wine-5.12-15762-ge9a47cbabb9 (Staging)`.
- Isoleret win32-prefix. Runnerens standard-Windows-mode blev bevaret; `cmd /c ver` viste Microsoft Windows 10.0.19043. Ingen tvungen Win98-indstilling.
- Systemets wine32 11.0 Staging hang i første wineboot. Den mislykkede prefix er bevaret privat som `failed-stock-wine11-prefix`; det er ikke en konstateret spilfejl.
- Første setup fra Z:-sti skrev registry/uninstall-log, men ingen spilfiler. Gentaget original setup fra `D:\setup.exe` med korrekt arbejdsmappe kopierede spillet. Brugeren gennemførte begge guider.
- Tidlig installation brugte CD-metadata og en separat, fuldt hentet byte-range med Yoda-filerne, mens den fulde ISO blev hentet. Efter fuld download blev alle 82 spilfiler uden for Install-mappen sammenlignet byte-for-byte med ISO'en: ingen forskelle. Den foreløbige sparse inspect.iso er IKKE en gyldig CD-backup og må ikke bruges som kilde.
- Færdig source-launcher startet fra repoet med den installerede prefix; bruger: **“spillet starter perfekt”**.
- Visuelt set: Luke i skoven, Lightsaber i inventory og normal spilmenu. Automatisk tastaturtest blev ikke udført, da inputgodkendelsen udløb. Bevægelse, lyd, gem/hent og en hel mission er ikke særskilt verificeret.
- Fire launcher-regressionstests bestod: dry-run uden writes, manglende medie før prefix, forkert ISO-checksum samt isoleret launch fra en eksisterende installation med mellemrum i stier.
- `install.sh --existing --no-launch` og `launch.sh prepare` kørt med den færdige originale ISO.
- AppImage er ikke bygget. Ingen spilfiler eller Wine-binærfiler tilføjes til Git.
