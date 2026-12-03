"""Download the original ProPublica two-year data; do not preprocess or train."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'data/compas/raw/compas-scores-two-years.csv'
RECEIPT = ROOT/'results/compas/data_acquisition.json'
REPO = 'https://github.com/propublica/compas-analysis'
API = 'https://api.github.com/repos/propublica/compas-analysis/commits/master'


def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'ECE285-research-data-acquisition',
        'Accept': 'application/vnd.github+json' if 'api.github.com' in url else '*/*'})
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()


def main():
    if RECEIPT.exists():
        receipt = json.loads(RECEIPT.read_text(encoding='utf-8'))
        assert receipt['raw_path'] == str(OUT.relative_to(ROOT)).replace('\\', '/')
        restored = not OUT.exists()
        if restored:
            payload = fetch(receipt['source_url'])
            assert len(payload) == receipt['bytes'] and hashlib.sha256(payload).hexdigest() == receipt['sha256']
            OUT.parent.mkdir(parents=True, exist_ok=True)
            with OUT.open('xb') as handle:
                handle.write(payload)
        assert OUT.is_file() and hashlib.sha256(OUT.read_bytes()).hexdigest() == receipt['sha256']
        print(json.dumps(dict(status='restored_pinned_original' if restored else 'reused_verified_original', **receipt), indent=2))
        return
    if OUT.exists():
        raise RuntimeError('Unreceipted raw data already exists; inspect rather than overwrite it.')
    commit = json.loads(fetch(API))['sha']
    assert len(commit) == 40 and all(c in '0123456789abcdef' for c in commit)
    url = f'https://raw.githubusercontent.com/propublica/compas-analysis/{commit}/compas-scores-two-years.csv'
    payload = fetch(url)
    assert len(payload) > 100000 and b'two_year_recid' in payload.splitlines()[0]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('xb') as handle:
        handle.write(payload)
    receipt = dict(dataset='ProPublica COMPAS two-year recidivism', source_repository=REPO,
        source_commit=commit, source_url=url, source_branch_at_acquisition='master',
        downloaded_utc=datetime.now(timezone.utc).isoformat(), raw_path=str(OUT.relative_to(ROOT)).replace('\\', '/'),
        bytes=len(payload), sha256=hashlib.sha256(payload).hexdigest(),
        original_bytes_preserved=True, preprocessing_authorized=False, processed_dataset_created=False,
        splits_assigned=False, training_started=False)
    RECEIPT.parent.mkdir(parents=True, exist_ok=True)
    RECEIPT.write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
