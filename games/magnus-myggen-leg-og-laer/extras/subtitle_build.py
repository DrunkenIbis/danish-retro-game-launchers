#!/usr/bin/env python3
"""Pinned MM1 Wine P8 pair: source overlay rebuild and no-copy AppImage packaging.

This intentionally accepts only the retained experimental Wine 11.21 component
configuration and known pair. It is not a general Wine builder or host fallback.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import select
import shutil
import subprocess

HERE = Path(__file__).resolve().parent
BASE_SHA = 'e8a63ba8c13cbf7731cae0732050f4c346a87b8e81162289fddc108b9b2c255c'
RECIPE = Path('recipe/games/magnus-myggen-leg-og-laer/extras')
SOURCES = {
    'dlls/gdi.exe16/gdi.c': 'bee06fe637f2f2e820b33577d05dd12e5d33c8535e24d50f1832fb1595597ad8',
    'dlls/win32u/dib.c': '011f694541e16e70855523af1a73f98d4283a09ba10787db8349d2b1b242ad8c',
    'include/ntgdi.h': '5cfeb7cef5048fa4d4379124a728280d8c43b9a5aa7b4c4fceba58def3ba6280',
}
PATCHED = dict(zip(SOURCES, (
    'cf0f916499d77cded477ac2620310babe95a59e65ae96cf1266e2bde9abb084f',
    '3db531365fa7daf668714375bb7b46c7ef62811a5da4c7696524a58b42d9d933',
    '410fb90b1f608d28930412c74d12bda9b12b1f9ada9125f16fd868b37a17580b',
)))
MODULES = {
    'gdi.exe16': 'c8b968f460976a5a401d26f01c97efc57806fe37272c5e2a9a5c649c315b03c6',
    'win32u.so': '495cd7331f4ffb15f9abdcf3f7021fcf953eb23b4ae29d190ae0af02726b25fd',
}
TARGETS = {'gdi.exe16': 'dlls/gdi.exe16/i386-windows/gdi.exe16',
           'win32u.so': 'dlls/win32u/win32u.so'}
DESTS = {'gdi.exe16': 'usr/lib/wine-wow64/wine/i386-windows/gdi.exe16',
         'win32u.so': 'usr/lib/wine-wow64/wine/i386-unix/win32u.so'}
FILES = ('subtitle_build.py', 'wine-11.21-bottom-up-p8.patch',
         'test_subtitle_package.py', 'test_subtitle_orientation.c',
         'test_subtitle_public.c', 'run_subtitle_fixtures.py', 'SUBTITLE-FIX.md')


def sha(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def verify_hashes(root, expected):
    for name, digest in expected.items():
        if sha(root/name) != digest:
            raise ValueError('Hash mismatch: ' + str(root/name))
    return dict(expected)


def verify_pair(root):
    return verify_hashes(root, MODULES)


def verify_sources(root):
    return verify_hashes(root, SOURCES)


def require_new(path):
    if os.path.lexists(path):
        raise ValueError('Refusing existing output/work: ' + str(path))


def require_disjoint(paths):
    paths = [p.resolve() for p in paths]
    for i, a in enumerate(paths):
        for b in paths[i+1:]:
            if a == b or a.is_relative_to(b) or b.is_relative_to(a):
                raise ValueError('Overlapping paths: ' + str(a) + ', ' + str(b))


def save(path, data):
    path.write_text(json.dumps(data, indent=2) + '\n')


def rebuild(a):
    require_new(a.work)
    source, build, work = (p.resolve() for p in (a.source, a.build, a.work))
    require_disjoint([source, build, work])
    verify_sources(source)
    if not (build/'Makefile').is_file():
        raise ValueError('Retained configured Wine build required')
    work.mkdir()
    stage = work/'source'
    for rel in SOURCES:
        dest = stage/rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source/rel, dest)
    patch = HERE/'wine-11.21-bottom-up-p8.patch'
    subprocess.run(['patch', '--batch', '--forward', '--fuzz=0', '-p1', '-i', str(patch)],
                   cwd=stage, check=True)
    verify_hashes(stage, PATCHED)
    # Refuse a full-copy fallback. The original build/source are never writable.
    subprocess.run(['cp', '-a', '--reflink=always', str(build), str(work/'build')], check=True)
    cmd = ['bwrap', '--die-with-parent', '--unshare-net', '--ro-bind', '/', '/',
           '--bind', str(work/'build'), str(build)]
    for rel in SOURCES:
        cmd += ['--ro-bind', str(stage/rel), str(source/rel)]
    cmd += ['--tmpfs', '/tmp', '--dev', '/dev', '--proc', '/proc', '--clearenv',
            '--setenv', 'PATH', '/usr/bin:/bin', '--setenv', 'HOME', str(work),
            '--setenv', 'TMPDIR', '/tmp', '--setenv', 'LANG', 'C.UTF-8',
            '--setenv', 'SOURCE_DATE_EPOCH', '1798403817',
            '--chdir', str(build), 'make', '-j2', *TARGETS.values()]
    with (work/'build.log').open('w') as log:
        subprocess.run(cmd, stdout=log, stderr=log, timeout=600, check=True)
    for name, rel in TARGETS.items():
        shutil.copyfile(work/'build'/rel, work/name)
    verify_pair(work)
    verify_sources(source)
    save(work/'build-receipt.json', {
        'sources_before_and_after': SOURCES, 'patched_sources': PATCHED,
        'patch_sha256': sha(patch), 'modules': MODULES,
        'makefile_sha256': sha(build/'Makefile'),
        'config_status_sha256': sha(build/'config.status'),
        'source': str(source), 'configured_build': str(build),
        'experimental_reduced_component_build': True,
    })
    print(work)


def package(a):
    require_new(a.work)
    require_new(a.output)
    image, modules, work, output, tool = (
        p.resolve() for p in (a.image, a.modules, a.work, a.output, a.tool))
    require_disjoint([image, modules, work, output, tool])
    if sha(image) != BASE_SHA:
        raise ValueError('Wrong baseline image')
    verify_pair(modules)
    receipt = json.loads((modules/'build-receipt.json').read_text())
    if (receipt['modules'] != MODULES or receipt['patched_sources'] != PATCHED
            or receipt['sources_before_and_after'] != SOURCES
            or receipt['patch_sha256'] != sha(HERE/'wine-11.21-bottom-up-p8.patch')):
        raise ValueError('Component provenance mismatch')
    if not tool.is_file() or not os.access(tool, os.X_OK):
        raise ValueError('Extracted appimagetool required')
    if work.parent.stat().st_dev != output.parent.stat().st_dev:
        raise ValueError('Work and output must share filesystem')
    if shutil.disk_usage(work.parent).free < max(image.stat().st_size*2, 1024**3):
        raise ValueError('Insufficient free space; no automatic cleanup')
    work.mkdir()
    mountproc = None
    try:
        with (work/'mount.log').open('w') as log:
            mountproc = subprocess.Popen([str(image), '--appimage-mount'],
                stdout=subprocess.PIPE, stderr=log, text=True)
        if not select.select([mountproc.stdout], [], [], 20)[0]:
            raise RuntimeError('Mount timeout')
        base = Path(mountproc.stdout.readline().strip())
        if not base.is_absolute() or not (base/'AppRun').is_file():
            raise ValueError('Invalid owned image mount')
        if not (base/RECIPE/'CLOSE-FIX-BUILD.json').is_file():
            raise ValueError('Close-fix baseline required')
        if int((base/'usr/share/wine/wine.inf').stat().st_mtime) != int(
                (base/'game/seed/.update-timestamp').read_text()):
            raise ValueError('Wine seed timestamp drift')
        stage = work/'extras'
        shutil.copytree(base/RECIPE, stage)
        for name in FILES:
            shutil.copyfile(HERE/name, stage/name)
        # Freeze both verified modules in the owned staging area before packaging.
        for name in MODULES:
            shutil.copyfile(modules/name, work/name)
        verify_pair(work)
        manifest = {'baseline_image_sha256': BASE_SHA, 'modules': MODULES,
                    'patched_sources': PATCHED, 'experimental': True,
                    'source_sha256': {n: sha(stage/n) for n in FILES},
                    'component_receipt': receipt,
                    'unchanged_game_exe_sha256': sha(base/'game/seed/drive_c/MM1/MAGNUS.EXE'),
                    'policy': 'private bottom-up P8 only; public P8 top-down; paired modules'}
        save(stage/'SUBTITLE-FIX-BUILD.json', manifest)
        staged_output = work/'subtitle.AppImage'
        cmd = ['bwrap', '--die-with-parent', '--unshare-net', '--ro-bind', '/', '/',
               '--bind', str(work), str(work), '--ro-bind', str(stage), str(base/RECIPE)]
        for name, rel in DESTS.items():
            # Refuse symlink redirection outside the mounted image.
            if (base/rel).is_symlink() or not (base/rel).is_file():
                raise ValueError('Expected regular bundled module: ' + rel)
            cmd += ['--ro-bind', str(work/name), str(base/rel)]
        cmd += ['--', str(tool), str(base), str(staged_output)]
        env = dict(os.environ, ARCH='x86_64', TMPDIR=str(work), PYTHONDONTWRITEBYTECODE='1')
        with (work/'package.log').open('w') as log:
            subprocess.run(cmd, env=env, stdout=log, stderr=log, timeout=600, check=True)
        if sha(image) != BASE_SHA:
            raise ValueError('Baseline changed')
        staged_output.chmod(0o755)
        # Same-filesystem, no-overwrite publication; retained work link is intentional.
        os.link(staged_output, output)
        result = {'output': str(output), 'sha256': sha(output), 'size': output.stat().st_size}
        save(work/'package-receipt.json', result)
        print(json.dumps(result, indent=2))
    finally:
        if mountproc is not None:
            mountproc.terminate()
            try:
                mountproc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                mountproc.kill()
                mountproc.wait(timeout=10)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='operation', required=True)
    b = sub.add_parser('rebuild')
    for name in ('source', 'build', 'work'):
        b.add_argument('--'+name, type=Path, required=True)
    p = sub.add_parser('package')
    for name in ('image', 'modules', 'work', 'output', 'tool'):
        p.add_argument('--'+name, type=Path, required=True)
    a = parser.parse_args()
    (rebuild if a.operation == 'rebuild' else package)(a)

if __name__ == '__main__':
    main()
