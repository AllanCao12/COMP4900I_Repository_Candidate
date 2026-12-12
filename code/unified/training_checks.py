"""Set the requested actor normalization once; audit the real loss and optimizers."""
import math
import torch
from benchmarl.experiment.callback import Callback
from robust_balance.logging import append_csv

def invariant_spec(key):
    if key not in ('off','on'): raise ValueError(key)
    return dict(gamma=.99,gae_lambda=.95,entropy_coef=.005,learning_rate=.0003,
        normalize_actor_advantages=False,clip_epsilon=.2,refresh_gae_each_epoch=key=='on')

def rounded(value):
    return torch.tensor(value, dtype=torch.float32).item()

def verify_saved_invariants(saved, spec, frames, checkpoint_state=None):
    assert saved['spec'] == spec and saved['frames'] == frames
    assert len(saved['loss_settings']) == 1
    setting = saved['loss_settings'][0]
    assert setting['group'] == 'agents' and setting['estimator'] == 'GAE'
    assert setting['normalize_actor_advantages'] == spec['normalize_actor_advantages']
    assert setting['normalize_advantage'] is False and setting['average_gae'] is False
    for name in ('gamma', 'gae_lambda', 'entropy_coef', 'clip_epsilon'):
        assert setting[name] == rounded(spec[name])
    rates = saved['optimizer_rates']
    assert len(rates) == 2
    assert {(r['group'], r['optimizer'], r['param_group']) for r in rates} == {
        ('agents', 'loss_objective', 0), ('agents', 'loss_critic', 0)}
    assert all(math.isclose(r['lr'], spec['learning_rate'], rel_tol=1e-12) for r in rates)
    if checkpoint_state is not None:
        gae=checkpoint_state['epoch_gae']
        assert gae['refresh_gae_each_epoch']==spec['refresh_gae_each_epoch']
        assert gae['kl_early_stopping'] is False
        batches=frames//4096
        assert gae['totals']==dict(completed_batches=batches,initial_gae_calls=batches,
            refresh_calls=batches*14 if spec['refresh_gae_each_epoch'] else 0,
            epoch_records=batches*15,actor_steps=batches*60,critic_steps=batches*60)
        assert gae['last_batch']['environment_steps']==frames
        state = checkpoint_state['loss_agents']
        assert float(state[setting['gamma_state_key']]) == rounded(spec['gamma'])
        assert float(state[setting['lambda_state_key']]) == rounded(spec['gae_lambda'])
        assert float(state['entropy_coeff']) == rounded(spec['entropy_coef'])
        assert float(state['clip_epsilon']) == rounded(spec['clip_epsilon'])

class TrainingInvariantCallback(Callback):
    def __init__(self, spec):
        super().__init__()
        self.spec = dict(spec)

    def optimizer_rates(self):
        return [dict(group=group, optimizer=name, param_group=i, lr=float(p['lr']))
                for group, optimizers in self.experiment.optimizers.items()
                for name, optimizer in optimizers.items()
                for i, p in enumerate(optimizer.param_groups)]

    def loss_settings(self):
        result = []
        for group, loss in self.experiment.losses.items():
            est = loss.value_estimator
            buffers = dict(loss.named_buffers())
            gamma_keys = [k for k, v in buffers.items() if v is est.gamma]
            lambda_keys = [k for k, v in buffers.items() if v is est.lmbda]
            assert len(gamma_keys) == len(lambda_keys) == 1
            result.append(dict(group=group, estimator=type(est).__name__,
                gamma=float(est.gamma), gae_lambda=float(est.lmbda),
                entropy_coef=float(loss.entropy_coeff), clip_epsilon=float(loss.clip_epsilon),
                normalize_actor_advantages=bool(loss.normalize_actor_advantages),
                normalize_advantage=bool(loss.normalize_advantage),
                average_gae=bool(est.average_gae),
                gamma_state_key=gamma_keys[0], lambda_state_key=lambda_keys[0]))
        return result

    def verify(self):
        assert self.experiment.refresh_gae_each_epoch==self.spec['refresh_gae_each_epoch']
        assert getattr(self.experiment,'kl_threshold',None) is None
        assert self.experiment.config.gamma == self.spec['gamma']
        assert self.experiment.config.lr == self.spec['learning_rate']
        settings = self.loss_settings()
        for setting in settings:
            assert setting['estimator'] == 'GAE'
            assert setting['average_gae'] is False
            assert setting['normalize_advantage'] is False
            assert setting['normalize_actor_advantages'] == self.spec['normalize_actor_advantages']
            for key in ('gamma', 'gae_lambda', 'entropy_coef', 'clip_epsilon'):
                assert setting[key] == rounded(self.spec[key])
        rates = self.optimizer_rates()
        assert rates and all(math.isclose(r['lr'], self.spec['learning_rate'], rel_tol=1e-12) for r in rates)

    def on_setup(self):
        for loss in self.experiment.losses.values():
            loss.normalize_actor_advantages = self.spec['normalize_actor_advantages']
        self.verify()

    def record(self, phase):
        self.verify()
        exp = self.experiment
        records = [dict(iteration=exp.n_iters_performed, environment_steps=exp.total_frames,
                        phase=phase, **setting) for setting in self.loss_settings()]
        append_csv(exp.folder_name / 'training_invariants.csv', records, list(records[0]))
        records = [dict(iteration=exp.n_iters_performed, environment_steps=exp.total_frames,
                        phase=phase, **r) for r in self.optimizer_rates()]
        append_csv(exp.folder_name / 'learning_rate.csv', records, list(records[0]))

    def on_batch_collected(self, batch):
        self.record('before_update')

    def on_train_end(self, training_td, group):
        self.record('after_update')

    def on_state_dict(self, state_dict):
        self.verify()
        state_dict['training_invariants'] = dict(spec=self.spec, frames=self.experiment.total_frames,
            loss_settings=self.loss_settings(), optimizer_rates=self.optimizer_rates())


        state_dict["epoch_gae"]=self.experiment.gae_state()
