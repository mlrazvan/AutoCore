"""AutoCore: read-only local file organization planner (Python 3.10+)."""
import argparse
import hashlib
import json
from pathlib import Path

CATEGORIES = {
    "Images": {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"},
    "Documents": {".pdf", ".docx", ".txt", ".md"},
    "Data": {".csv", ".xlsx", ".json"},
    "Archives": {".zip", ".tar", ".gz"},
    "Media": {".mp4", ".mov", ".mp3", ".wav"},
    "Code": {".py", ".js", ".html", ".css"},
}

def category(name):
    suffix = Path(name).suffix.lower()
    return next((k for k, v in CATEGORIES.items() if suffix in v), "Other")

def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def plan(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Choose a directory.")
    files, errors, groups, used = [], [], {}, set()
    for path in sorted(root.iterdir(), key=lambda p: p.name.casefold()):
        if path.is_symlink() or not path.is_file():
            continue
        try:
            size = path.stat().st_size
            sha = digest(path)
            dest = Path(category(path.name)) / path.name
            count = 2
            while str(dest).casefold() in used or (root / dest).exists():
                dest = Path(category(path.name)) / (path.stem + "_" + str(count) + path.suffix)
                count += 1
            used.add(str(dest).casefold())
            groups.setdefault(sha, []).append(path.name)
            files.append({"name": path.name, "bytes": size, "category": category(path.name),
                          "proposed_path": str(dest), "sha256": sha})
        except OSError as exc:
            errors.append({"name": path.name, "error": str(exc)})
    return {"mode": "dry-run", "files": files,
            "duplicate_groups": [g for g in groups.values() if len(g) > 1],
            "errors": errors}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(plan(args.directory), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
