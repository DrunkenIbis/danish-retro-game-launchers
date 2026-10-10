#!/usr/bin/env python3
"""Create a private compatibility copy; preserve the installed original.

VB6 SendKeys("^c", True) hangs under the tested Wine runner. Skip only this
call: consume the clipboard already populated by the user instead.
"""
import hashlib
from pathlib import Path
import sys

ORIGINAL_SHA256 = '8b118c6d22f1cdede40598efa1b9a86d0779bfb0302871bec173dc594098a7b5'
OFFSET = 0x19A64
BEFORE = bytes.fromhex('ff159c104000')
AFTER = bytes.fromhex('83c408909090')  # discard two stdcall args, then NOPs


def patched_bytes(original):
    if hashlib.sha256(original).hexdigest() != ORIGINAL_SHA256:
        raise ValueError('Unknown ReadIT.exe version; refusing compatibility patch')
    if original[OFFSET:OFFSET + len(BEFORE)] != BEFORE:
        raise ValueError('Unexpected SendKeys call bytes')
    return original[:OFFSET] + AFTER + original[OFFSET + len(BEFORE):]


def prepare(app):
    original = app / 'ReadIT.exe'
    target = app / 'ReadIT-clipboard.exe'
    expected = patched_bytes(original.read_bytes())
    if target.is_symlink():
        raise ValueError('Refusing symlink output')
    if target.exists():
        if target.read_bytes() != expected:
            raise ValueError('Existing compatibility copy differs; preserve and investigate it')
    else:
        target.write_bytes(expected)
    return target


if __name__ == '__main__':
    print(prepare(Path(sys.argv[1])))
