"""Generate a verified manifest for the latest stable Frogbot release."""
import json
import os
from pathlib import Path
import re
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'manifests/j/JFrog/Frogbot'


def latest_release():
    headers = {'Accept': 'application/vnd.github+json', 'User-Agent': 'frogbot-winget-updater'}
    if os.getenv('GH_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GH_TOKEN']
    request = urllib.request.Request('https://api.github.com/repos/jfrog/frogbot/releases/latest', headers=headers)
    with urllib.request.urlopen(request, timeout=60) as response:
        release = json.load(response)
    if release['draft'] or release['prerelease']:
        raise ValueError('Expected a stable public release')
    version = release['tag_name'].removeprefix('v')
    if not re.fullmatch(r'[1-9][0-9]*\.[0-9]+\.[0-9]+', version):
        raise ValueError('Unsupported release version')
    return version


def generate(version, checksum):
    # Use the checked-in baseline as the metadata template, never overwrite it.
    target = BASE / version
    if target.exists():
        return False
    template = BASE / '3.8.3'
    documents = {}
    for source in template.glob('*.yaml'):
        content = source.read_text(encoding='utf-8').replace('3.8.3', version)
        content = content.replace('/v3/' + version + '/', '/v' + version.split('.')[0] + '/' + version + '/')
        content = re.sub(r'(?m)^(  InstallerSha256: )[A-Fa-f0-9]{64}$', lambda m: m[1] + checksum.upper(), content)
        documents[source.name] = content
    if len(documents) != 3:
        raise ValueError('Expected three baseline manifests')
    target.mkdir()
    for name, content in documents.items():
        (target / name).write_text(content, encoding='utf-8')
    return True


def main():
    version = latest_release()
    # Verify bytes and publisher checksum before generating any files.
    import importlib.util
    spec = importlib.util.spec_from_file_location('verify_download', ROOT / 'scripts/verify-download.py')
    verifier = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(verifier)
    url = f'https://releases.jfrog.io/artifactory/frogbot/v{version.split(".")[0]}/{version}/frogbot-windows-amd64/frogbot.exe'
    with urllib.request.urlopen(url + '.sha256', timeout=60) as response:
        checksum = response.read(1024).decode('ascii').strip().split()[0]
    if not re.fullmatch(r'[A-Fa-f0-9]{64}', checksum):
        raise ValueError('Invalid publisher checksum')
    if (BASE / version).exists():
        verifier.verify_manifest(BASE / version)
        changed = False
    else:
        verifier.verify(url, checksum.lower())
        changed = generate(version, checksum)
    print(f'Version: {version}; generated: {changed}')
    if os.getenv('GITHUB_OUTPUT'):
        with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as output:
            output.write(f'version={version}\nchanged={str(changed).lower()}\n')


if __name__ == '__main__':
    main()
