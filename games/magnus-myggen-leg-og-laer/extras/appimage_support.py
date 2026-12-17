"""Small packaging-only helpers; canonical launch/patch behavior stays unchanged."""
from pathlib import Path
import hashlib
import os
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

HASH = 'c3d4c7c7e13d2900c7668b6946bc8882fb36ad21f0ce3770e3b4ab6b27290a38'
FONTS = [f'LiberationSans-{style}.ttf'
         for style in ('Regular', 'Bold', 'Italic', 'BoldItalic')]


def prune_obsolete_fonts(directory):
    for family in ('Mono', 'Serif'):
        for style in ('Regular', 'Bold', 'Italic', 'BoldItalic'):
            path = directory / f'Liberation{family}-{style}.ttf'
            if path.is_file() or path.is_symlink():
                path.unlink()


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def preflight(runtime, app, dist, cache, source):
    runtime, app, dist, cache, source = map(lambda p: Path(p).resolve(), (runtime, app, dist, cache, source))
    for other in (runtime, dist, cache, source, Path.home()):
        require(not other.is_relative_to(app) and not app.is_relative_to(other) if other in (runtime, source) else not other.is_relative_to(app),
                f'Unsafe AppDir overlap: {app} / {other}')
    require(len(app.parts) > 3, 'AppDir path is too broad')
    for rel in ('wineprefix32/system.reg', 'wineprefix32/user.reg', 'wineprefix32/drive_c/MM1/MAGNUS.EXE.original', 'cdrom/MAGNUS.EXE'):
        require((runtime / rel).is_file(), f'Missing prepared runtime resource: {rel}')
    require('#arch=win32' in (runtime/'wineprefix32/system.reg').read_text(), 'Seed must be win32 (Win16 support required)')
    exe = runtime/'wineprefix32/drive_c/MM1/MAGNUS.EXE'
    require(hashlib.sha256(exe.read_bytes()).hexdigest() == HASH, 'Unsupported prepared executable')
    from prepare_exe import prepared_baseline
    prepared_baseline((runtime/'wineprefix32/drive_c/MM1/MAGNUS.EXE.original').read_bytes())
    for name in ['MAGNUS0.DXR', 'MAGNUS1.DXR', 'MMSYS.DLL', 'FILEIO.DLL', 'DLLGLUE.DLL', 'MMPRINT.DLL', 'MOVUTILS.DLL'] + [f'MMB{i:02}.DXR' for i in range(1, 12)]:
        require((runtime/'cdrom'/name).is_file(), f'Missing CD resource: {name}')
    for name in ('PIC', 'VIDEO', 'VFW'):
        require((runtime/'cdrom'/name).is_dir(), f'Missing CD directory: {name}')
    for font in FONTS:
        require((runtime/'fonts'/font).is_file(), f'Missing private font: {font}')
    for rel in ('wine/i386-windows/krnl386.exe16', 'wine/i386-windows/winevdm.exe'):
        require((Path('/usr/lib/wine-wow64')/rel).is_file(), f'Missing Win16 runtime: {rel}')
    require(any(Path('/usr/share/wine/nls').glob('*.nls')), 'Missing Wine NLS tables')


def drives(prefix):
    devices = prefix/'dosdevices'
    devices.mkdir(exist_ok=True)
    for p in devices.iterdir():
        require(p.is_symlink() or p.is_file(), f'Unexpected drive directory: {p}')
        p.unlink()
    (devices/'c:').symlink_to('../drive_c')


def font_registry(prefix):
    # Keep the accepted family mapping, but use private C: fonts, not cached
    # Z:\\mnt/runtime or a build user's host font paths.
    prune_obsolete_fonts(prefix/'drive_c/windows/Fonts')
    for reg in prefix.glob('*.reg'):
        text = reg.read_text()
        lines = []
        for line in text.splitlines(keepends=True):
            if 'Liberation' in line and '.ttf' in line and '=' in line:
                match = re.search(r'(Liberation[^\\/" ]+\.ttf)', line)
                require(match is not None, f'Unsupported font registry entry: {line}')
                assert match is not None
                if match[1].startswith(('LiberationMono-', 'LiberationSerif-')):
                    continue
                require(match[1] in FONTS, f'Unsupported font registry entry: {line}')
                line = line.split('=', 1)[0] + '="C:\\\\windows\\\\Fonts\\\\' + match[1] + '"\n'
            lines.append(line)
        reg.write_text(''.join(lines))


def sanitize(game):
    game = Path(game)
    prefix = game/'seed'
    prune_obsolete_fonts(game/'fonts')
    drives(prefix)
    # Do not ship the builder's profile, history, shell folders, caches or saves.
    for rel in ('drive_c/users', 'drive_c/windows/temp'):
        p = prefix/rel
        if p.exists():
            shutil.rmtree(p)
        p.mkdir(parents=True)
    for p in prefix.rglob('*'):
        if p.is_symlink():
            require(p.resolve().is_relative_to(prefix.resolve()), f'External seed link rejected: {p}')
    for font in FONTS:
        target = prefix/'drive_c/windows/Fonts'/font
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(game/'fonts'/font, target)
    font_registry(prefix)
    (game/'cdrom/.windows-label').write_text('MAGNUS_LEGOGLEAR\n')


def state(game, state_dir):
    game, state_dir = Path(game), Path(state_dir)
    prefix = state_dir/'wineprefix32'
    drives(prefix)
    (prefix/'dosdevices/d:').symlink_to(game/'cdrom')
    # Z: is needed by Wine for Unix paths; it is generated, never shipped in seed.
    (prefix/'dosdevices/z:').symlink_to('/')
    font_registry(prefix)
    config = ET.Element('fontconfig')
    # Only the private Liberation collection, not Wine's fallback collection.
    ET.SubElement(config, 'dir').text = str(game/'fonts')
    ET.SubElement(config, 'cachedir').text = str(state_dir/'fontcache')
    ET.ElementTree(config).write(state_dir/'fonts.conf', encoding='utf-8', xml_declaration=True)


def libraries(app):
    app = Path(app).resolve()
    # Shared bundler preserves absolute distro symlinks. Materialize them so
    # neither /etc/alternatives nor host libc gets silently used at runtime.
    for p in list(app.rglob('*')):
        if not p.is_symlink() or p.is_relative_to(app/'game'):
            continue
        target = os.readlink(p)
        if target.startswith('/'):
            source = Path(target)
        else:
            source = p.resolve()
            if not source.is_file():
                # Usr-merged hosts resolve /lib aliases into /usr/lib, while
                # the shared bundler keeps those AppDir directories separate.
                source = (Path('/') / p.relative_to(app)).resolve()
        require(source.is_file(), f'Unresolved bundled link: {p} -> {target}')
        data = source.read_bytes()
        mode = source.stat().st_mode
        p.unlink()
        p.write_bytes(data)
        p.chmod(mode)
    audit = []
    for p in app.rglob('*'):
        if not p.is_file() or p.is_relative_to(app/'game'):
            continue
        with p.open('rb') as stream:
            magic = stream.read(5)
        if magic[:4] != b'\x7fELF':
            continue
        bits = 'lib' if magic[4] == 1 else 'lib64'
        loader = app/bits/('ld-linux.so.2' if bits == 'lib' else 'ld-linux-x86-64.so.2')
        if p == loader or p.name.startswith('ld-') or p.name == 'wine-preloader':
            continue
        libpath = f'{app/bits}:{app/"usr"/bits}:{app/"usr/lib/wine-wow64/wine/i386-unix"}:{app/"usr/lib/pulseaudio"}'
        result = subprocess.run([str(loader), '--library-path', libpath, '--list', str(p)], capture_output=True, text=True)
        require(result.returncode == 0, f'Bundled dependency failure: {p}\n{result.stderr}')
        for dep in re.findall(r'=> (/[^\n]+?)\s+\(0x[0-9a-fA-F]+\)\s*$', result.stdout, re.MULTILINE):
            require(Path(dep).is_relative_to(app), f'Host dependency leak: {p}: {dep}')
        audit.append(str(p.relative_to(app)) + '\n' + result.stdout)
    (app/'dependency-audit.txt').write_text('\n'.join(audit))


if __name__ == '__main__':
    actions = {'preflight': preflight, 'sanitize': sanitize, 'state': state, 'libraries': libraries}
    actions[sys.argv[1]](*sys.argv[2:])
