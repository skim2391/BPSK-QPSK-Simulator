"""BPSK BER experiment: baseline, injected 3 dB bug, and correction.

Signal and noise conventions
----------------------------
* One information bit is carried by each BPSK symbol.
* x = sqrt(E_b) * (1 - 2b), b in {0, 1}, with E_b = 1 energy unit/bit.
* gamma_b = E_b/N_0 = 10**(EbN0_dB/10).
* Correct complex AWGN is n ~ CN(0, N_0), so
  Var(Re{n}) = Var(Im{n}) = N_0/2 and E[|n|^2] = N_0.
* Coherent-BPSK theory is P_b = 0.5 * erfc(sqrt(gamma_b)).

Reproducibility
---------------
Eb/N0 is specified in dB, E_b and N_0 use consistent energy units, the random
seed is 20260901, and the same generated bits/noise samples are reused for all
three implementations. There is no train/test dataset split in this Monte
Carlo experiment. The remaining rerun parameters are defined in CONFIG below.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from math import erfc, sqrt

import matplotlib.pyplot as plt
import numpy as np


@dataclass(frozen=True)
class ExperimentConfig:
    """All parameters needed to reproduce the experiment."""

    eb: float = 1.0
    ebn0_db: tuple[float, ...] = (0.0, 3.0, 6.0)
    num_bits: int = 1_000_000
    seed: int = 20_260_901
    ber_tolerance: float = 1.0e-3


@dataclass(frozen=True)
class TrialData:
    """Common Monte Carlo samples used for a fair implementation comparison."""

    bits: np.ndarray
    standard_i: np.ndarray
    standard_q: np.ndarray


@dataclass(frozen=True)
class ExperimentResult:
    theory: np.ndarray
    baseline: np.ndarray
    broken: np.ndarray
    corrected: np.ndarray


CONFIG = ExperimentConfig()

# Summary of the request given to the AI before vectorizing the baseline.
AI_PROMPT_SUMMARY = (
    "Vectorize the coherent-BPSK Monte Carlo simulation over all three Eb/N0 "
    "points while preserving x = sqrt(Eb)(1-2b), complex-AWGN normalization, "
    "the fixed seed, and theory-based BER tests."
)


def bpsk_theory_ber(ebn0_db: tuple[float, ...] | np.ndarray) -> np.ndarray:
    """Return coherent BPSK BER, Q(sqrt(2*Eb/N0))."""

    gamma_b = 10.0 ** (np.asarray(ebn0_db, dtype=float) / 10.0)
    return np.asarray([0.5 * erfc(sqrt(value)) for value in gamma_b])


def make_trials(config: ExperimentConfig = CONFIG) -> TrialData:
    """Generate deterministic bits and unit-variance Gaussian samples."""

    rng = np.random.default_rng(config.seed)
    shape = (len(config.ebn0_db), config.num_bits)
    bits = rng.integers(0, 2, size=shape, dtype=np.int8)
    return TrialData(
        bits=bits,
        standard_i=rng.standard_normal(shape),
        standard_q=rng.standard_normal(shape),
    )


def bpsk_symbols(bits: np.ndarray, eb: float) -> np.ndarray:
    """Map 0 -> +sqrt(Eb) and 1 -> -sqrt(Eb)."""

    return sqrt(eb) * (1.0 - 2.0 * bits)


def simulate_reference(
    trials: TrialData, config: ExperimentConfig = CONFIG
) -> np.ndarray:
    """Correct loop-based baseline used before the vectorization change."""

    ber = np.empty(len(config.ebn0_db), dtype=float)

    for index, ebn0_db in enumerate(config.ebn0_db):
        gamma_b = 10.0 ** (ebn0_db / 10.0)
        n0 = config.eb / gamma_b
        component_sigma = sqrt(n0 / 2.0)
        noise = component_sigma * (
            trials.standard_i[index] + 1j * trials.standard_q[index]
        )
        received = bpsk_symbols(trials.bits[index], config.eb) + noise
        detected = (received.real < 0.0).astype(np.int8)
        ber[index] = np.mean(detected != trials.bits[index])

    return ber


def simulate_vectorized(
    trials: TrialData,
    config: ExperimentConfig = CONFIG,
    *,
    inject_3db_bug: bool = False,
) -> np.ndarray:
    """Simulate all Eb/N0 points at once, optionally inserting the known bug.

    The bug sets each real noise-component variance to N0 instead of N0/2.
    This doubles the decision-noise variance, causing a 10*log10(2) = 3.01 dB
    loss relative to the requested Eb/N0.
    """

    gamma_b = 10.0 ** (np.asarray(config.ebn0_db) / 10.0)
    n0 = config.eb / gamma_b

    if inject_3db_bug:
        component_variance = n0[:, None]  # Intentionally wrong: should be N0/2.
    else:
        component_variance = n0[:, None] / 2.0

    complex_noise = np.sqrt(component_variance) * (
        trials.standard_i + 1j * trials.standard_q
    )
    received = bpsk_symbols(trials.bits, config.eb) + complex_noise
    detected = (received.real < 0.0).astype(np.int8)
    return np.mean(detected != trials.bits, axis=1)


def assert_theory_oracle(
    measured_ber: np.ndarray,
    theory_ber: np.ndarray,
    tolerance: float,
) -> None:
    """Use theory as the unit-test oracle at all configured Eb/N0 values."""

    np.testing.assert_allclose(
        measured_ber,
        theory_ber,
        rtol=0.0,
        atol=tolerance,
        err_msg=f"BER differs from theory by more than {tolerance:g}",
    )


def run_experiment(config: ExperimentConfig = CONFIG) -> ExperimentResult:
    """Run baseline, broken-vectorized, and corrected-vectorized cases."""

    trials = make_trials(config)
    symbols = bpsk_symbols(trials.bits, config.eb)
    np.testing.assert_allclose(np.abs(symbols) ** 2, config.eb, rtol=0.0, atol=0.0)

    theory = bpsk_theory_ber(config.ebn0_db)
    baseline = simulate_reference(trials, config)
    broken = simulate_vectorized(trials, config, inject_3db_bug=True)
    corrected = simulate_vectorized(trials, config, inject_3db_bug=False)

    # Baseline and corrected code must pass the theory oracle.
    assert_theory_oracle(baseline, theory, config.ber_tolerance)
    assert_theory_oracle(corrected, theory, config.ber_tolerance)

    # The experiment is only useful if the oracle catches the injected defect.
    try:
        assert_theory_oracle(broken, theory, config.ber_tolerance)
    except AssertionError:
        pass
    else:
        raise AssertionError("The theory oracle did not catch the injected 3 dB bug.")

    return ExperimentResult(theory, baseline, broken, corrected)


def print_submission_summary(
    result: ExperimentResult, config: ExperimentConfig = CONFIG
) -> None:
    """Print the setup, test evidence, defect, and corrected result."""

    print("SET UP")
    print(f"  BPSK normalization: Eb = {config.eb:g} energy unit/bit; x = +/-sqrt(Eb)")
    print("  Correct complex noise: E[|n|^2] = N0; each I/Q variance = N0/2")
    print(f"  Seed: {config.seed}; bits per Eb/N0 point: {config.num_bits:,}")
    print(f"  Eb/N0 test points (dB): {config.ebn0_db}")
    print(f"  Absolute BER tolerance: {config.ber_tolerance:g}\n")

    print("AI PROMPT SUMMARY")
    print(f"  {AI_PROMPT_SUMMARY}\n")

    heading = (
        "Eb/N0(dB) | Theory BER | Baseline BER | Broken BER | Corrected BER"
    )
    print("TESTS AND RESULTS")
    print(heading)
    print("-" * len(heading))
    for values in zip(
        config.ebn0_db,
        result.theory,
        result.baseline,
        result.broken,
        result.corrected,
    ):
        ebn0_db, theory, baseline, broken, corrected = values
        print(
            f"{ebn0_db:10.1f} | {theory:10.6f} | {baseline:12.6f} | "
            f"{broken:10.6f} | {corrected:13.6f}"
        )

    print("\nDECISION")
    print("  Baseline theory-oracle test: PASS")
    print("  Injected-defect detection test: PASS (the broken code fails the oracle)")
    print("  Corrected vectorized test: PASS")
    print(
        "  Defect: I/Q variance was N0 instead of N0/2, doubling variance and "
        "causing a 3.01 dB loss."
    )
    print(
        "  Correction: use sqrt(N0/2) as the standard deviation of each "
        "complex-noise component."
    )


def plot_results(
    result: ExperimentResult, config: ExperimentConfig = CONFIG
) -> None:
    """Visualize theory, the injected defect, and the corrected result."""

    ebn0_db = np.asarray(config.ebn0_db)
    plt.semilogy(ebn0_db, result.theory, "k--", label="Theory")
    plt.semilogy(ebn0_db, result.broken, "s-", label="Broken (3 dB loss)")
    plt.semilogy(ebn0_db, result.corrected, "o-", label="Corrected")
    plt.xlabel(r"$E_b/N_0$ (dB)")
    plt.ylabel("Bit Error Rate (BER)")
    plt.title("BPSK over Complex AWGN")
    plt.grid(True, which="both", linestyle=":")
    plt.legend()
    plt.tight_layout()
    plt.show()


def main(*, show_plot: bool = True) -> ExperimentResult:
    result = run_experiment(CONFIG)
    print_submission_summary(result, CONFIG)
    if show_plot:
        plot_results(result, CONFIG)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--no-plot", action="store_true", help="run and print results without a plot"
    )
    args = parser.parse_args()
    main(show_plot=not args.no_plot)
