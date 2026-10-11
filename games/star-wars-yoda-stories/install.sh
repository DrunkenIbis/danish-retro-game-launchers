#!/usr/bin/env bash
set -Eeuo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$HERE/../.." && pwd)"
GAME_ID=star-wars-yoda-stories
GAME_TITLE='Star Wars: Yoda Stories'
INSTALLER_DOWNLOAD_URL='https://archive.org/download/yoda_20220125/YODA.iso'
INSTALLER_ISO_NAME=YODA.iso
INSTALLER_ISO_ENV_VAR=YODA_ISO
INSTALLER_REQUIRED_IMAGE_PATHS=('Yoda/Yodesk.exe' 'Yoda/yodesk.dta' 'Yoda/Install/setup.exe' 'setup.exe')
source "$REPO_ROOT/scripts/iso-installer.sh"
iso_installer_main "$@"
