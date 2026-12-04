"""COMPAS-only matched baselines; native group labels and no Census adapters."""
from itertools import product
import json
import math
import os
from pathlib import Path
import platform
import random
import time
import traceback

import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset
import opacus
from opacus import PrivacyEngine
from opacus.accountants import RDPAccountant
from opacus.accountants.utils import get_noise_multiplier
from opacus.data_loader import DPDataLoader
from opacus.validators import ModuleValidator
from sklearn.metrics import average_precision_score, roc_auc_score

from .baseline import ROOT, make_model
from .controlled_data import digest, json_write, sha
from .controlled_training import clean, gaps_from_frame, state_hash
from .metrics import binary_metrics

CONFIG = ROOT/'configs/compas_baselines.json'
OUT = ROOT/'results/compas_baselines'
METHODS = ['sgd', 'poisson_unclipped', 'poisson_clipped', 'dp_epsilon_1']
SEEDS = [42, 123, 285, 2026, 2027]
RACES = ['African-American', 'Asian', 'Caucasian', 'Hispanic', 'Native American', 'Other']
SEXES = ['Female', 'Male']
RATES = ['accuracy', 'balanced_accuracy', 'positive_rate', 'selection_rate', 'tpr', 'fpr', 'ppv', 'npv']
GAPS = ['accuracy_gap', 'independence', 'separation', 'sufficiency']


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def validate(config):
    fixed = dict(status='approved_COMPAS_phase1_baselines', datasets=['COMPAS'],
        output_dir='results/compas_baselines', training_authorized=True, development_evaluation_authorized=True,
        calibration_fitting_authorized=False, test_evaluation_authorized=False, seeds=SEEDS, methods=METHODS,
        hidden_sizes=[64, 32], epochs=20, batch_size=128, learning_rate=.05, momentum=0., threshold=.5,
        max_grad_norm=1., accountant='rdp', delta_rule='1 / (10 * n_train)', secure_mode=False, cpu_threads=4,
        loss='unweighted_BCEWithLogitsLoss', selection='fixed_final_epoch_no_early_stopping',
        headline_races=['African-American', 'Caucasian'], minimum_conditional_n=30,
        expected_models=20, expected_private_releases=5)
    for key, value in fixed.items():
        if config.get(key) != value:
            raise ValueError(f'Outside COMPAS Phase 1 scope: {key}')


def privacy_plan(config, n):
    q = 1/math.ceil(n/config['batch_size'])
    steps, delta = config['epochs']*math.ceil(n/config['batch_size']), 1/(10*n)
    sigma = get_noise_multiplier(target_epsilon=1., target_delta=delta, sample_rate=q,
        epochs=config['epochs'], accountant='rdp', epsilon_tolerance=.001)
    accountant = RDPAccountant()
    accountant.history = [(sigma, q, steps)]
    return dict(target_epsilon=1., epsilon=accountant.get_epsilon(delta), delta=delta,
        noise_multiplier=sigma, sample_rate=q, steps=steps, expected_batch_normalizer=int(n*q),
        clipping_norm=config['max_grad_norm'], noise_std_on_clipped_sum=sigma*config['max_grad_norm'])


def data():
    """Load train/development only; check other files by byte hashes, not labels."""
    folder = ROOT/'data/compas/processed'
    manifest = read(folder/'manifest.json')
    assert manifest['approved_definition'] == read(ROOT/'configs/compas.json')
    assert read(ROOT/'results/compas/data_audit/preparation_validation.json')['passed']
    for name, checksum in read(folder/'local_validation.json')['file_sha256'].items():
        assert sha(folder/name) == checksum, name
    for name, checksum in manifest['code_sha256'].items():
        assert sha(ROOT/name) == checksum
    receipt = read(ROOT/'results/compas/data_acquisition.json')
    assert sha(ROOT/receipt['raw_path']) == receipt['sha256'] == manifest['source_sha256']
    arrays = {}
    for role in ['train', 'development']:
        x = np.load(folder/f'X_{role}.npy', allow_pickle=False)
        meta = pd.read_csv(folder/f'metadata_{role}.csv')
        assert x.dtype == np.float32 and x.shape == (len(meta), 15) and np.isfinite(x).all()
        assert meta.Y.isin([0, 1]).all() and meta.row_id.is_unique
        arrays[role] = (x, meta)
    assert len(arrays['train'][1]) == 3086 and len(arrays['development'][1]) == 617
    assert set(arrays['train'][1].row_id).isdisjoint(arrays['development'][1].row_id)
    return arrays, manifest


def evaluate(meta, scores, threshold=.5):
    scores = np.asarray(scores)
    if scores.shape != (len(meta),) or not np.isfinite(scores).all() or ((scores < 0) | (scores > 1)).any():
        raise ValueError('One finite probability per person required')
    y, pred = meta.Y.to_numpy(), (scores >= threshold).astype(int)
    rows = []
    partitions = [('sex', [(sex, meta.sex.eq(sex)) for sex in SEXES]),
        ('race', [(race, meta.race.eq(race)) for race in RACES]),
        ('race_sex', [(race+' | '+sex, meta.race.eq(race) & meta.sex.eq(sex)) for race, sex in product(RACES, SEXES)])]
    for attribute, groups in partitions:
        for group, mask in groups:
            metrics = binary_metrics(y[mask], pred[mask])
            metrics.update(actual_positives=metrics['tp']+metrics['fn'], actual_negatives=metrics['tn']+metrics['fp'],
                predicted_positives=metrics['tp']+metrics['fp'], predicted_negatives=metrics['tn']+metrics['fn'],
                low_denominator=metrics['min_conditional_count'] < 30)
            rows.append(dict(attribute=attribute, group=group, **metrics))
    frame = pd.DataFrame(rows)
    gaps = {attribute: gaps_from_frame(block) for attribute, block in frame.groupby('attribute')}
    gaps['race_headline'] = gaps_from_frame(frame.loc[frame.attribute.eq('race') & frame.group.isin(['African-American', 'Caucasian'])])
    overall = binary_metrics(y, pred)
    overall.update(roc_auc=float(roc_auc_score(y, scores)), average_precision=float(average_precision_score(y, scores)))
    return overall, frame, gaps


def prepare(config):
    validate(config)
    arrays, manifest = data()
    sources = ['configs/compas_baselines.json', 'scripts/run_compas.py', 'scripts/verify_compas_baselines.py',
        'src/compas_baselines.py', 'src/baseline.py', 'src/metrics.py', 'src/controlled_training.py',
        'src/controlled_data.py', 'src/compas_data.py', 'configs/compas.json']
    protocol = dict(task='COMPAS', config=config, manifest=manifest, evaluation='development_only',
        privacy_plan=privacy_plan(config, len(arrays['train'][1])),
        source_sha256={name: sha(ROOT/name) for name in sources},
        prior_composition=read(ROOT/config['prior_composition']),
        checkpoint_selection='fixed final epoch; no tuning or early stopping',
        protected_label_semantics='original sex/race strings; no ESR or Census race codes',
        favorable_label=0, privacy_unit='one retained person', whole_repository_private=False)
    if (OUT/'protocol.json').exists():
        assert read(OUT/'protocol.json') == protocol, 'Preserve original protocol'
        print('SKIP matching frozen COMPAS protocol.', flush=True)
        return
    snapshot = {p.relative_to(ROOT).as_posix(): sha(p) for p in (ROOT/'results').rglob('*')
        if p.is_file() and not p.is_relative_to(OUT)}
    json_write(ROOT/'tmp/compas_baselines_prior_artifacts.json', snapshot)
    json_write(OUT/'protocol.json', protocol)
    print(f'Prepared 20 COMPAS models/5 private attempts; preserved {len(snapshot)} earlier files.', flush=True)


def check_protocol(config):
    validate(config)
    protocol = read(OUT/'protocol.json')
    assert protocol['config'] == config
    for name, checksum in protocol['source_sha256'].items():
        assert sha(ROOT/name) == checksum, f'Frozen source changed: {name}'
    return protocol


def folder(method, seed):
    return OUT/'runs'/method/f'seed_{seed}'


def run_one(config, protocol, arrays, manifest, method, seed):
    output = folder(method, seed)
    output.mkdir(parents=True, exist_ok=True)
    signature = digest(dict(protocol_sha256=sha(OUT/'protocol.json'), method=method, seed=seed))
    if (output/'summary.json').exists():
        result = read(output/'summary.json')
        assert result['run_signature'] == signature
        for name, checksum in result['output_sha256'].items():
            assert sha(output/name) == checksum, name
        if method.startswith('dp_'):
            journal = read(output/'private_attempt.json')
            assert journal['status'] == 'completed' and journal['summary_sha256'] == sha(output/'summary.json')
        print(f'SKIP completed {method}/seed_{seed}', flush=True)
        return
    private = method.startswith('dp_')
    if private and (output/'private_attempt.json').exists():
        raise RuntimeError('Interrupted/reserved private attempt requires review; never silently retry')
    marker = output/'.running'
    with marker.open('x') as handle:
        json.dump(dict(pid=os.getpid(), started=time.time()), handle)
    if private:
        json_write(output/'private_attempt.json', dict(status='reserved', method=method, model_seed=seed,
            planned_full_schedule_bound=protocol['privacy_plan'], private_rng_exported=False))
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
                noise_multiplier=protocol['privacy_plan']['noise_multiplier'] if private else 0.,
                max_grad_norm=1., poisson_sampling=True, noise_generator=noise_rng)
            assert loader.sample_rate == q and optimizer.expected_batch_size == expected_batch
        elif method == 'poisson_unclipped':
            loader = DPDataLoader.from_data_loader(loader, generator=sampling)
            assert loader.sample_rate == q
        assert len(loader) == 25 and expected_batch == 123
        dev_tensor, dev_y = torch.from_numpy(dev_x), torch.tensor(dev_meta.Y.to_numpy(), dtype=torch.float32)
        history, steps = [], 0
        print(f'START {method}/seed_{seed}: 3086 train, 15 inputs, 20 epochs', flush=True)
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
            epsilon = engine.get_epsilon(protocol['privacy_plan']['delta']) if private else None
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
            np.testing.assert_allclose(epsilon, protocol['privacy_plan']['epsilon'], atol=1e-12)
        overall, groups, gaps = evaluate(dev_meta, scores)
        overall['bce'] = bce
        groups.to_csv(output/'group_metrics.csv', index=False)
        predictions = dev_meta.copy()
        predictions['score'], predictions['prediction'] = scores, (scores >= .5).astype(int)
        predictions.to_csv(output/'development_predictions.csv', index=False)
        checkpoint = model._module if engine is not None else model
        if method != 'sgd':
            baseline = read(folder('sgd', seed)/'summary.json')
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
            clipping_norm=1. if engine is not None else None, noise_multiplier=optimizer.noise_multiplier if private else 0.,
            epsilon=epsilon if private else None, delta=protocol['privacy_plan']['delta'] if private else None,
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
        print(f'DONE {method}/seed_{seed}: {result["seconds"]:.1f}s', flush=True)
    except Exception as error:
        json_write(output/'failure.json', dict(error=str(error), traceback=traceback.format_exc()))
        if private:
            journal = read(output/'private_attempt.json')
            journal['status'] = 'interrupted_or_failed_no_silent_retry'
            json_write(output/'private_attempt.json', journal)
        raise
    finally:
        marker.unlink(missing_ok=True)


def train(config):
    protocol = check_protocol(config)
    arrays, manifest = data()
    for seed in SEEDS:
        for method in METHODS:
            run_one(config, protocol, arrays, manifest, method, seed)


def paired(frame, metrics, reference):
    keys = ['model_seed']+([key for key in ['attribute', 'group'] if key in frame])
    base = frame.loc[frame.method.eq(reference), keys+metrics]
    if base.duplicated(keys).any():
        raise ValueError('Duplicate baseline keys')
    parts = []
    for method, block in frame.loc[~frame.method.eq(reference)].groupby('method'):
        merged = block.merge(base, on=keys, suffixes=('', '_reference'), how='outer', indicator=True, validate='one_to_one')
        if not merged._merge.eq('both').all():
            raise ValueError('Incomplete matched seed/group comparison')
        rows = merged[keys].copy()
        rows['method'], rows['reference'] = method, reference
        for metric in metrics:
            rows[metric+'_change_pp'] = 100*(merged[metric]-merged[metric+'_reference'])
        parts.append(rows)
    return pd.concat(parts, ignore_index=True)


def long_summary(frame, keys, metrics):
    long = frame.melt(id_vars=keys, value_vars=metrics, var_name='metric', value_name='value')
    return long.groupby(keys+['metric'], dropna=False).value.agg(['mean', 'std', 'count']).reset_index()


def summarize(config):
    protocol = check_protocol(config)
    rows, groups = [], []
    for seed in SEEDS:
        for method in METHODS:
            summary = read(folder(method, seed)/'summary.json')
            assert summary['completed']
            row = dict(method=method, model_seed=seed, **summary['overall'])
            row.update({scope+'_'+name: value for scope, values in summary['gaps'].items() for name, value in values.items()})
            rows.append(row)
            block = pd.read_csv(folder(method, seed)/'group_metrics.csv')
            block.insert(0, 'model_seed', seed)
            block.insert(0, 'method', method)
            groups.append(block)
    seeds, group_seeds = pd.DataFrame(rows), pd.concat(groups, ignore_index=True)
    out = OUT/'aggregate'
    out.mkdir(exist_ok=True)
    seeds.to_csv(out/'seed_metrics.csv', index=False)
    group_seeds.to_csv(out/'group_seed_metrics.csv', index=False)
    metrics = RATES+['roc_auc', 'average_precision', 'bce']+[scope+'_'+name for scope in ['sex', 'race_headline'] for name in GAPS]
    long_summary(seeds, ['method'], metrics).to_csv(out/'metrics_mean_std.csv', index=False)
    long_summary(group_seeds, ['method', 'attribute', 'group'], RATES).to_csv(out/'group_metrics_mean_std.csv', index=False)
    for reference in ['sgd', 'poisson_unclipped', 'poisson_clipped']:
        pairs = paired(seeds, [m for m in metrics if m != 'bce'], reference)
        pairs.to_csv(out/f'paired_vs_{reference}_seed.csv', index=False)
        columns = [c for c in pairs if c.endswith('_change_pp')]
        long_summary(pairs, ['method', 'reference'], columns).to_csv(out/f'paired_vs_{reference}_mean_std.csv', index=False)
    gp = paired(group_seeds, RATES, 'sgd')
    gp.to_csv(out/'group_paired_vs_sgd_seed.csv', index=False)
    long_summary(gp, ['method', 'reference', 'attribute', 'group'], [m+'_change_pp' for m in RATES]).to_csv(out/'group_paired_vs_sgd_mean_std.csv', index=False)
    journals = list((OUT/'runs').rglob('private_attempt.json'))
    assert len(journals) == 5
    attempts = [read(path) for path in journals]
    prior = protocol['prior_composition']
    cost_epsilon = sum(j['planned_full_schedule_bound']['epsilon'] for j in attempts)
    cost_delta = sum(j['planned_full_schedule_bound']['delta'] for j in attempts)
    prior_count = prior['prior_private_models']+prior['new_private_attempts']
    json_write(out/'privacy_composition.json', dict(new_private_attempts=5,
        new_completed_private_models=sum(j['status'] == 'completed' for j in attempts), prior_private_models=prior_count,
        new_basic_composition_epsilon=cost_epsilon, new_basic_composition_delta=cost_delta,
        with_all_prior_training_epsilon=prior['with_all_prior_training_epsilon']+cost_epsilon,
        with_all_prior_training_delta=prior['with_all_prior_training_delta']+cost_delta,
        total_private_models_or_attempts=prior_count+len(attempts), all_reserved_or_failed_attempts_included=True,
        interpretation='Conservative joint-release bound; COMPAS is a separate population, not every prior person incurs this sum',
        whole_repository_private=False, public_auxiliary_assumption=True, private_rng_exported=False,
        test_model_evaluation=False, diabetes130_models_trained=0))
    print('Summarized all 20 COMPAS baselines and five private attempts.', flush=True)


def report(config):
    """Readable percent/pp tables and scientific plots from verified development CSVs."""
    check_protocol(config)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    out = OUT/'report_assets'
    out.mkdir(exist_ok=True)
    seeds = pd.read_csv(OUT/'aggregate/seed_metrics.csv')
    groups = pd.read_csv(OUT/'aggregate/group_seed_metrics.csv')
    labels = ['SGD', 'Poisson', 'Clipped', 'DP eps=1']
    columns = ['accuracy', 'balanced_accuracy', 'roc_auc', 'average_precision', 'selection_rate', 'tpr', 'fpr']
    columns += [scope+'_'+metric for scope in ['sex', 'race_headline'] for metric in GAPS]
    table = seeds.groupby('method')[columns].agg(['mean', 'std']).reindex(METHODS)*100
    table.columns = [metric+('_mean_pct_or_pp' if stat == 'mean' else '_sd_pp') for metric, stat in table.columns]
    table.to_csv(out/'report_summary.csv')
    absolute = groups.groupby(['method', 'attribute', 'group'])[RATES].agg(['mean', 'std', 'count'])*1.
    absolute.columns = [metric+'_'+stat for metric, stat in absolute.columns]
    support = groups.groupby(['method', 'attribute', 'group'])[['n', 'actual_positives', 'actual_negatives']].first()
    absolute = support.join(absolute)
    absolute.to_csv(out/'absolute_group_rates.csv')
    plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8))
    for ax, metric, title in zip(axes, ['accuracy', 'sex_separation', 'race_headline_separation'],
            ['Accuracy (%)', 'Sex separation (pp)', 'Black–White separation (pp)']):
        values = seeds.groupby('method')[metric].agg(['mean', 'std']).reindex(METHODS)*100
        ax.bar(range(4), values['mean'], yerr=values['std'], capsize=4, color=['#355c7d', '#739b9a', '#bc9a58', '#b65b50'])
        ax.set(xticks=range(4), xticklabels=labels, title=title)
        ax.tick_params(axis='x', labelrotation=20)
        ax.grid(axis='y', alpha=.2)
        ax.set_axisbelow(True)
    fig.suptitle('COMPAS: controlled baseline comparison, five seeds')
    fig.text(.5, .01, 'Development only; mean ± sample SD. Race headline uses the two prespecified groups. DP epsilon≈1, C=1; threshold 0.5.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .06, 1, .93))
    fig.savefig(out/'baseline_comparison.png', dpi=180)
    plt.close(fig)
    pairs = pd.read_csv(OUT/'aggregate/group_paired_vs_sgd_seed.csv')
    pair = pairs.loc[pairs.method.eq('dp_epsilon_1') & pairs.attribute.isin(['sex', 'race'])]
    ordering = [('sex', sex) for sex in SEXES]+[('race', race) for race in RACES]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.3))
    for ax, metric, title in zip(axes, ['accuracy_change_pp', 'fpr_change_pp'], ['DP minus SGD accuracy', 'DP minus SGD false-positive rate']):
        s = pair.groupby(['attribute', 'group'])[metric].agg(['mean', 'std']).reindex(ordering)
        ax.barh(range(8), s['mean'], xerr=s['std'], capsize=3, color='#b65b50')
        ax.set(yticks=range(8), yticklabels=[g for _, g in ordering], xlabel='Change (pp)', title=title)
        ax.invert_yaxis()
        ax.axvline(0, color='#555', lw=.8)
        ax.grid(axis='x', alpha=.2)
    fig.suptitle('COMPAS group changes: paired by initialization seed')
    fig.text(.5, .01, 'Mean ± sample SD across five seeds; tiny races remain visible, with support flags in the tables. These are not confidence intervals.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, .05, 1, .93))
    fig.savefig(out/'group_dp_changes.png', dpi=180)
    plt.close(fig)
    json_write(out/'provenance.json', dict(evaluation='development_only',
        source_tables={p.name: sha(p) for p in (OUT/'aggregate').glob('*.csv')},
        report_tables={p.name: sha(p) for p in out.glob('*.csv')}, figures={p.name: sha(p) for p in out.glob('*.png')},
        units='report_summary uses percent/pp; absolute_group_rates uses fractions; pair files use pp',
        uncertainty='sample SD over five model seeds, not population or split confidence intervals'))
    print('Built COMPAS compact tables and two figures.', flush=True)
