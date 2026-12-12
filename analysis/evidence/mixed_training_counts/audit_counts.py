"""Audit the actor-eligible counts in the original unified B and D rollouts."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ARCHIVE = HERE.parents[1]
FRAMES = 4_096_000
BATCH = 4096
AGENTS = 3
TAGS = tuple(f"{method}{seed}" for method in "BD" for seed in range(5))


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def index():
    return {row["model"]: row for row in read_csv(ARCHIVE / "model_index.csv")
            if row["experiment"] == "unified" and row["model"] in TAGS}


def import_logs(root):
    records = {}
    models = index()
    for tag in TAGS:
        seed = int(tag[1:])
        cohort = "factorial" if seed < 3 else "seed_extension"
        source = root / f"ABCD_critic64_unified_{cohort}_20261203" / "results" / tag / "training"
        originals = list(source.glob(f"*/checkpoints/checkpoint_{FRAMES}.pt"))
        original, = [item for item in originals if digest(item) == models[tag]["sha256"]]
        run = original.parent.parent
        assert digest(run / "config.pkl") == models[tag]["config_sha256"]
        curve = run / "learning_curve.csv"
        copied = HERE / f"{tag}_learning_curve.csv"
        assert not copied.exists(), copied
        shutil.copy2(curve, copied)
        records[tag] = {"learning_curve_sha256": digest(curve), "checkpoint_sha256": digest(original),
                        "config_sha256": models[tag]["config_sha256"], "source_run": run.name}
    (HERE / "log_provenance.json").write_text(json.dumps(records, indent=2) + "\n", encoding="utf-8")


def audit():
    records = json.loads((HERE / "log_provenance.json").read_text(encoding="utf-8"))
    models = index()
    assert set(records) == set(models) == set(TAGS)
    output = []
    for tag in TAGS:
        model, record = models[tag], records[tag]
        assert digest(ARCHIVE / model["checkpoint"]) == model["sha256"] == record["checkpoint_sha256"]
        assert digest(ARCHIVE / model["config"]) == model["config_sha256"] == record["config_sha256"]
        path = HERE / f"{tag}_learning_curve.csv"
        assert digest(path) == record["learning_curve_sha256"]
        curve = read_csv(path)
        assert [int(row["environment_steps"]) for row in curve] == list(range(BATCH, FRAMES + 1, BATCH))
        actor_steps = FRAMES * AGENTS
        batch_counts = [float(row["step_frozen_fraction"]) * BATCH for row in curve]
        assert all(value.is_integer() and 0 <= value <= BATCH for value in batch_counts)
        excluded = int(sum(batch_counts))
        output.append(dict(method=tag[0], training_seed=int(tag[1:]), environment_frames=FRAMES,
                           collected_actor_steps=actor_steps, excluded_actor_steps=excluded,
                           included_actor_steps=actor_steps - excluded, excluded_fraction=excluded / actor_steps))
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--import-logs", type=Path)
    parser.add_argument("--output", type=Path, default=HERE / "actor_eligible_counts.csv")
    args = parser.parse_args()
    if args.import_logs is not None:
        import_logs(args.import_logs)
    rows = audit()
    with args.output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Verified {len(rows)} rollout logs against the indexed frozen runs.")


if __name__ == "__main__":
    main()
