"""Reproduce the full training budget, optionally for another method or seed."""
from pathlib import Path
from dataclasses import replace
import argparse
import json
import os
import sys

parser = argparse.ArgumentParser()
parser.add_argument('--method', choices=list('ABCD'), default='A')
parser.add_argument('--seed', type=int, default=0)
parser.add_argument('--frames', type=int)
parser.add_argument('--device', default='cpu')
parser.add_argument('--save-folder')
args = parser.parse_args()
ROOT = Path(__file__).resolve().parent
os.environ.setdefault('OMP_NUM_THREADS', '4')
os.environ.setdefault('MKL_NUM_THREADS', '4')
sys.path.insert(0, str(ROOT / 'source'))
import torch
from benchmarl.experiment import Experiment, ExperimentConfig
from benchmarl.models import MlpConfig
from robust_balance.config import BalanceConfig
from robust_balance.benchmarl_adapter import MaskedMappoConfig, RobustBalanceTask, AnonymousActorConfig
from robust_balance.logging import TrainingMetricsCallback
from epoch_gae import EpochGAEExperiment
from training_checks import TrainingInvariantCallback

selected = json.loads((ROOT / 'selected_settings.json').read_text(encoding='utf-8'))
settings = ExperimentConfig.get_from_yaml()
for key, value in selected['experiment'].items():
    setattr(settings, key, value)
settings.sampling_device = settings.train_device = settings.buffer_device = args.device
settings.max_n_frames = selected['experiment']['max_n_frames'] if args.frames is None else args.frames
settings.max_n_iters = None
settings.restore_file = None
settings.restore_map_location = None
settings.save_folder = str(Path(args.save_folder).resolve()) if args.save_folder else str(ROOT / 'reproduced_runs')
Path(settings.save_folder).mkdir(parents=True, exist_ok=True)
if settings.max_n_frames < 1 or settings.max_n_frames % settings.on_policy_collected_frames_per_batch:
    parser.error('--frames must be positive and divisible by the selected collection batch')
task = replace(BalanceConfig(**selected['task']), method=args.method, seed=args.seed,
               freeze_seed=args.seed + 10000, device=args.device,
               num_envs=settings.on_policy_n_envs_per_worker)
algorithm = MaskedMappoConfig(**selected['algorithm'])
critic = MlpConfig(num_cells=[64, 64], layer_class=torch.nn.Linear, activation_class=torch.nn.Tanh)
EpochGAEExperiment(refresh_gae_each_epoch=selected['invariants']['refresh_gae_each_epoch'], task=RobustBalanceTask(task), algorithm_config=algorithm,
           model_config=AnonymousActorConfig(), critic_model_config=critic,
           seed=args.seed, config=settings, callbacks=[TrainingInvariantCallback(selected['invariants']), TrainingMetricsCallback()]).run()
