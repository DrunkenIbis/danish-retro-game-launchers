"""Experimental, revision-locked MM1 counter-store patch. Never run the game.

Only this known NE/OPTLOADER revision is supported. No hash override exists.
The decoded image is pre-relocation, not the captured relocated runtime image.
"""
import argparse
import json
import os
import sys
from pathlib import Path
import hashlib
import struct
from collections import Counter
from optload_codec import Decoder

SOURCE_SHA256 = '65ce3dcc0b251f1ffc4f17b6ba8ee121fb32c8a970ed3a3b58778a67df057bb0'
OUTPUT_SHA256 = 'c3d4c7c7e13d2900c7668b6946bc8882fb36ad21f0ce3770e3b4ab6b27290a38'
DECODED_SHA256 = 'bc91dd50f8fac80eeefa95142e1b8fdff03361a4a2636f25132fe9ee639c812e'
FILE_OFFSET = 0x30d5d
SITE = 0x1277
ORIGINAL = bytes.fromhex('a3 22 0f')
REPLACEMENT = b'\x90' * 3

class PatchError(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise PatchError(message)

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def decode_segment(data):
    """Structural checks independent of whole-file identity for defense in depth."""
    require(len(data) >= 0x310c9, 'truncated executable')
    require(data[:2] == b'MZ', 'not MZ')
    ne = struct.unpack_from('<I', data, 0x3c)[0]
    require(ne == 0xb0 and data[ne:ne+2] == b'NE', 'wrong NE mapping')
    table = struct.unpack_from('<H', data, ne+0x22)[0]
    align = struct.unpack_from('<H', data, ne+0x32)[0]
    require(table == 0x40 and align == 5, 'wrong segment table mapping')
    entry = struct.unpack_from('<4H', data, ne+table+61*8)
    require(entry == (6156, 3913, 7192, 5837), 'wrong segment62 entry')
    base = entry[0] << align
    require(base == 0x30180, 'wrong segment62 disk base')
    require(struct.unpack_from('<H', data, base)[0] == 29, 'wrong relocation count')
    try:
        decoded, consumed, origins = Decoder(data[base+2:base+entry[1]]).run()
    except (ValueError, IndexError) as exc:
        raise PatchError(f'decoder rejected stream: {exc}') from exc
    require(len(decoded) == 5836 and consumed == 3786, 'wrong decoded extent')
    require(len(origins) == len(decoded), 'wrong origin extent')
    return decoded, consumed, origins

def validate_mapping(data, decoded, origins):
    require(decoded[SITE:SITE+3] == ORIGINAL, 'wrong decoded instruction bytes')
    require(data[FILE_OFFSET:FILE_OFFSET+3] == ORIGINAL, 'wrong compressed literal bytes')
    selected = origins[SITE:SITE+3]
    require(selected == [3035, 3036, 3037], 'wrong literal origin mapping')
    counts = Counter(origins)
    require(all(counts[o] == 1 for o in selected), 'literal origin is not unique')
    require([0x30180+2+o for o in selected] == list(range(FILE_OFFSET, FILE_OFFSET+3)),
            'wrong mapped file offsets')

def patch_bytes(data):
    require(sha256(data) == SOURCE_SHA256, 'source SHA-256 mismatch (no override)')
    decoded, consumed, origins = decode_segment(data)
    validate_mapping(data, decoded, origins)
    require(sha256(decoded) == DECODED_SHA256, 'baseline decoded SHA-256 mismatch')
    patched = data[:FILE_OFFSET] + REPLACEMENT + data[FILE_OFFSET+3:]
    after, after_consumed, after_origins = decode_segment(patched)
    expected = decoded[:SITE] + REPLACEMENT + decoded[SITE+3:]
    require(after == expected, 'unrelated decoded bytes changed')
    require(after_origins == origins and after_consumed == consumed, 'decoder topology changed')
    require(len(patched) == len(data) and patched[:FILE_OFFSET] == data[:FILE_OFFSET]
            and patched[FILE_OFFSET+3:] == data[FILE_OFFSET+3:], 'unrelated file bytes changed')
    require(sha256(patched) == OUTPUT_SHA256, 'output SHA-256 mismatch')
    return patched, {
        'experimental': True, 'game_fixed': False,
        'source_sha256': sha256(data), 'output_sha256': sha256(patched),
        'decoded_before_sha256': sha256(decoded), 'decoded_after_sha256': sha256(after),
        'file_changed_offsets': list(range(FILE_OFFSET, FILE_OFFSET+3)),
        'decoded_changed_offsets': list(range(SITE, SITE+3)),
        'original_hex': ORIGINAL.hex(), 'replacement_hex': REPLACEMENT.hex(),
        'decoded_size': len(decoded), 'minimum_allocation': 5837,
        'compressed_consumed': consumed, 'literal_origins': origins[SITE:SITE+3],
    }

def patch_file(source, destination):
    """Validate before creating; exclusive creation rejects even dangling symlinks.

    On I/O failure an incomplete NEW output may remain; never reuse it. This is
    not a transaction against hostile concurrent directory replacement.
    """
    source, destination = Path(source), Path(destination)
    require(source.resolve() != destination.resolve(), 'refusing source overwrite')
    require(not os.path.lexists(destination), 'refusing existing destination')
    original = source.read_bytes()
    patched, report = patch_bytes(original)
    with destination.open('xb') as stream:
        stream.write(patched)
        stream.flush()
        os.fsync(stream.fileno())
    require(destination.read_bytes() == patched, 'output readback mismatch')
    require(source.read_bytes() == original, 'source changed during operation')
    return report

def main(argv=None):
    parser = argparse.ArgumentParser(description='EXPERIMENTAL MM1 allocation-counter patch; not a game fix')
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path, help='new path only; never overwritten')
    args = parser.parse_args(argv)
    try:
        report = patch_file(args.source, args.output)
    except (OSError, PatchError) as exc:
        print(f'refused: {exc}', file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())