"""Create and verify a source-only checkpoint, excluding runtime and user artifacts."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import zipfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from jarvis.maintenance import inspect_release
from jarvis.source_verification import source_files
from jarvis.version import VERSION


def main():
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    archive = ROOT.parent / ('JARVIS-'+VERSION+'-'+stamp+'-source.zip')
    manifest_path = archive.with_suffix('.manifest.json')
    files = source_files(ROOT)
    manifest = {}
    with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED) as bundle:
        for name, data in files.items():
            manifest[name] = hashlib.sha256(data).hexdigest()
            bundle.writestr(name,data)
    with manifest_path.open('x',encoding='utf-8') as output:
        json.dump(manifest,output,indent=2)
    result = inspect_release(archive,manifest_path)
    print(json.dumps({**result,'archive':str(archive),'manifest':str(manifest_path)},indent=2))


if __name__ == '__main__':
    main()
