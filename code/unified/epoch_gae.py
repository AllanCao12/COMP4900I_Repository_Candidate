"""Refresh GAE on intact collected time sequences before each PPO epoch."""
import hashlib
import inspect
import torch
from benchmarl.experiment import Experiment
from benchmarl.algorithms import Mappo
from robust_balance.logging import append_csv

NATIVE_SOURCES={name:inspect.getsource(method) for name,method in {
    'optimizer_loop':Experiment._optimizer_loop,'collection_loop':Experiment._collection_loop,
    'mappo_process_batch':Mappo.process_batch}.items()}
NATIVE_HASHES={name:hashlib.sha256(source.encode()).hexdigest() for name,source in NATIVE_SOURCES.items()}

class EpochGAEExperiment(Experiment):
    """Use native initial GAE for epoch 1; refresh full trajectories for 2..15.

    Collection and all actor/critic optimizer steps remain native. Refresh only
    detached advantage, value target, and value caches in existing buffer leaves.
    No minibatch sampling, buffer extension, reshuffling or action sampling occurs
    during refresh. Retain true episode boundaries and rollout-tail bootstrapping.
    """
    def __init__(self,*args,refresh_gae_each_epoch=True,**kwargs):
        self.refresh_gae_each_epoch=bool(refresh_gae_each_epoch)
        self._trajectories={}
        self._epoch_batches={}
        self.gae_totals=dict(completed_batches=0,initial_gae_calls=0,refresh_calls=0,
            epoch_records=0,actor_steps=0,critic_steps=0)
        super().__init__(*args,**kwargs)
        if not self.on_policy or self.algorithm.has_rnn or self.algorithm.minibatch_advantage:
            raise ValueError('Requires feed-forward on-policy PPO and full-batch GAE')
        if set(self.train_group_map)!={'agents'}:
            raise ValueError('This experiment audits one shared agent group')

    def _on_batch_collected(self,batch):
        super()._on_batch_collected(batch)
        if self.refresh_gae_each_epoch:
            self._trajectories={group:batch.exclude(*self._get_excluded_keys(group)).detach().clone().to(self.config.train_device)
                for group in self.train_group_map}

    @staticmethod
    def _derived_keys(loss):
        return [loss.tensor_keys.advantage,loss.tensor_keys.value_target,
                loss.tensor_keys.value,('next',*loss.tensor_keys.value)]

    @torch.no_grad()
    def recompute_full_trajectory(self,group):
        """Always start from immutable collected states/rewards/old log probs."""
        data=self._trajectories[group].clone()
        if data.batch_dims!=2: raise ValueError(f'Expected [env,time], got {data.batch_size}')
        loss=self.losses[group]
        data=data.exclude(*self._derived_keys(loss))
        result=self.algorithm.process_batch(group,data)
        assert result.batch_size==self._trajectories[group].batch_size
        for key in self._derived_keys(loss):
            tensor=result.get(key,None)
            if tensor is not None:
                assert not tensor.requires_grad and torch.isfinite(tensor).all(),key
        return result

    @torch.no_grad()
    def refresh_buffer_targets(self,group):
        """Copy only derived targets; preserve the without-replacement sampler."""
        updated=self.recompute_full_trajectory(group).reshape(-1)
        stored=self.replay_buffers[group][:]
        loss=self.losses[group]
        assert stored.batch_size==updated.batch_size
        # These checks also verify the original env/time-to-storage ordering.
        for key in (loss.tensor_keys.action,loss.tensor_keys.sample_log_prob):
            assert torch.equal(stored[key],updated[key]),f'Collected data changed: {key}'
        differences={}
        for label,key in [('advantage',loss.tensor_keys.advantage),('value_target',loss.tensor_keys.value_target)]:
            differences[label]=float((stored[key]-updated[key]).abs().mean())
        for key in self._derived_keys(loss):
            value=updated.get(key,None)
            if value is not None:
                assert key in stored.keys(True,True),key
                stored[key].copy_(value)
        # Slices must write through to the actual storage, not a sampled copy.
        check=self.replay_buffers[group][:]
        for key in (loss.tensor_keys.advantage,loss.tensor_keys.value_target):
            assert torch.equal(check[key],updated[key]),f'Target write did not reach buffer: {key}'
        return differences

    def _ensure_epoch_batch(self,group):
        state=self._epoch_batches.get(group)
        if state is None or state['frames']!=self.total_frames:
            if state is not None: assert state['finished']
            count=-(-self.config.train_batch_size(self.on_policy)//self.config.train_minibatch_size(self.on_policy))
            epochs=self.config.n_optimizer_steps(self.on_policy)
            state=dict(frames=self.total_frames,loops=0,minibatches_per_epoch=count,epochs=epochs,
                refresh_calls=0,epoch_records=0,finished=False)
            self._epoch_batches[group]=state
            self.gae_totals['initial_gae_calls']+=1
        return state

    @torch.no_grad()
    def _before_epoch(self,group,state):
        epoch=state['loops']//state['minibatches_per_epoch']+1
        delta=dict(advantage=0.,value_target=0.)
        refreshed=self.refresh_gae_each_epoch and epoch>1
        if refreshed:
            delta=self.refresh_buffer_targets(group)
            state['refresh_calls']+=1
            self.gae_totals['refresh_calls']+=1
        data=self.replay_buffers[group][:]
        loss=self.losses[group]
        advantage,target=data[loss.tensor_keys.advantage],data[loss.tensor_keys.value_target]
        assert not advantage.requires_grad and not target.requires_grad
        assert torch.isfinite(advantage).all() and torch.isfinite(target).all()
        shape=(list(self._trajectories[group].batch_size) if self.refresh_gae_each_epoch else
            [self.config.n_envs_per_worker(self.on_policy),self.config.collected_frames_per_batch(self.on_policy)//self.config.n_envs_per_worker(self.on_policy)])
        assert len(shape)==2 and shape[0]*shape[1]==data.numel()
        row=dict(iteration=self.n_iters_performed,environment_steps=self.total_frames,group=group,
            epoch=epoch,refresh_gae_each_epoch=self.refresh_gae_each_epoch,
            gae_source='current_critic_refresh' if refreshed else ('native_initial' if epoch==1 else 'reuse_initial'),
            trajectory_envs=shape[0],trajectory_steps=shape[1],trajectory_frames=data.numel(),
            critic_updates_before_epoch=self.gae_totals['critic_steps'],
            advantage_mean=float(advantage.mean()),advantage_std=float(advantage.std(unbiased=False)),
            value_target_mean=float(target.mean()),advantage_mean_abs_change=delta['advantage'],
            value_target_mean_abs_change=delta['value_target'],targets_detached=True)
        append_csv(self.folder_name/'gae_epochs.csv',[row],list(row))
        state['epoch_records']+=1
        self.gae_totals['epoch_records']+=1
        return refreshed

    def _optimizer_loop(self,group):
        state=self._ensure_epoch_batch(group)
        if state['loops']%state['minibatches_per_epoch']==0: self._before_epoch(group,state)
        result=super()._optimizer_loop(group)
        state['loops']+=1
        self.gae_totals['actor_steps']+=1
        self.gae_totals['critic_steps']+=1
        if state['loops']==state['epochs']*state['minibatches_per_epoch']:
            assert state['epoch_records']==state['epochs']
            assert state['refresh_calls']==(state['epochs']-1 if self.refresh_gae_each_epoch else 0)
            state['finished']=True
            self.gae_totals['completed_batches']+=1
            summary=dict(iteration=self.n_iters_performed,environment_steps=self.total_frames,group=group,
                refresh_gae_each_epoch=self.refresh_gae_each_epoch,epoch_records=state['epoch_records'],
                initial_gae_calls=1,refresh_calls=state['refresh_calls'],
                actor_steps=state['loops'],critic_steps=state['loops'])
            append_csv(self.folder_name/'gae_batches.csv',[summary],list(summary))
            self.last_gae_batch=summary
        return result

    def gae_state(self):
        return dict(refresh_gae_each_epoch=self.refresh_gae_each_epoch,kl_early_stopping=False,
            timing='native initial before epoch 1; full [env,time] refresh before epochs 2..15',
            target_policy='refresh detached advantages and value targets with current critic; old action/log_prob fixed',
            native_source_sha256=NATIVE_HASHES,totals=dict(self.gae_totals),
            last_batch=getattr(self,'last_gae_batch',None))
