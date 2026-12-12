"""Copy the organized files into the paths expected by the published workflows."""

import argparse
import csv
from hashlib import file_digest
from pathlib import Path, PurePosixPath
import shutil
from tempfile import TemporaryDirectory


def archive_path(root, relative_path):
    relative = PurePosixPath(relative_path)
    if relative.is_absolute() or not relative.parts or ".." in relative.parts or "\\" in relative_path:
        raise ValueError(f"Invalid path in archive layout: {relative_path}")
    candidate = root.joinpath(*relative.parts).resolve()
    if not candidate.is_relative_to(root):
        raise ValueError(f"Archive path is outside the expected directory: {relative_path}")
    return candidate


def sha256(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def prepare(archive, destination):
    if destination.is_relative_to(archive) or archive.is_relative_to(destination):
        raise ValueError("Choose a new working directory outside the organized archive.")
    if destination.exists():
        raise FileExistsError(f"The working directory already exists: {destination}")
    if not destination.parent.is_dir():
        raise FileNotFoundError(f"The working directory's parent must exist: {destination.parent}")

    with (archive / "code/reproduction/layout.csv").open(encoding="utf-8", newline="") as stream:
        records = list(csv.DictReader(stream))
    with TemporaryDirectory(prefix=".c4900-", dir=destination.parent) as temporary:
        staged = Path(temporary).resolve()
        working = staged / "archive"
        working.mkdir()
        for record in records:
            source = archive_path(archive, record["organized_path"])
            target = archive_path(working, record["original_path"])
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                raise ValueError(f"Duplicate destination in archive layout: {record['original_path']}")
            shutil.copyfile(source, target)
            if sha256(target) != record["sha256"]:
                raise ValueError(f"File does not match the published archive: {record['organized_path']}")
        working.rename(destination)
    return len(records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="A new working directory outside this archive")
    args = parser.parse_args()
    archive = Path(__file__).resolve().parents[1]
    destination = args.destination.expanduser().resolve()
    copied = prepare(archive, destination)
    print(f"Verified and copied {copied:,} files to {destination}")
    print("Open README.md there for the original reproduction commands.")


if __name__ == "__main__":
    main()
