"""Prepare only a private installed MM1 executable; fail closed by revision."""
import os
from pathlib import Path
import struct
import sys
import tempfile
from experimental_patch import OUTPUT_SHA256 as LEGACY_OUTPUT_SHA256, SOURCE_SHA256, PatchError, patch_bytes, require, sha256
from scene_transition_edit import OUTPUT_SHA256, transform as scene_transform


def prepared_baseline(raw):
    require(len(raw) > 0xc2 and raw[:2] == b'MZ', 'invalid executable')
    require(struct.unpack_from('<I', raw, 0x3c)[0] == 0xb0, 'wrong NE offset')
    require(raw[0xb0:0xb2] == b'NE', 'not NE')
    require(struct.unpack_from('<H', raw, 0xc0)[0] in (0x100, 0x2400), 'unsupported original heap')
    data = bytearray(raw)
    struct.pack_into('<H', data, 0xc0, 0x2400)
    require(sha256(data) == SOURCE_SHA256, 'source SHA-256 mismatch (no override)')
    return bytes(data)


def prepare(path, heap):
    require(int(heap, 0) == 0x2400, 'allocation fix supports only MM1_EXE_HEAP=0x2400')
    path = Path(path)
    require(not path.is_symlink() and path.stat().st_nlink == 1, 'refusing linked executable')
    raw = path.read_bytes()
    backup = path.with_name(path.name + '.original')
    if sha256(raw) == OUTPUT_SHA256:
        require(backup.is_file() and not backup.is_symlink(), 'patched file lacks original backup')
        prepared_baseline(backup.read_bytes())
        return 'already prepared'
    if sha256(raw) == LEGACY_OUTPUT_SHA256:
        require(backup.is_file() and not backup.is_symlink(), 'legacy file lacks original backup')
        prepared_baseline(backup.read_bytes())
        output = scene_transform(raw)
    else:
        baseline = prepared_baseline(raw)
        output, _ = patch_bytes(baseline)
        output = scene_transform(output)
        if os.path.lexists(backup):
            require(not backup.is_symlink() and backup.read_bytes() == raw, 'existing backup differs')
        else:
            with backup.open('xb') as stream:
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.mm1-exe-', delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(output)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.chmod(path.stat().st_mode & 0o777)
        os.replace(temporary, path)
        require(sha256(path.read_bytes()) == OUTPUT_SHA256, 'installed readback mismatch')
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return 'prepared experimental allocation fix; original preserved'


if __name__ == '__main__':
    try:
        print(prepare(sys.argv[1], os.environ.get('MM1_EXE_HEAP', '0x2400')))
    except (OSError, ValueError) as exc:
        print(f'refused: {exc}', file=sys.stderr)
        raise SystemExit(1)
