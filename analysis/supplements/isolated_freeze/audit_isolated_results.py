"""Rebuild archived isolated-fault summaries after verifying recorded dependencies."""

import argparse
import json
from pathlib import Path, PurePosixPath
from unittest.mock import patch

import run_isolated_freeze as original


def normalized_hashes(hashes):
    normalized = {}
    for path, digest in hashes.items():
        relative = PurePosixPath(path.replace("\\", "/"))
        if relative.is_absolute() or ".." in relative.parts or relative.as_posix() in normalized:
            raise ValueError(f"Invalid or duplicate source path in isolated manifest: {path}")
        normalized[relative.as_posix()] = digest
    return normalized


def verify_source_lock(archive, results):
    manifest = json.loads((results / "manifest.json").read_text(encoding="utf-8"))
    if manifest["status"] != "complete":
        raise ValueError("The existing isolated results do not have a complete provenance manifest")
    if (manifest["protocol_sha256"] != original.digest(original.PROTOCOL_PATH)
            or manifest["runner_sha256"] != original.digest(Path(original.__file__))):
        raise ValueError("Isolated result protocol or original runner hash differs from the archived result lock")
    archived = normalized_hashes(manifest["source_file_hashes"])
    current = normalized_hashes(original.workload_hashes(archive))
    if archived != current:
        mismatches = sorted(path for path in archived.keys() | current.keys() if archived.get(path) != current.get(path))
        raise ValueError(f"Isolated source hashes differ from the archived result lock: {', '.join(mismatches)}")
    return manifest


def rebuild(archive, results):
    manifest = verify_source_lock(archive, results)
    seeds, smoke = manifest["seeds"], manifest["smoke"]
    case_count = len(list(original.cases(smoke)))
    model_count = len(seeds) * len(original.PROTOCOL["methods"]) * len(original.INPUTS)
    if (not seeds or sorted(set(seeds)) != seeds or not set(seeds) <= set(original.PROTOCOL["training_seeds"])
            or (manifest["scenario_cases_per_checkpoint"], manifest["training_fits"], manifest["branch_count"])
            != (case_count, model_count, model_count * case_count * 2)):
        raise ValueError("The isolated manifest does not match the locked scenario/seed matrix")
    def validate_rebuilt_manifest(path, rebuilt):
        expected = {**manifest, "source_file_hashes": normalized_hashes(manifest["source_file_hashes"])}
        rebuilt["source_file_hashes"] = normalized_hashes(rebuilt["source_file_hashes"])
        if path != results / "manifest.json" or rebuilt != expected:
            raise ValueError("Rebuilt isolated manifest differs from the recorded provenance")

    # Compare manifests without rewriting the recorded provenance or its platform-specific paths.
    with patch.object(original, "write_json", side_effect=validate_rebuilt_manifest):
        original.analysis(results, archive, seeds, smoke)
    print(f"Verified recorded isolated provenance and audited {manifest['branch_count']} branches.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=original.ARCHIVE)
    parser.add_argument("--output", type=Path, required=True, help="Existing results directory to verify and summarize")
    args = parser.parse_args()
    rebuild(args.archive.resolve(), args.output.resolve())


if __name__ == "__main__":
    main()
