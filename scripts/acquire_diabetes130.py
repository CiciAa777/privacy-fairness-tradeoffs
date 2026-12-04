"""Download the original UCI Diabetes130 archive, preserving bytes; no preprocessing."""
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT/'data/diabetes130/raw'
ARCHIVE = RAW/'uci_diabetes130.zip'
RECEIPT = ROOT/'results/diabetes130/data_acquisition.json'
URL = 'https://archive.ics.uci.edu/static/public/296/diabetes%2B130-us%2Bhospitals%2Bfor%2Byears%2B1999-2008.zip'
MEMBERS = ['diabetic_data.csv', 'IDS_mapping.csv']


def checksum(payload):
    return hashlib.sha256(payload).hexdigest()


def download(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'ECE285-research-data-acquisition'})
    with urllib.request.urlopen(request, timeout=90) as response:
        return response.read()


def unpack(payload):
    result = {}
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        for name in MEMBERS:
            found = [member for member in archive.namelist() if PurePosixPath(member).name == name]
            if len(found) != 1:
                raise ValueError(f'Unexpected original UCI archive member count for {name}')
            result[name] = archive.read(found[0])
    assert b'patient_nbr' in result['diabetic_data.csv'].splitlines()[0]
    return result


def write_or_verify(path, payload):
    if path.exists():
        if path.read_bytes() != payload:
            raise ValueError(f'Existing original file differs; refusing to overwrite {path.name}')
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as handle:
        handle.write(payload)


def main():
    previous = json.loads(RECEIPT.read_text()) if RECEIPT.exists() else None
    if previous:
        assert previous['archive_path'] == str(ARCHIVE.relative_to(ROOT)).replace('\\', '/')
        complete = ARCHIVE.exists() and all((RAW/name).exists() for name in MEMBERS)
        if complete:
            assert checksum(ARCHIVE.read_bytes()) == previous['archive_sha256']
            for name, record in previous['files'].items():
                assert checksum((RAW/name).read_bytes()) == record['sha256']
            print('REUSED verified original Diabetes130 archive and CSV files.', flush=True)
            return
        payload = ARCHIVE.read_bytes() if ARCHIVE.exists() else download(previous['source_url'])
        assert checksum(payload) == previous['archive_sha256'], 'UCI download differs from the recorded archive'
    else:
        if RAW.exists() and any(RAW.iterdir()):
            raise RuntimeError('Unreceipted original files exist; inspect instead of overwriting them.')
        payload = download(URL)
    files = unpack(payload)
    if previous:
        for name, content in files.items():
            assert checksum(content) == previous['files'][name]['sha256']
    write_or_verify(ARCHIVE, payload)
    for name, content in files.items():
        write_or_verify(RAW/name, content)
    if not previous:
        receipt = dict(dataset='Diabetes 130-US Hospitals for Years 1999-2008', source_url=URL,
            dataset_page='https://archive.ics.uci.edu/dataset/296/diabetes-130-us-hospitals-for-years-1999-2008',
            dataset_doi='10.24432/C5230J', downloaded_utc=datetime.now(timezone.utc).isoformat(),
            archive_path=str(ARCHIVE.relative_to(ROOT)).replace('\\', '/'), archive_bytes=len(payload), archive_sha256=checksum(payload),
            files={name: dict(path=str((RAW/name).relative_to(ROOT)).replace('\\', '/'), bytes=len(content), sha256=checksum(content)) for name, content in files.items()},
            original_bytes_preserved=True, receipt_scope='source-acquisition checkpoint',
            preprocessing_authorized=False, processed_dataset_created=False, splits_assigned=False, training_started=False)
        RECEIPT.parent.mkdir(parents=True, exist_ok=True)
        RECEIPT.write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(dict(status='restored_recorded_originals' if previous else 'downloaded_originals',
        archive_bytes=len(payload), files={name: len(content) for name, content in files.items()},
        archive_sha256=checksum(payload)), indent=2), flush=True)


if __name__ == '__main__':
    main()
