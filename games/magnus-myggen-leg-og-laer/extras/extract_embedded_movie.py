#!/usr/bin/env python3
"""Experimental MM1 Director movie extraction. Never modifies the input EXE.
Creates a standalone MAGNUS.DIR candidate, not a verified gameplay fix.
"""
import argparse
import hashlib
import struct
from pathlib import Path


def extract(data):
    marker = b'C:\\M&M\\MAGNUS.DIR\0\0\0XFIR'
    if data.count(marker) != 1:
        raise ValueError('Expected exactly one MM1 embedded-movie marker')
    base = data.index(marker) + len(marker) - 4
    u32 = lambda buf, off: struct.unpack_from('<I', buf, off)[0]
    if data[base + 8:base + 12] != b'39VM':
        raise ValueError('Expected MV93 movie')
    end = base + 8 + u32(data, base + 4)
    if end != len(data):
        raise ValueError('Unexpected embedded movie boundary')
    if data[base + 12:base + 16] != b'pami':
        raise ValueError('Missing imap')
    mmap = u32(data, base + 24)
    if not base <= mmap <= end - 32 or data[mmap:mmap + 4] != b'pamm':
        raise ValueError('Invalid mmap pointer')
    header, stride = struct.unpack_from('<HH', data, mmap + 8)
    allocated, used = struct.unpack_from('<II', data, mmap + 12)
    if header != 24 or stride != 20 or used > allocated:
        raise ValueError('Unexpected mmap layout')
    if mmap + 8 + header + allocated * stride > end:
        raise ValueError('Truncated mmap')
    out = bytearray(data[base:end])
    struct.pack_into('<I', out, 24, mmap - base)
    validated = 0
    for i in range(used):
        at = mmap + 8 + header + i * stride
        tag, size, off = struct.unpack_from('<4sII', data, at)
        if tag in (b'eerf', b'knuj') or off == 0:
            continue
        if off < base or off + 8 + size > end or data[off:off + 4] != tag:
            raise ValueError(f'Invalid resource {i}: {tag!r}')
        if u32(data, off + 4) != size:
            # This projector overwrites the final empty THUM size with its
            # PJ93 header pointer. Validate that exact layout before restoring it.
            footer = u32(data, off + 4)
            if (tag != b'MUHT' or size != 0 or off + 8 != end
                    or data[footer:footer + 4] != b'PJ93'):
                raise ValueError(f'Resource size mismatch {i}')
            struct.pack_into('<I', out, off - base + 4, 0)
        struct.pack_into('<I', out, at - base + 8, off - base)
        validated += 1
    # Verify every live rebased pointer against the generated container.
    for i in range(used):
        at = mmap - base + 8 + header + i * stride
        tag, size, off = struct.unpack_from('<4sII', out, at)
        if tag in (b'eerf', b'knuj'):
            continue
        if i != 0 and off == 0:
            continue
        if out[off:off + 4] != tag or off + 8 + size > len(out):
            raise ValueError(f'Rebased resource invalid {i}')
    return bytes(out), {'movie_offset': hex(base), 'entries': used,
                        'validated_live_resources': validated}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('exe', type=Path)
    ap.add_argument('output', type=Path)
    args = ap.parse_args()
    original = args.exe.read_bytes()
    movie, report = extract(original)
    # Exclusive creation: never overwrite game data or existing experiment output.
    with args.output.open('xb') as target:
        target.write(movie)
    print(report)
    print('Source SHA256:', hashlib.sha256(original).hexdigest())
    print('Output SHA256:', hashlib.sha256(movie).hexdigest())
    print('Output:', args.output.resolve(), 'bytes:', len(movie))
    print('Structural validation only; playback remains unverified.')


if __name__ == '__main__':
    main()
