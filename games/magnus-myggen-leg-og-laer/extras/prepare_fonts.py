#!/usr/bin/env python3
"""Give this old Director player a small Latin font collection, before Wineboot.
Only copies system-installed fonts; does not change host Fontconfig or registry.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET


def prepare(runtime):
    runtime = Path(runtime).resolve()
    fonts = runtime / 'fonts'
    fonts.mkdir(parents=True, exist_ok=True)
    files = set()
    # The combined three-family collection crashes on Director's ABC return.
    # Each family passed alone; use Sans only to keep the collection bounded.
    for family in ('Liberation Sans',):
        for style in ('Regular', 'Bold', 'Italic', 'Bold Italic'):
            match = subprocess.check_output(
                ['fc-match', '--format=%{family}\n%{file}\n', family + ':style=' + style],
                text=True).splitlines()
            if len(match) != 2 or family not in match[0].split(','):
                raise RuntimeError('Install Liberation fonts (fonts-liberation / liberation-fonts), or set MM1_FONT_SCOPE=0')
            src = Path(match[1])
            if not src.is_file():
                raise RuntimeError('Font file not found: ' + str(src))
            files.add(src)
    for old_family in ('Mono', 'Serif'):
        for old_style in ('Regular', 'Bold', 'Italic', 'BoldItalic'):
            obsolete = fonts / f'Liberation{old_family}-{old_style}.ttf'
            if obsolete.is_file() or obsolete.is_symlink():
                obsolete.unlink()
    for src in sorted(files):
        target = fonts / src.name
        if not target.exists() or target.read_bytes() != src.read_bytes():
            shutil.copyfile(src, target)
    config = ET.Element('fontconfig')
    ET.SubElement(config, 'dir').text = str(fonts)
    ET.SubElement(config, 'cachedir').text = str(runtime / 'fontcache')
    target = runtime / 'fonts.conf'
    ET.ElementTree(config).write(target, encoding='utf-8', xml_declaration=True)
    return target


if __name__ == '__main__':
    try:
        print(prepare(sys.argv[1]))
    except (OSError, RuntimeError, subprocess.SubprocessError) as exc:
        raise SystemExit('Font preparation failed: ' + str(exc))
