"""Verify the pinned Windows binary without executing it (Python 3, stdlib only)."""

import hashlib
from pathlib import Path
import re
import struct
import tempfile
import urllib.request
import argparse


def verify_manifest(folder):
    manifest = Path(folder) / 'JFrog.Frogbot.installer.yaml'
    text = manifest.read_text(encoding='utf-8')
    url = re.search(r'^  InstallerUrl: (https://\S+)$', text, re.M).group(1)
    expected = re.search(r'^  InstallerSha256: ([A-Fa-f0-9]{64})$', text, re.M).group(1).lower()
    verify(url, expected)


def verify(url, expected):
    with urllib.request.urlopen(url + '.sha256', timeout=60) as response:
        upstream = response.read(1024).decode('ascii').strip().split()[0].lower()
    if upstream != expected:
        raise ValueError('Manifest hash does not match the publisher checksum')
    digest = hashlib.sha256()
    with tempfile.TemporaryFile() as binary:
        with urllib.request.urlopen(url, timeout=60) as response:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                digest.update(chunk)
                binary.write(chunk)
        if digest.hexdigest() != expected:
            raise ValueError('Downloaded binary hash does not match the manifest')
        binary.seek(0)
        if binary.read(2) != b'MZ':
            raise ValueError('Download is not a Windows executable')
        binary.seek(0x3C)
        pe_offset = struct.unpack('<I', binary.read(4))[0]
        binary.seek(pe_offset)
        if binary.read(6) != b'PE\x00\x00\x64\x86':
            raise ValueError('Download is not an x64 PE executable')
    print('Verified: manifest hash = publisher checksum = downloaded SHA-256')
    print('Verified: Windows x64 PE executable; binary was not executed')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path,
                        default=Path(__file__).resolve().parents[1] / 'manifests/j/JFrog/Frogbot/3.8.3')
    verify_manifest(parser.parse_args().folder)
