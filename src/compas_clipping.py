"""Separate approved COMPAS C sweep; original baseline code/artifacts stay frozen."""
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
from .compas_baselines import (CONFIG as BASE_CONFIG, METHODS as BASE_METHODS, SEEDS, data, evaluate,
    read, check_protocol as check_base_protocol, folder as baseline_folder)

CONFIG = ROOT/'configs/compas_clipping.json'
OUT = ROOT/'results/compas_clipping'
NORMS = [.5, 1., 2., 5.]
METHODS = ['poisson_clipped', 'dp_epsilon_1']
NEW_NORMS = [.5, 2., 5.]


def validate(config):
    fixed = dict(status='approved_COMPAS_phase2_clipping', training_authorized=True, datasets=['COMPAS'],
        output_dir='results/compas_clipping', base_config='configs/compas_baselines.json',
        base_protocol='results/compas_baselines/protocol.json', base_results='results/compas_baselines',
        clipping_norms=NORMS, reuse_clipping_norm=1., methods=METHODS, seeds=SEEDS, epsilon=1.,
        expected_new_models=30, expected_new_private_releases=15, reuse_baselines=['sgd', 'poisson_unclipped'],
        evaluation_split='development', calibration_fitting_authorized=False, test_evaluation_authorized=False,
        diabetes130_training_authorized=False, headline_races=['African-American', 'Caucasian'], private_rng_exported=False,
        prior_composition='results/compas_baselines/aggregate/privacy_composition.json')
    for key, value in fixed.items():
        if config.get(key) != value:
            raise ValueError(f'Outside approved COMPAS clipping scope: {key}')
    base = read(BASE_CONFIG)
    check_base_protocol(base)
    return base


def norm_name(c):
    return f'c_{c:g}'.replace('.', 'p')


def new_folder(c, method, seed):
    return OUT/norm_name(c)/'runs'/method/f'seed_{seed}'


def path_for(c, method, seed):
    if c == 1. or method in ['sgd', 'poisson_unclipped']:
        return baseline_folder(method, seed)
    return new_folder(c, method, seed)


def privacy_bound(base_plan, c):
    return dict(base_plan, clipping_norm=c, noise_std_on_clipped_sum=base_plan['noise_multiplier']*c,
        noise_std_on_normalized_gradient=base_plan['noise_multiplier']*c/base_plan['expected_batch_normalizer'])


def prepare(config):
    base = validate(config)
    parent = read(ROOT/config['base_protocol'])
    arrays, manifest = data()
    assert read(ROOT/'results/compas_baselines/delivery_validation.json')['passed']
    assert read(ROOT/'results/compas_baselines/resume_validation.json')['passed']
    own_sources = ['configs/compas_clipping.json', 'src/compas_clipping.py', 'src/compas_clipping_analysis.py',
        'scripts/run_compas_clipping.py', 'scripts/verify_compas_clipping.py', 'scripts/restore_compas_protocol_config.py']
    sources = list(parent['source_sha256'])+own_sources
    references = {}
    for seed in SEEDS:
        for method in BASE_METHODS:
            folder = baseline_folder(method, seed)
            summary = read(folder/'summary.json')
            assert summary['completed'] and summary['selection'] == 'fixed_final_epoch'
            assert summary['feature_signature'] == manifest['feature_signature']
            for name, expected in summary['output_sha256'].items():
                assert sha(folder/name) == expected
                references[(folder/name).relative_to(ROOT).as_posix()] = expected
            references[(folder/'summary.json').relative_to(ROOT).as_posix()] = sha(folder/'summary.json')
            if method.startswith('dp_'):
                journal = read(folder/'private_attempt.json')
                assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(folder/'summary.json')
                references[(folder/'private_attempt.json').relative_to(ROOT).as_posix()] = sha(folder/'private_attempt.json')
    protocol = dict(task='COMPAS', config=config, base_training_config=base, parent_protocol_sha256=sha(ROOT/config['base_protocol']),
        source_sha256={name: sha(ROOT/name) for name in sorted(set(sources))},
        reused_reference_files=references, manifest=manifest,
        privacy_plans={f'{c:g}': privacy_bound(parent['privacy_plan'], c) for c in NORMS},
        prior_composition=read(ROOT/config['prior_composition']), evaluation='development_only',
        n_train=len(arrays['train'][1]), n_development=len(arrays['development'][1]),
        expected_new_models=30, expected_new_private_releases=15,
        original_protocol_and_code_preserved=True, test_evaluation=False, diabetes130_training=False,
        runtime_note='CLI restores only the historical baseline config LF/CRLF bytes before hash checks',
        training_loop='Separate static copy of Phase1 run_one; only norm, destination, signature, journal and private bound parameterized')
    if (OUT/'protocol.json').exists():
        assert read(OUT/'protocol.json') == protocol, 'Do not change a frozen clipping protocol'
        print('SKIP matching COMPAS clipping protocol.', flush=True)
        return
    previous = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
        if p.is_file() and not p.is_relative_to(OUT)}
    json_write(ROOT/'tmp/compas_clipping_prior_artifacts.json', previous)
    json_write(OUT/'protocol.json', protocol)
    print(f'Prepared 30 new COMPAS models/15 private attempts; preserved {len(previous)} earlier files.', flush=True)


def check_protocol(config):
    validate(config)
    protocol = read(OUT/'protocol.json')
    assert protocol['config'] == config
    for name, expected in protocol['source_sha256'].items():
        assert sha(ROOT/name) == expected, f'Frozen source differs: {name}'
    for name, expected in protocol['reused_reference_files'].items():
        assert sha(ROOT/name) == expected, f'Original baseline differs: {name}'
    return protocol


def train(config):
    protocol = check_protocol(config)
    arrays, manifest = data()
    base = protocol['base_training_config']
    for c in NEW_NORMS:
        for seed in SEEDS:
            for method in METHODS:
                run_one(dict(base, max_grad_norm=c), protocol, arrays, manifest, method, seed, c)


# The training function below retains the frozen Phase1 numerical loop.

def run_one(config, protocol, arrays, manifest, method, seed, c):
    if c not in NEW_NORMS or method not in METHODS or seed not in SEEDS:
        raise ValueError("Train only the approved new norms/methods/seeds; reuse C1")
    output = new_folder(c, method, seed)
    plan = protocol['privacy_plans'][f'{c:g}']
    output.mkdir(parents=True, exist_ok=True)
    signature = digest(dict(protocol_sha256=sha(OUT/'protocol.json'), method=method, seed=seed, clipping_norm=c))
    if (output/'summary.json').exists():
        result = read(output/'summary.json')
        assert result['run_signature'] == signature
        for name, checksum in result['output_sha256'].items():
            assert sha(output/name) == checksum, name
        if method.startswith('dp_'):
            journal = read(output/'private_attempt.json')
            assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(output/'summary.json')
        print(f'SKIP completed C={c:g}/{method}/seed_{seed}', flush=True)
        return
    private = method.startswith('dp_')
    if private and (output/'private_attempt.json').exists():
        raise RuntimeError('Interrupted/reserved private attempt requires review; never silently retry')
    marker = output/'.running'
    with marker.open('x') as handle:
        json.dump(dict(pid=os.getpid(), started=time.time()), handle)
    if private:
        json_write(output/'private_attempt.json', dict(status='reserved', method=method, model_seed=seed, clipping_norm=c,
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
        result = clean(dict(completed=True, task='COMPAS', method=method, model_seed=seed,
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
        print(f'DONE C={c:g}/{method}/seed_{seed}: {result["seconds"]:.1f}s', flush=True)
    except Exception as error:
        json_write(output/'failure.json', dict(error=str(error), traceback=traceback.format_exc()))
        if private:
            journal = read(output/'private_attempt.json')
            journal['status'] = 'interrupted_or_failed_no_silent_retry'
            json_write(output/'private_attempt.json', journal)
        raise
    finally:
        marker.unlink(missing_ok=True)
