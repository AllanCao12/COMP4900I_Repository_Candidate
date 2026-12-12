"""Set the requested actor normalization once; audit the real loss and optimizers."""
import math
import torch
from benchmarl.experiment.callback import Callback
from robust_balance.logging import append_csv

def invariant_spec(key):
    if key not in ('e64_t64','e32_t128'): raise ValueError(key)
    envs,steps={'e64_t64':(64,64),'e32_t128':(32,128)}[key]
    return dict(gamma=.99,gae_lambda=.95,entropy_coef=.005,learning_rate=.0003,
        normalize_actor_advantages=False,clip_epsilon=.2,num_envs=envs,rollout_steps=steps,collected_frames=4096)

def rounded(value):
    return torch.tensor(value, dtype=torch.float32).item()

def verify_loss_invariants(saved, spec, frames, checkpoint_state=None):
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
        state = checkpoint_state['loss_agents']
        assert float(state[setting['gamma_state_key']]) == rounded(spec['gamma'])
        assert float(state[setting['lambda_state_key']]) == rounded(spec['gae_lambda'])
        assert float(state['entropy_coeff']) == rounded(spec['entropy_coef'])
        assert float(state['clip_epsilon']) == rounded(spec['clip_epsilon'])

class LossInvariantCallback(Callback):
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


"""Read-only hooks audit intact rollout GAE and actual Adam step counts."""
# This file is appended to the frozen loss-settings callback by prepare.py.
class TrainingInvariantCallback(LossInvariantCallback):
    def __init__(self,spec,keep_last_gae=False):
        super().__init__(spec)
        self.keep_last_gae=keep_last_gae
        self.last_gae_output=None
        self.totals=dict(collected_batches=0,gae_calls=0,completed_batches=0,
            actor_optimizer_steps=0,critic_optimizer_steps=0)
        self._pending=None
        self._batch_gae_calls=0
        self.last_gae_summary=None

    def verify(self):
        super().verify()
        exp=self.experiment
        assert exp.config.on_policy_n_envs_per_worker==self.spec['num_envs']
        assert exp.config.on_policy_collected_frames_per_batch==self.spec['collected_frames']==4096
        assert self.spec['num_envs']*self.spec['rollout_steps']==4096
        assert exp.config.on_policy_n_minibatch_iters==self.spec.get('ppo_epochs',15) and exp.config.on_policy_minibatch_size==self.spec.get('minibatch_size',1024)
        assert exp.algorithm.minibatch_advantage is False
        assert getattr(exp,'refresh_gae_each_epoch',False) is False
        assert getattr(exp,'kl_threshold',None) is None

    def on_setup(self):
        super().on_setup()
        assert set(self.experiment.train_group_map)=={'agents'}
        self._handles=[]
        for group,loss in self.experiment.losses.items():
            estimator=loss.value_estimator
            def before(module,inputs,group=group): self._gae_before(module,inputs,group)
            def after(module,inputs,output,group=group): self._gae_after(module,inputs,output,group)
            self._handles.extend([estimator.register_forward_pre_hook(before),estimator.register_forward_hook(after)])

    def on_batch_collected(self,batch):
        self.verify()
        assert list(batch.batch_size)==[self.spec['num_envs'],self.spec['rollout_steps']]
        assert batch.numel()==4096 and self._pending is None
        assert self.totals['collected_batches']==self.totals['completed_batches']
        self.totals['collected_batches']+=1
        self._batch_gae_calls=0
        super().on_batch_collected(batch)

    def _gae_before(self,module,inputs,group):
        data=inputs[0]
        assert list(data.batch_size)==[self.spec['num_envs'],self.spec['rollout_steps']]
        assert module._get_time_dim(None,data)==1
        assert self._pending is None and self._batch_gae_calls==0
        assert not torch.is_grad_enabled()
        self._pending={key:data[key].detach().clone() for key in [
            (group,'action'),(group,'log_prob'),('next',group,'actor_loss_mask')]}

    def _gae_after(self,module,inputs,output,group):
        data=output
        assert list(data.batch_size)==[self.spec['num_envs'],self.spec['rollout_steps']]
        assert self._pending is not None
        for key,value in self._pending.items(): assert torch.equal(data[key],value),key
        advantage,target=data[module.tensor_keys.advantage],data[module.tensor_keys.value_target]
        assert list(advantage.shape)==[self.spec['num_envs'],self.spec['rollout_steps'],3,1]
        assert target.shape==advantage.shape
        assert not advantage.requires_grad and not target.requires_grad
        assert torch.isfinite(advantage).all() and torch.isfinite(target).all()
        self.totals['gae_calls']+=1;self._batch_gae_calls+=1
        exp=self.experiment
        row=dict(iteration=exp.n_iters_performed,environment_steps=exp.total_frames,group=group,
            num_envs=data.shape[0],rollout_steps=data.shape[1],collected_frames=data.numel(),
            gae_calls_this_batch=self._batch_gae_calls,gae_calls_total=self.totals['gae_calls'],
            time_dimension=1,targets_detached=True,old_actions_and_log_probs_unchanged=True,
            advantage_mean=float(advantage.mean()),advantage_std=float(advantage.std(unbiased=False)),
            value_target_mean=float(target.mean()),done_transitions=int(data['next','done'].sum()),
            terminated_transitions=int(data['next','terminated'].sum()))
        append_csv(exp.folder_name/'rollout_gae.csv',[row],list(row))
        self.last_gae_summary=row
        if self.keep_last_gae: self.last_gae_output=data.detach().clone()
        self._pending=None

    def actual_optimizer_steps(self):
        steps={}
        for name,opt in self.experiment.optimizers['agents'].items():
            counts={int(state['step']) for state in opt.state.values()}
            assert len(counts)==1,(name,counts)
            steps[name]=next(iter(counts))
        assert set(steps)=={'loss_objective','loss_critic'}
        return steps

    def on_train_end(self,training_td,group):
        assert self._batch_gae_calls==1 and self._pending is None
        per_batch=self.experiment.config.on_policy_n_minibatch_iters*(4096//self.experiment.config.on_policy_minibatch_size)
        expected=self.experiment.total_frames//4096*per_batch
        steps=self.actual_optimizer_steps()
        assert steps==dict(loss_objective=expected,loss_critic=expected),steps
        self.totals['completed_batches']+=1
        assert self.totals['completed_batches']==self.totals['collected_batches']==self.totals['gae_calls']
        self.totals['actor_optimizer_steps']=steps['loss_objective']
        self.totals['critic_optimizer_steps']=steps['loss_critic']
        row=dict(iteration=self.experiment.n_iters_performed,environment_steps=self.experiment.total_frames,
            num_envs=self.spec['num_envs'],rollout_steps=self.spec['rollout_steps'],collected_frames=4096,
            gae_calls_this_batch=1,actor_steps_this_batch=per_batch,critic_steps_this_batch=per_batch,
            actor_steps_total=steps['loss_objective'],critic_steps_total=steps['loss_critic'])
        append_csv(self.experiment.folder_name/'rollout_batches.csv',[row],list(row))
        super().on_train_end(training_td,group)

    def audit_state(self):
        return dict(num_envs=self.spec['num_envs'],rollout_steps=self.spec['rollout_steps'],
            collected_frames=4096,gae_frequency='once_per_collection_before_PPO_epochs',
            kl_early_stopping=False,refresh_gae_each_epoch=False,totals=dict(self.totals),
            last_gae=self.last_gae_summary)

    def on_state_dict(self,state_dict):
        super().on_state_dict(state_dict)
        state_dict['rollout_audit']=self.audit_state()

def verify_saved_invariants(saved,spec,frames,checkpoint_state=None):
    verify_loss_invariants(saved,spec,frames,checkpoint_state)
    if checkpoint_state is not None:
        audit=checkpoint_state['rollout_audit'];batches=frames//4096
        assert audit['num_envs']==spec['num_envs'] and audit['rollout_steps']==spec['rollout_steps']
        assert audit['collected_frames']==4096
        assert audit['gae_frequency']=='once_per_collection_before_PPO_epochs'
        assert audit['kl_early_stopping'] is False and audit['refresh_gae_each_epoch'] is False
        assert audit['totals']==dict(collected_batches=batches,gae_calls=batches,completed_batches=batches,
            actor_optimizer_steps=batches*spec.get('ppo_epochs',15)*(4096//spec.get('minibatch_size',1024)),critic_optimizer_steps=batches*spec.get('ppo_epochs',15)*(4096//spec.get('minibatch_size',1024)))
        assert audit['last_gae']['environment_steps']==frames
        assert audit['last_gae']['num_envs']==spec['num_envs'] and audit['last_gae']['rollout_steps']==spec['rollout_steps']
