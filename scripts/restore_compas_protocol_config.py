"""Restore historical COMPAS config line endings for frozen baseline hashes.

Git stores this approved JSON with LF; the frozen experiment used CRLF bytes.
Only the exact LF/CRLF equivalent whose hash was frozen may be restored.
This command never changes settings, model records or the original protocol.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = 'configs/compas.json'


def frozen_bytes(current, expected):
    variants = [current.replace(b'\r\n', b'\n')]
    variants.append(variants[0].replace(b'\n', b'\r\n'))
    for candidate in variants:
        if hashlib.sha256(candidate).hexdigest() == expected:
            return candidate
    raise ValueError('COMPAS config has a substantive change; refusing to restore or overwrite it')


def main():
    protocol = json.loads((ROOT/'results/compas_baselines/protocol.json').read_text())
    path = ROOT/NAME
    current = path.read_bytes()
    restored = frozen_bytes(current, protocol['source_sha256'][NAME])
    assert json.loads(current) == json.loads(restored) == protocol['manifest']['approved_definition']
    if current != restored:
        path.write_bytes(restored)
        print('RESTORED historical COMPAS JSON line endings; settings and protocol unchanged.')
    else:
        print('SKIP historical COMPAS config bytes already match the frozen protocol.')


if __name__ == '__main__':
    main()
