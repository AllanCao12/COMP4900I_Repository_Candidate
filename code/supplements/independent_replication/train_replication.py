"""Run the locked independent-seed policy replications on CPU."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
PROTOCOL = json.loads((HERE / "protocol.json").read_text(encoding="utf-8"))


def run_fit(archive, output, method, seed):
    tag = f"{method}{seed}"
    folder = output / tag
    if folder.exists():
        raise FileExistsError(folder)
    env = dict(os.environ, OMP_NUM_THREADS="4", MKL_NUM_THREADS="4", PYTHONUNBUFFERED="1")
    if method == "N":
        arguments = [str(HERE / "control.py"), "--archive", str(archive), "train",
                     "--method", "D", "--seed", str(seed), "--output", str(folder)]
    else:
        arguments = [str(archive / "code" / "unified" / "reproduce_training.py"),
                     "--method", method, "--seed", str(seed), "--device", "cpu",
                     "--save-folder", str(folder)]
    print(f"Starting {tag}", flush=True)
    with (output / f"{tag}.log").open("x", encoding="utf-8") as log:
        subprocess.run([sys.executable, "-B", *arguments], env=env, cwd=archive,
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    print(f"Completed {tag}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE.parents[1])
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--seeds", type=int, nargs="+", choices=PROTOCOL["training_seeds"],
                        default=PROTOCOL["training_seeds"])
    args = parser.parse_args()
    archive = args.archive.resolve()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    jobs = [(method, seed) for seed in args.seeds for method in [*PROTOCOL["real_methods"], "N"]]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_fit, archive, output, *job) for job in jobs]
        for future in futures:
            future.result()


if __name__ == "__main__":
    main()
