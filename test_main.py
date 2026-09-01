"""Unit tests required by the BPSK baseline/break/correct workflow."""

import unittest

import numpy as np

from main import (
    CONFIG,
    assert_theory_oracle,
    bpsk_symbols,
    bpsk_theory_ber,
    make_trials,
    simulate_reference,
    simulate_vectorized,
)


class TestBpskExperiment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.trials = make_trials(CONFIG)
        cls.theory = bpsk_theory_ber(CONFIG.ebn0_db)

    def test_setup_energy_normalization(self):
        symbols = bpsk_symbols(self.trials.bits, CONFIG.eb)
        np.testing.assert_allclose(
            np.abs(symbols) ** 2, CONFIG.eb, rtol=0.0, atol=0.0
        )

    def test_baseline_uses_theory_oracle_at_three_points(self):
        self.assertEqual(len(CONFIG.ebn0_db), 3)
        measured = simulate_reference(self.trials, CONFIG)
        assert_theory_oracle(measured, self.theory, CONFIG.ber_tolerance)

    def test_oracle_detects_injected_3db_noise_bug(self):
        broken = simulate_vectorized(self.trials, CONFIG, inject_3db_bug=True)
        with self.assertRaises(AssertionError):
            assert_theory_oracle(broken, self.theory, CONFIG.ber_tolerance)

    def test_corrected_vectorization_matches_theory(self):
        corrected = simulate_vectorized(self.trials, CONFIG, inject_3db_bug=False)
        baseline = simulate_reference(self.trials, CONFIG)
        assert_theory_oracle(corrected, self.theory, CONFIG.ber_tolerance)
        np.testing.assert_array_equal(corrected, baseline)


if __name__ == "__main__":
    unittest.main(verbosity=2)
