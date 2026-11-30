"""Warm initialization provenance, approved scope and matched comparisons."""
from copy import deepcopy
import json
import unittest

import numpy as np
import pandas as pd

from src.baseline import ROOT
from src.lfr_warm_start import (
    CONTROL, RANDOM, WARM, load_initial, pack_parameters, paired_changes, validate,
)


class WarmStartChecks(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT/'configs/lfr_reference_warm_start.json').read_text())

    def test_exact_checkpoint_parameters_not_random_or_reencoded(self):
        for k in [5,10]:
            for seed in [42,123,285]:
                initial,source,summary = load_initial(self.config,k,seed)
                with np.load(ROOT/source['control_path']/'parameters.npz',allow_pickle=False) as saved:
                    np.testing.assert_array_equal(initial[:k],saved['weights'])
                    np.testing.assert_array_equal(initial[k:].reshape(k,87),saved['prototypes'])
                self.assertTrue(summary['gradient_tolerance_met'])
                self.assertEqual(source['source_az'],0.)
                self.assertEqual(source['source_seed'],seed)
                self.assertEqual(initial.shape,(k+87*k,))

    def test_parameters_are_copied_and_bounds_and_shapes_checked(self):
        weights,prototypes = np.array([.2,.8]),np.arange(6.).reshape(2,3)
        initial = pack_parameters(weights,prototypes,2,3)
        initial[0] = .9; initial[-1] = -99.
        self.assertEqual(weights[0],.2)
        self.assertEqual(prototypes[-1,-1],5.)
        for w,p in [(np.array([-.1,.8]),prototypes),(weights,prototypes[:1]),
                    (weights,np.full((2,3),np.nan))]:
            with self.assertRaises(ValueError):
                pack_parameters(w,p,2,3)

    def test_approval_preserves_split_and_limits_and_blocks_private_scope(self):
        validate(self.config)
        for key,value in [('output_dir','results/lfr_reference_stability'),
                          ('private_training_authorized',True),('reference_split_seed',42),
                          ('fairness_weights',[1.,10.]),('initialization_seeds',[42])]:
            changed = deepcopy(self.config); changed[key] = value
            with self.subTest(key=key),self.assertRaises(ValueError):
                validate(changed)
        changed = deepcopy(self.config); changed['optimization']['maxiter'] = 4000
        with self.assertRaises(ValueError):
            validate(changed)

    def test_pairing_keeps_source_seed_k_and_reference_variant(self):
        rows = []
        for k,seed,values in [(5,42,[.80,.57,.75]),(10,123,[.70,.60,.74])]:
            for variant,accuracy in zip([CONTROL,RANDOM,WARM],values):
                rows.append(dict(k=k,initialization_seed=seed,split='reference_holdout',
                    attribute='SEX',group='1',variant=variant,accuracy=accuracy,npv=np.nan))
        frame = pd.DataFrame(rows).sample(frac=1,random_state=42)
        for reference,expected in [(CONTROL,[-5.,4.]),(RANDOM,[18.,14.])]:
            paired = paired_changes(frame,['accuracy','npv'],reference).sort_values('k')
            np.testing.assert_allclose(paired.accuracy_change_pp,expected)
            self.assertTrue(paired.npv_change_pp.isna().all())
            self.assertTrue(paired.reference_variant.eq(reference).all())
        with self.assertRaises(ValueError):
            paired_changes(frame.loc[~(frame.k.eq(5)&frame.variant.eq(CONTROL))],['accuracy'],CONTROL)
        with self.assertRaises(ValueError):
            paired_changes(pd.concat([frame,frame.iloc[:1]]),['accuracy'],RANDOM)


if __name__ == '__main__':
    unittest.main()
