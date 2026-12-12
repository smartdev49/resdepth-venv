import hashlib
import json
import sys
from pathlib import Path

def main() -> None:
    root = Path(__file__).resolve().parent
    manifest_path = root / "LARGE_FILES.json"
    if not manifest_path.exists():
        print("No LARGE_FILES.json here; nothing to restore.")
        return
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for item in manifest:
        dest = root / item["path"]
        if dest.exists() and dest.stat().st_size == item["size"]:
            digest = hashlib.sha256(dest.read_bytes()).hexdigest()
            if digest == item["sha256"]:
                print(f"ok {item['path']}")
                continue
        print(f"restoring {item['path']}")
        hasher = hashlib.sha256()
        dest.parent.mkdir(parents=True, exist_ok=True)
        with dest.open("wb") as out:
            for i in range(item["parts"]):
                part = dest.parent / f"{dest.name}.ghpart{i:03d}"
                if not part.exists():
                    sys.exit(f"missing {part}")
                with part.open("rb") as src:
                    while True:
                        block = src.read(1024 * 1024)
                        if not block:
                            break
                        hasher.update(block)
                        out.write(block)
        digest = hasher.hexdigest()
        if digest != item["sha256"] or dest.stat().st_size != item["size"]:
            sys.exit(f"hash mismatch for {item['path']}: {digest}")
        print(f"restored {item['path']} ({item['size']} bytes)")

if __name__ == "__main__":
    main()
