"""Rebuild held-out timing summaries after verifying the recorded source and design."""

import argparse
import json
from pathlib import Path
from unittest.mock import patch

import run_timing_followup as original


def normalized_hashes(hashes):
    normalized = {name.replace("\\", "/"): digest for name, digest in hashes.items()}
    if len(normalized) != len(hashes):
        raise ValueError("Duplicate source paths in the held-out timing manifest")
    return normalized


def verify_provenance(archive, results, core):
    manifest = json.loads((results / "manifest.json").read_text(encoding="utf-8"))
    if manifest["status"] != "complete":
        raise ValueError("The existing held-out timing results are incomplete")
    for key, current_hash in original.evidence_hashes(archive, core).items():
        if manifest[key] != current_hash:
            raise ValueError(f"Held-out timing provenance mismatch: {key}")
    recorded = normalized_hashes(manifest["source_sha256"])
    current = normalized_hashes(core.workload_hashes(archive))
    if recorded != current:
        changed = sorted(name for name in recorded.keys() | current.keys() if recorded.get(name) != current.get(name))
        raise ValueError(f"Held-out timing source hashes differ from the recorded run: {', '.join(changed)}")
    return manifest, recorded


def rebuild(archive, results):
    core = original.load_core(archive)
    manifest, recorded_hashes = verify_provenance(archive, results, core)
    smoke = manifest["smoke"]
    if type(smoke) is not bool:
        raise ValueError("Invalid smoke mode in the recorded held-out timing manifest")
    seeds = [0] if smoke else original.DESIGN["training_seeds"]
    fits = len(seeds) * len(original.DESIGN["methods"]) * len(original.INPUTS)
    branches = len(list(original.cases(smoke))) * fits * 2
    if (manifest["training_seeds"], manifest["fits"], manifest["branches"]) != (seeds, fits, branches):
        raise ValueError("Held-out timing manifest does not match the locked case and training-seed matrix")

    def check_rebuilt_manifest(path, rebuilt):
        expected = {**manifest, "source_sha256": recorded_hashes}
        rebuilt["source_sha256"] = normalized_hashes(rebuilt["source_sha256"])
        # A later archive can contain more previous layouts. Check for overlap
        # during analysis and preserve the count recorded with the original run.
        census = "prior_layout_ids_checked"
        rebuilt.pop(census)
        expected.pop(census)
        if path != results / "manifest.json" or rebuilt != expected:
            raise ValueError("Rebuilt held-out timing manifest differs from recorded provenance")

    # Commit derived tables only after the historical analyzer validates all raw records.
    tables = {}
    with (
        patch.object(original, "load_core", return_value=core),
        patch.object(core, "write_csv", side_effect=tables.__setitem__),
        patch.object(core, "write_json", side_effect=check_rebuilt_manifest),
    ):
        original.analyze(archive, results, seeds, smoke)
    for path, rows in tables.items():
        core.write_csv(path, rows)
    print(f"Verified recorded held-out timing provenance and audited {branches} branches.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="Existing held-out timing results directory")
    args = parser.parse_args()
    rebuild(args.archive.resolve(), args.output.resolve())


if __name__ == "__main__":
    main()
