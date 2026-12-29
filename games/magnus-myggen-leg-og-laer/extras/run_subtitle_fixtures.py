#!/usr/bin/env python3
"""Run self-allocated GDI fixtures with an exact AppImage in a private Xvfb.
No game process, debugger, process maps or host Wine. Output must be new.
"""
import argparse
import json
import os
from pathlib import Path
import select
import shutil
import struct
import subprocess
import sys
from subtitle_build import sha, require_new, save, DESTS, MODULES, BASE_SHA


def stop(p):
    if p is not None and p.poll() is None:
        p.terminate()
        try:
            p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait(timeout=10)


def inner():
    app, out = Path('/tmp/app'), Path('/tmp/work')
    bound = {n: sha(app/rel) for n, rel in DESTS.items()}
    expected = json.loads((out/'request.json').read_text())
    if expected['image_sha256'] != BASE_SHA and bound != MODULES:
        raise ValueError('Packaged module pair mismatch')
    save(out/'bound-modules.json', bound)
    prefix = out/'prefix'
    server = None
    env = None
    result = {}
    def field(b):
        return struct.pack('!H', len(b)) + b
    auth = out/'Xauthority'
    auth.write_bytes(struct.pack('!H', 65535) + field(b'') + field(b'') +
                     field(b'MIT-MAGIC-COOKIE-1') + field(os.urandom(16)))
    auth.chmod(0o600)
    r, w = os.pipe()
    try:
        with (out/'xvfb.log').open('w') as log:
            server = subprocess.Popen([str(app/'usr/bin/mm1-Xvfb'), '-displayfd', str(w),
                '-screen', '0', '640x480x24', '-nolisten', 'tcp', '-noreset', '-auth', str(auth)],
                pass_fds=(w,), stdout=log, stderr=log)
        os.close(w)
        if not select.select([r], [], [], 15)[0]:
            raise RuntimeError('X readiness timeout')
        num = os.read(r, 64).decode().strip()
        if not num.isdigit():
            raise ValueError('Invalid display number')
        env = dict(os.environ, DISPLAY=':'+num, XAUTHORITY=str(auth), WINEPREFIX=str(prefix),
                   WINEARCH='win32', WINEDEBUG='-all', WINEDLLOVERRIDES='mscoree,mshtml=')
        for kind in ('orientation', 'public'):
            shutil.copyfile(out/(kind+'.exe'), prefix/'drive_c/FIXTURE.EXE')
            with (out/(kind+'.log')).open('w') as log:
                code = subprocess.run([str(app/'usr/bin/wine32'), 'C:\\FIXTURE.EXE'],
                    env=env, stdout=log, stderr=log, timeout=100).returncode
            report = prefix/'drive_c/TEXTRESULT.TXT'
            if not report.is_file():
                raise RuntimeError('Fixture produced no report')
            shutil.copyfile(report, out/(kind+'.txt'))
            result[kind] = code
    finally:
        if env:
            for arg in ('-k', '-w'):
                subprocess.run([str(app/'usr/bin/wineserver'), arg], env=env,
                               timeout=15, capture_output=True)
        stop(server)
        os.close(r)
        save(out/'result.json', result)
    return int(any(result.values()))


def outer(a):
    require_new(a.output)
    image, seed, out = (p.resolve() for p in (a.image, a.seed, a.output))
    if sha(image) != a.sha256:
        raise ValueError('Image hash mismatch')
    if not (seed/'system.reg').is_file():
        raise ValueError('Prepared disposable prefix seed required')
    out.mkdir()
    save(out/'request.json', {'image': str(image), 'image_sha256': a.sha256})
    subprocess.run(['cp', '-a', '--reflink=always', str(seed), str(out/'prefix')], check=True)
    here = Path(__file__).resolve().parent
    for kind in ('orientation', 'public'):
        subprocess.run(['i686-w64-mingw32-gcc', '-O2', str(here/('test_subtitle_'+kind+'.c')),
                        '-lgdi32', '-luser32', '-o', str(out/(kind+'.exe'))], check=True)
    mountproc = None
    try:
        with (out/'mount.log').open('w') as log:
            mountproc = subprocess.Popen([str(image), '--appimage-mount'],
                stdout=subprocess.PIPE, stderr=log, text=True)
        if not select.select([mountproc.stdout], [], [], 20)[0]:
            raise RuntimeError('Mount timeout')
        mount = Path(mountproc.stdout.readline().strip())
        if not mount.is_absolute() or not (mount/'AppRun').is_file():
            raise ValueError('Invalid mount')
        cmd = ['bwrap', '--unshare-all', '--die-with-parent', '--new-session',
               '--ro-bind', '/', '/', '--tmpfs', '/tmp', '--dir', '/tmp/.X11-unix',
               '--ro-bind', str(mount), '/tmp/app', '--bind', str(out), '/tmp/work',
               '--proc', '/proc', '--dev', '/dev', '--clearenv', '--setenv', 'PATH', '/usr/bin:/bin',
               '--setenv', 'HOME', '/tmp/work', '--setenv', 'TMPDIR', '/tmp', '--setenv', 'LANG',
               'C.UTF-8', '--chdir', '/tmp/work', '/usr/bin/python3', str(Path(__file__).resolve()), '--inner']
        with (out/'sandbox.log').open('w') as log:
            code = subprocess.run(cmd, stdout=log, stderr=log, timeout=260).returncode
        return code
    finally:
        stop(mountproc)
        save(out/'receipt.json', {'image_sha256_after': sha(image), 'mount_reaped': mountproc is None or mountproc.poll() is not None})

if __name__ == '__main__':
    if sys.argv[1:] == ['--inner']:
        sys.exit(inner())
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('image', 'seed', 'output'):
        p.add_argument('--'+name, type=Path, required=True)
    p.add_argument('--sha256', required=True)
    sys.exit(outer(p.parse_args()))
