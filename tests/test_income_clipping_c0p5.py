import copy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src import income_clipping_c0p5 as study
from src.income_clipping import bound
from src.controlled_data import json_write


class IncomeMissingClippingTests(unittest.TestCase):
    def test_scope_is_only_missing_norm_same_five_seeds_no_tuning(self):
        config=study.read(study.CONFIG);study.validate(config)
        for key,value in [('C',1),('seeds',[42]),('test_selection_of_C_authorized',True),
                          ('EO_or_LFR_fitting_authorized',True),('expected_new_private_releases',10)]:
            c=copy.deepcopy(config);c[key]=value
            with self.assertRaises(ValueError):study.validate(c)

    def test_same_accountant_and_half_absolute_noise_as_C1(self):
        base=study.validate(study.read(study.CONFIG));a,b=bound(base,.5),bound(base,1.)
        for key in ['epsilon','delta','steps','sample_rate','noise_multiplier','expected_batch_normalizer']:
            self.assertEqual(a[key],b[key])
        self.assertEqual(a['steps'],3820);self.assertEqual(a['expected_batch_normalizer'],511)
        self.assertEqual(a['noise_std_on_clipped_sum'],.5*b['noise_std_on_clipped_sum'])
        self.assertEqual(a['noise_std_on_normalized_gradient'],.5*b['noise_std_on_normalized_gradient'])

    def test_extension_folders_do_not_overwrite_old_C1_2_5(self):
        p=study.folder('dp_epsilon_1',42)
        self.assertIn('extension_c0p5',p.parts)
        self.assertEqual(p.name,'seed_42')

    def test_reserved_and_failed_attempts_are_charged_full_schedule(self):
        old=dict(total_private_models_or_attempts=143,with_all_prior_training_epsilon=252.,with_all_prior_training_delta=.001)
        with tempfile.TemporaryDirectory(dir=study.ROOT/'tmp') as temp,patch.object(study,'OUT',Path(temp)),patch.object(study,'check',return_value={'prior_privacy_ledger':old}):
            for seed,status in [(42,'completed'),(123,'reserved'),(285,'interrupted_or_failed_no_silent_retry')]:
                json_write(study.folder('dp_epsilon_1',seed)/'private_attempt.json',dict(status=status,
                    actual_epsilon=.99,actual_delta=.000001,planned_full_schedule_bound={'epsilon':1.,'delta':.000001}))
            result=study.privacy(study.read(study.CONFIG))
            self.assertEqual(result['total_private_models_or_attempts'],146)
            self.assertEqual(result['new_completed_private_models'],1)
            self.assertAlmostEqual(result['new_basic_composition_epsilon'],2.99)
            self.assertAlmostEqual(result['new_basic_composition_delta'],.000003)


if __name__=='__main__':unittest.main()
