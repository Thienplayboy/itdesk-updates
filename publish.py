"""Public channel runner: accept only hashes reviewed from successful native CI.

Runs in the binary-only distribution repository. Signed download URLs contain
no account credential; the resulting files are intended for public release.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.error
import urllib.parse
import urllib.request


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def download(url, target, size, expected):
    opener = urllib.request.build_opener(NoRedirect(), urllib.request.ProxyHandler({}))
    for _ in range(8):
        parsed = urllib.parse.urlsplit(url)
        if parsed.scheme != 'https' or parsed.hostname not in {
            'release-assets.githubusercontent.com', 'objects.githubusercontent.com',
            'github.com', 'objects-origin.githubusercontent.com',
        } or parsed.username or parsed.password or parsed.port not in (None,443) or parsed.fragment:
            raise ValueError('Unsafe distribution download')
        try:
            response = opener.open(urllib.request.Request(url,headers={'User-Agent':'ITDesk-Verified-Publication'}),timeout=120)
            break
        except urllib.error.HTTPError as error:
            if error.code not in (301,302,303,307,308):
                raise ValueError('Distribution download failed') from None
            url = urllib.parse.urljoin(url,error.headers['Location'])
    else:
        raise ValueError('Too many redirects')
    total = 0
    digest = hashlib.sha256()
    with response, target.open('xb') as output:
        while block := response.read(1024*1024):
            total += len(block)
            if total > size:
                raise ValueError('Package size exceeded')
            output.write(block)
            digest.update(block)
    if total != size or digest.hexdigest() != expected:
        raise ValueError('Package checksum mismatch')


def main():
    tag = os.environ['RELEASE_TAG']
    if not re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+',tag):
        raise ValueError('Invalid release tag')
    manifest = json.loads(Path(f'manifests/{tag}.json').read_text())
    if manifest['tag'] != tag or manifest['native_checks'] != 'success':
        raise ValueError('Native verification required')
    output = Path('download')
    output.mkdir()
    for key, row in manifest['packages'].items():
        name = row['name']
        if '/' in name or '\\' in name or not re.fullmatch(r'[a-zA-Z0-9_.-]+',name):
            raise ValueError('Unsafe filename')
        download(os.environ[key.upper()+'_URL'],output/name,row['bytes'],row['sha256'])
        (output/(name+'.sha256')).write_text(row['sha256']+'  '+name+'\n')
        print('Verified', name, row['bytes'],flush=True)
    (output/'release-provenance.json').write_text(json.dumps(manifest,indent=2))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        raise SystemExit('Publication download failed; no credentials or signed URLs are logged.') from None
