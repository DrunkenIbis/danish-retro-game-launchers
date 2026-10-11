# CD-fri variant

Start: `./games/star-wars-yoda-stories/launch_cd_free.sh`.

Privat kopi: `local/runtime/star-wars-yoda-stories-cd-free/wineprefix32`.
Den blev kopieret fra den stoppede, brugerbekræftede originalinstallation. Originalen og dens gemte spil bevares. Efter kopiering er gemte spil i de to varianter uafhængige.

Kopien har kun C: i dosdevices: ingen D:, Z:, ISO eller ekstern CD-mappe. Mappingerne blev kontrolleret igen efter start. Yodesk.exe er uændret og identisk med originalen, SHA256 `4d9876339d494cab141c3f4178f37a2725d178e41c7785887c84d021a8e695e7`.

Den første CD-frie test blev startet og derefter lukket af brugeren før agentens visuelle capture. Der foreligger ikke særskilt gameplaybekræftelse for denne variant endnu. Brugeren har bedt om at fortsætte med AppImage fra denne kopi; pakke-test følger separat.

## Genskab kopien

Luk spillet. Vent med runnerens parrede wineserver (`WINEPREFIX=<original-prefix> timeout 10 <runner>/bin/wineserver -w`). Kopiér hele den stoppede prefix med `cp -a` til en **ny** runtime-mappe, ikke oven i eksisterende saves. Fjern i kopiens `dosdevices` alle drevlinks undtagen `c: -> ../drive_c`, inklusive Z: og eventuelle rå enhedslinks. Brug aldrig original-prefixen som destination. Launcheren kræver en færdig installation og starter ikke setup.
