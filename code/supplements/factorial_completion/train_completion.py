"""Train the C and matched C-control checkpoints that complete the seven-seed matrix."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import subprocess
import sys

from control import DEFAULT_ARCHIVE, PROTOCOL, ROOT


def train_one(archive, output, variant, seed):
    tag = f"{variant}{seed}"
    destination = output / tag
    if destination.exists():
        raise FileExistsError(destination)
    if variant == "CN":
        args = [str(ROOT / "control.py"), "--archive", str(archive), "train",
                "--method", "C", "--seed", str(seed), "--output", str(destination)]
    else:
        args = [str(archive / "code/unified/reproduce_training.py"), "--method", "C", "--seed", str(seed),
                "--device", "cpu", "--save-folder", str(destination)]
    env = dict(os.environ, OMP_NUM_THREADS="4", MKL_NUM_THREADS="4", PYTHONUNBUFFERED="1")
    print(f"Starting {tag}", flush=True)
    with (output / f"{tag}.log").open("x", encoding="utf-8") as log:
        subprocess.run([sys.executable, "-B", *args], cwd=archive, env=env,
                       stdout=log, stderr=subprocess.STDOUT, check=True)
    print(f"Completed {tag}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=DEFAULT_ARCHIVE)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--seeds", type=int, nargs="+", choices=PROTOCOL["training_seeds"],
                        default=PROTOCOL["training_seeds"])
    parser.add_argument("--variants", nargs="+", choices=("C", "CN"), default=("C", "CN"))
    args = parser.parse_args()
    archive, output = args.archive.resolve(), args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    jobs = [(variant, seed) for seed in args.seeds for variant in args.variants]
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(train_one, archive, output, *job) for job in jobs]
        for future in futures:
            future.result()


if __name__ == "__main__":
    main()
