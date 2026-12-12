"""Check the archived code and settings for the targeted replications."""

import argparse
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1]
LOCK = HERE / "dependency_hashes.json"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def dependencies():
    unified = ARCHIVE / "code" / "unified"
    return sorted([
        *unified.rglob("*.py"), unified / "selected_settings.json", ARCHIVE / "requirements.txt",
        *[HERE / name for name in ("control.py", "train_replication.py", "evaluate_replication.py",
                                   "audit_targeted_uncertainty.py", "protocol.json")],
    ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    actual = {path.relative_to(ARCHIVE).as_posix(): digest(path) for path in dependencies()}
    if args.record:
        with LOCK.open("x", encoding="utf-8") as stream:
            json.dump(actual, stream, indent=2)
            stream.write("\n")
    recorded = json.loads(LOCK.read_text(encoding="utf-8"))
    if actual != recorded:
        changed = sorted(name for name in set(actual) | set(recorded) if actual.get(name) != recorded.get(name))
        raise ValueError(f"Changed replication dependencies: {', '.join(changed)}")
    print(f"Verified {len(actual)} targeted-replication dependencies.")


if __name__ == "__main__":
    main()
