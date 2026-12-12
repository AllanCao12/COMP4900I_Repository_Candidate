"""Per-instance physical RNG scope around VMAS 1.5.2's shared RNG container."""

from contextlib import contextmanager
import random
from threading import RLock

import numpy as np
import torch


_VMAS_RNG_LOCK = RLock()


class VmasRandomState:
    def __init__(self):
        self._state = None
        self._cuda_states = None

    @contextmanager
    def activate(self):
        from vmas.simulator.environment.environment import Environment

        # VMAS's decorators close over this class-level list. An instance
        # attribute on Environment would not isolate the decorated functions.
        with _VMAS_RNG_LOCK:
            shared = Environment.vmas_random_state
            previous = list(shared)
            numpy_state = np.random.get_state()
            python_state = random.getstate()
            # VMAS seed() calls torch.manual_seed(), affecting every CUDA RNG
            # even for a CPU world. Preserve them as well as the CPU generator.
            devices = list(range(torch.cuda.device_count())) if torch.cuda.is_available() else []
            try:
                with torch.random.fork_rng(devices=devices):
                    if self._state is not None:
                        shared[:] = self._state
                    if self._cuda_states is not None:
                        torch.cuda.set_rng_state_all(self._cuda_states)
                    yield
                    # VMAS replaces list entries with newly captured states;
                    # it does not mutate the saved tensors/arrays in place.
                    self._state = list(shared)
                    self._cuda_states = torch.cuda.get_rng_state_all() if devices else None
            finally:
                shared[:] = previous
                np.random.set_state(numpy_state)
                random.setstate(python_state)
