"""Check the bytes of every file in the publication manifest."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
manifest = json.loads((root / "PUBLICATION_MANIFEST.json").read_text(encoding="utf-8"))
errors = []
for entry in manifest["files"]:
    path = root / entry["file"]
    if not path.is_file():
        errors.append(f"Missing file {entry['file']}")
        continue
    content = path.read_bytes()
    digest = hashlib.sha256(content).hexdigest()
    if len(content) != entry["bytes"] or digest != entry["sha256"]:
        errors.append(f"Changed file {entry['file']}")

if errors:
    print("\n".join(errors))
    raise SystemExit(1)
print(f"Verified {len(manifest['files'])} files for version {manifest['version']}.")
