"""Frozen COMPAS clipping loop adapted only for four LFR policy destinations.

Sampling, gradients, normalization, calibrated noise, epochs and RNG behavior
match the original clipping loop. No private RNG state is published.
"""
import json
import os
import platform
import random
import time
import traceback

import numpy as np
import pandas as pd
import torch
import opacus
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
from opacus import PrivacyEngine
from opacus.data_loader import DPDataLoader
from opacus.validators import ModuleValidator

from .baseline import ROOT, make_model
from .controlled_data import digest, json_write, sha
from .controlled_training import clean, state_hash
from .compas_baselines import evaluate, read, folder as baseline_folder
from .compas_lfr_mlp import OUT, POLICIES, METHODS, SEEDS, run_folder


def run_one(config, protocol, arrays, manifest, method, seed, policy):
    c = 2.
    if policy not in POLICIES or method not in METHODS or seed not in SEEDS or config['max_grad_norm'] != 2.:
        raise ValueError("Train only the approved four-policy C2 grid")
    output = run_folder(policy, method, seed)
    plan = protocol['privacy_plans'][f'{c:g}']
    output.mkdir(parents=True, exist_ok=True)
    signature = digest(dict(protocol_sha256=sha(OUT/'protocol.json'), method=method, seed=seed, clipping_norm=c, representation=policy))
    if (output/'summary.json').exists():
        result = read(output/'summary.json')
        assert result['run_signature'] == signature
        for name, checksum in result['output_sha256'].items():
            assert sha(output/name) == checksum, name
        if method.startswith('dp_'):
            journal = read(output/'private_attempt.json')
            assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(output/'summary.json')
        print(f'SKIP {policy}/C={c:g}/{method}/seed_{seed}', flush=True)
        return
    private = method.startswith('dp_')
    if private and (output/'private_attempt.json').exists():
        raise RuntimeError('Interrupted/reserved private attempt requires review; never silently retry')
    marker = output/'.running'
    with marker.open('x') as handle:
        json.dump(dict(pid=os.getpid(), started=time.time()), handle)
    if private:
        json_write(output/'private_attempt.json', dict(status='reserved', method=method, model_seed=seed, clipping_norm=c, representation=policy,
            planned_full_schedule_bound=plan, private_rng_exported=False))
    started = time.perf_counter()
    try:
        x, meta = arrays['train']
        dev_x, dev_meta = arrays['development']
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)
        torch.set_num_threads(config['cpu_threads'])
        model = make_model(x.shape[1], config['hidden_sizes'])
        ModuleValidator.validate(model, strict=True)
        initial_hash = state_hash(model)
        optimizer = torch.optim.SGD(model.parameters(), lr=config['learning_rate'], momentum=0.)
        sampling = torch.Generator()
        if private:
            sampling.seed()
        else:
            sampling.manual_seed(seed if method == 'sgd' else seed+100000)
        loader = DataLoader(TensorDataset(torch.from_numpy(x), torch.tensor(meta.Y.to_numpy(), dtype=torch.float32)),
            batch_size=config['batch_size'], shuffle=True, generator=sampling)
        q = 1/len(loader)
        expected_batch = int(len(meta)*q)
        engine = None
        if private or method == 'poisson_clipped':
            engine = PrivacyEngine(accountant='rdp', secure_mode=False)
            noise_rng = None
            if private:
                noise_rng = torch.Generator()
                noise_rng.seed()
            model, optimizer, loader = engine.make_private(module=model, optimizer=optimizer, data_loader=loader,
                noise_multiplier=plan['noise_multiplier'] if private else 0.,
                max_grad_norm=c, poisson_sampling=True, noise_generator=noise_rng)
            assert loader.sample_rate == q and optimizer.expected_batch_size == expected_batch
        elif method == 'poisson_unclipped':
            loader = DPDataLoader.from_data_loader(loader, generator=sampling)
            assert loader.sample_rate == q
        assert len(loader) == 25 and expected_batch == 123
        dev_tensor, dev_y = torch.from_numpy(dev_x), torch.tensor(dev_meta.Y.to_numpy(), dtype=torch.float32)
        history, steps = [], 0
        print(f'START C={c:g}/{method}/seed_{seed}: 3086 train, 15 inputs, 20 epochs', flush=True)
        for epoch in range(1, config['epochs']+1):
            model.train()
            for xb, yb in loader:
                optimizer.zero_grad()
                logits = model(xb).squeeze(1)
                if method == 'poisson_unclipped':
                    loss = nn.functional.binary_cross_entropy_with_logits(logits, yb, reduction='sum')/expected_batch
                else:
                    loss = nn.functional.binary_cross_entropy_with_logits(logits, yb) if len(yb) else logits.sum()
                assert torch.isfinite(loss)
                loss.backward()
                if steps == 0 and engine is not None:
                    assert all(hasattr(parameter, 'grad_sample') for parameter in model.parameters())
                optimizer.step()
                steps += 1
            model.eval()
            with torch.no_grad():
                logits = model(dev_tensor).squeeze(1)
                scores = logits.sigmoid().numpy()
                bce = nn.functional.binary_cross_entropy_with_logits(logits, dev_y).item()
            epsilon = engine.get_epsilon(plan['delta']) if private else None
            history.append(dict(epoch=epoch, steps=steps, epsilon=epsilon, development_bce=bce,
                development_accuracy=float((dev_meta.Y.to_numpy() == (scores >= .5)).mean())))
            pd.DataFrame(history).to_csv(output/'history.csv', index=False)
            if epoch in [1, 5, 10, 15, 20]:
                print(f'  epoch {epoch}: accuracy={history[-1]["development_accuracy"]:.5f}', flush=True)
        assert steps == 500
        accounted = sum(item[2] for item in engine.accountant.history) if engine is not None else 0
        if engine is not None:
            assert accounted == steps
        if private:
            assert abs(epsilon-1.) <= .001
            np.testing.assert_allclose(epsilon, plan['epsilon'], atol=1e-12)
        overall, groups, gaps = evaluate(dev_meta, scores)
        overall['bce'] = bce
        groups.to_csv(output/'group_metrics.csv', index=False)
        predictions = dev_meta.copy()
        predictions['score'], predictions['prediction'] = scores, (scores >= .5).astype(int)
        predictions.to_csv(output/'development_predictions.csv', index=False)
        checkpoint = model._module if engine is not None else model
        if method != 'sgd':
            baseline = read(baseline_folder('sgd', seed)/'summary.json')
            assert initial_hash == baseline['initialization_sha256']
        torch.save(dict(state_dict=checkpoint.state_dict(), initialization_sha256=initial_hash,
            model_seed=seed, feature_signature=manifest['feature_signature'],
            accountant_state=engine.accountant.state_dict() if private else None), output/'model.pt')
        result = clean(dict(completed=True, task='COMPAS', method=method, model_seed=seed, representation=policy,
            run_signature=signature, protocol_sha256=sha(OUT/'protocol.json'), initialization_sha256=initial_hash,
            data_signature=manifest['data_signature'], feature_signature=manifest['feature_signature'],
            n_train=len(meta), n_development=len(dev_meta), input_dimension=15, epochs=20, steps=steps,
            accounted_steps=accounted, sampling='shuffled without replacement' if method == 'sgd' else 'Poisson',
            sample_rate=q if method != 'sgd' else None, expected_batch_normalizer=expected_batch if method != 'sgd' else None,
            clipping_norm=c if engine is not None else None, noise_multiplier=optimizer.noise_multiplier if private else 0.,
            epsilon=epsilon if private else None, delta=plan['delta'] if private else None,
            target_epsilon=1. if private else None, private_training_mechanism=private, non_private_control=not private,
            private_sampling_noise_rng_exported=False, secure_mode=False if private else None,
            evaluation='development_only', test_evaluated=False, selection='fixed_final_epoch',
            overall=overall, gaps=gaps, seconds=time.perf_counter()-started,
            environment=dict(python=platform.python_version(), torch=torch.__version__, opacus=opacus.__version__),
            output_sha256={name: sha(output/name) for name in ['model.pt', 'history.csv', 'group_metrics.csv', 'development_predictions.csv']}))
        json_write(output/'summary.json', result)
        if private:
            journal = read(output/'private_attempt.json')
            journal.update(status='completed', actual_epsilon=epsilon, actual_delta=result['delta'],
                completed_steps=steps, summary_sha256=sha(output/'summary.json'))
            json_write(output/'private_attempt.json', journal)
        print(f'DONE {policy}/C={c:g}/{method}/seed_{seed}: {result["seconds"]:.1f}s', flush=True)
    except Exception as error:
        json_write(output/'failure.json', dict(error=str(error), traceback=traceback.format_exc()))
        if private:
            journal = read(output/'private_attempt.json')
            journal['status'] = 'interrupted_or_failed_no_silent_retry'
            json_write(output/'private_attempt.json', journal)
        raise
    finally:
        marker.unlink(missing_ok=True)
