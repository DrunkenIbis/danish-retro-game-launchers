#!/usr/bin/env python3
"""Restore the original media's MSI2 automation used by ReadIT at startup.

No downloads, licence changes, or program-executable patches. Run after setup
and while the target prefix is stopped. Native overrides are launch-only.
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

SETUP_SHA256 = 'e0c16860711d8b6c84ab23bb9c88697ca66c2d269ac8ea40aa7c180ce71d26b5'
CAB_OFFSET = 2103650
CAB_SIZE = 1640527
DLLS = ('msi.dll', 'msihnd.dll', 'msimsg.dll')


def prepare(setup, prefix, server):
    blob = setup.read_bytes()
    if hashlib.sha256(blob).hexdigest() != SETUP_SHA256:
        raise ValueError('Unrecognized setup.exe; refusing edition-specific CAB offsets')
    cabinet = blob[CAB_OFFSET:CAB_OFFSET + CAB_SIZE]
    if cabinet[:4] != b'MSCF' or struct.unpack_from('<I', cabinet, 8)[0] != CAB_SIZE:
        raise ValueError('Invalid embedded MSI cabinet')
    prefix = prefix.resolve(strict=True)
    system = prefix / 'drive_c/windows/system32'
    if not (prefix / 'system.reg').is_file() or not system.is_dir():
        raise ValueError('An initialized dedicated Wine prefix is required')
    if not system.resolve().is_relative_to(prefix):
        raise ValueError('System directory escapes the private prefix')
    env = dict(os.environ, WINEPREFIX=str(prefix))
    subprocess.run([str(server), '-w'], env=env, check=True, timeout=5)
    with tempfile.TemporaryDirectory(prefix='nst-msi-') as td:
        temp = Path(td)
        cab = temp / 'original.cab'
        cab.write_bytes(cabinet)
        out = temp / 'files'
        subprocess.run(['7z', 'x', '-y', str(cab), f'-o{out}', *DLLS], check=True, stdout=subprocess.DEVNULL)
        for name in DLLS:
            source = out / name
            if not source.read_bytes().startswith(b'MZ'):
                raise ValueError(f'Invalid extracted PE file: {name}')
        for name in DLLS:
            destination = system / name
            if destination.is_symlink():
                raise ValueError(f'Refusing symlink target: {destination}')
        backup = prefix.parent / 'native-msi-originals'
        backup.mkdir(exist_ok=True)
        for name in DLLS:
            destination = system / name
            original = backup / name
            if destination.exists() and not original.exists():
                shutil.copy2(destination, original)
            shutil.copy2(out / name, destination)
            print(f'{name}: {hashlib.sha256(destination.read_bytes()).hexdigest()}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--setup', type=Path, required=True)
    parser.add_argument('--prefix', type=Path, required=True)
    parser.add_argument('--server', type=Path, required=True, help='Paired Wine wineserver absolute path')
    args = parser.parse_args()
    prepare(args.setup, args.prefix, args.server)


if __name__ == '__main__':
    main()
