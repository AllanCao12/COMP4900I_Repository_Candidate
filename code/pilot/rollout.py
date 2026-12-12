"""500-step rollout extracted from the archived pilot (simulation logic unchanged)."""
import hashlib, time
from dataclasses import replace
import torch
from robust_balance.evaluate import RobustBalanceEnv

def sim(policy, cfg, row, cap, render=False):
    env=RobustBalanceEnv(replace(cfg,max_steps=cap,num_envs=1,device='cpu',evaluation_probability=0.0))
    try:
        ob=env.reset(seed=int(row['episode_seed']),freeze_seed=int(row['freeze_seed']))
        g=env.vmas.scenario
        digest=hashlib.sha256()
        track=[]
        prefix=None
        for step in range(1,cap+1):
            with torch.inference_mode():
                act=policy(ob.actor)
            tr=env.step(act)
            ob=tr.observation
            pkg=g.package.state.pos[0]
            goal=g.package.goal.state.pos[0]
            if step<=450:
                for ten in (ob.actor,act,pkg,goal,tr.team_reward):
                    digest.update(ten.detach().contiguous().numpy().tobytes())
            tilt = float(g.line.state.rot.reshape(-1)[0])
            track.append((step,float((pkg-goal).norm()),float(pkg[0]-goal[0]),float(pkg[1]-goal[1]),tilt))
            if step==450:
                prefix=float(env.episode_return.item())
            if render:
                env.render(mode='human')
                time.sleep(1/30)
            if tr.done.item():
                result='failure' if tr.failure.item() else 'success' if tr.success.item() else 'timeout'
                return result,step,prefix,digest.hexdigest(),track,float(env.episode_return.item())
        raise AssertionError('episode did not end')
    finally:
        env.close()