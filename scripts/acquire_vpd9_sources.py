"""Fetch only pinned public research snapshots. Does not execute downloaded code.

Requires curl with system TLS verification. Archives stay in ignored local data;
no API keys, paid services, installation or synchronization are used.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
from urllib.parse import quote

PINS = {
    'DAppSCAN': ('InPlusLab/DAppSCAN', '66a56619c44770e05c2db600fa6468115ff0dcd5'),
    'smartbugs-wild': ('smartbugs/smartbugs-wild', '91ec17573d3e0f42cc7d4a6d2883b941901c26e5'),
    'smartbugs-results': ('smartbugs/smartbugs-results', 'f7b1728df62740f7e043f8f86645ad3a60465793'),
}


def fetch(url, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_name(path.name+'.partial')
    subprocess.run(['curl', '--fail', '--silent', '--show-error', '--globoff', '--location',
                    '--retry', '2', '--max-time', '300', '--output', str(partial), url], check=True)
    partial.replace(path)


def acquire(out):
    out.mkdir(parents=True, exist_ok=False)
    for key, (repo, commit) in PINS.items():
        root = out/key
        fetch(f'https://api.github.com/repos/{repo}/git/trees/{commit}?recursive=1', root/'tree.json')
        fetch(f'https://api.github.com/repos/{repo}', root/'repository-api.json')
        meta = json.loads((root/'repository-api.json').read_text())
        (root/'repository.json').write_text(json.dumps({'repo': repo, 'commit': commit,
            'license': meta.get('license'), 'default_branch': meta['default_branch'], 'size_kb': meta['size']}, indent=2))
        raw = f'https://raw.githubusercontent.com/{repo}/{commit}/'
        paths = ['README.md']
        if key == 'smartbugs-wild':
            paths += ['LICENSE', 'contracts.csv.tar.gz']
            fetch(f'https://codeload.github.com/{repo}/tar.gz/{commit}', root/'source.tar.gz')
        elif key == 'smartbugs-results':
            paths += ['LICENSE', 'metadata/results_wild.json', 'metadata/vulnerabilities.csv']
        else:
            paths += ['.gitmodules']
        for path in paths:
            fetch(raw+quote(path, safe='/'), root/path)
        if key == 'DAppSCAN':
            tree = json.loads((root/'tree.json').read_text())
            for sub in ('SWCsource', 'audit_report'):
                name = 'DAppSCAN-source/'+sub
                obj = next(x for x in tree['tree'] if x['path'] == name)
                fetch(f'https://api.github.com/repos/{repo}/git/trees/{obj["sha"]}?recursive=1', root/(sub+'-tree.json'))
            subtree = json.loads((root/'SWCsource-tree.json').read_text())
            if subtree.get('truncated'):
                raise ValueError('Truncated finding subtree')
            paths = ['DAppSCAN-source/SWCsource/'+x['path'] for x in subtree['tree'] if x['type'] == 'blob']
            def download(path):
                fetch(raw+quote(path, safe='/'), root/path)
            with ThreadPoolExecutor(max_workers=8) as pool:
                list(pool.map(download, paths))
            linked = set()
            for path in paths:
                linked.add(json.loads((root/path).read_text())['filePath'])
            for path in linked:
                if not (root/path).resolve().is_relative_to(root.resolve()):
                    raise ValueError('Unsafe upstream source path')
            with ThreadPoolExecutor(max_workers=8) as pool:
                list(pool.map(download, sorted(linked)))
        print('ARCHIVED', key, commit, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    acquire(parser.parse_args().output)
