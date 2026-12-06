"""Differential tests: every applicable function against scipy / numpy / statistics.

These exist so the README's correctness claims are checkable rather than
asserted. Each test names the reference implementation and the exact
convention being matched, because several of these statistics have more than
one defensible definition (see the "Conventions" notes below).

scipy and numpy are optional dev dependencies; the whole module skips without
them so the normal test run stays dependency-free.

Conventions this library follows, each pinned by a test here:

* ``skewness``            Fisher-Pearson G1, i.e. ``scipy.stats.skew(bias=False)``
* ``kurtosis``            sample *excess* kurtosis G2, ``scipy.stats.kurtosis(bias=False)``
* ``coefficient_of_variation``  sample SD / mean, as a decimal (not a percentage)
* ``trimmed_mean`` / ``winsorized_*``  ``floor(n * percent / 100)`` per end
* ``spearman_correlation`` midranks for ties, ``scipy.stats.spearmanr``
* ``kendall_tau``         tau-b (tie-corrected), ``scipy.stats.kendalltau``
* ``quartiles`` / ``trimean``  linear-interpolation quartiles, not Tukey hinges
* ``hinges``              Tukey's hinges (R's ``fivenum``): an odd n's median is
                          in both halves
"""

import math
import random

import pytest

np = pytest.importorskip("numpy")
scipy_stats = pytest.importorskip("scipy.stats")

import statistics as py_statistics

import py_stats as ps
from py_stats.multivariate import _chi_square_sf

TOL = 1e-9


def _sample(n, lo=-100.0, hi=100.0, rng=None):
    rng = rng or random
    return [rng.uniform(lo, hi) for _ in range(n)]


@pytest.fixture
def rng():
    return random.Random(20240921)


# --------------------------------------------------------------------------
# Central tendency and spread
# --------------------------------------------------------------------------

class TestCentralTendencyVsReferences:

    def test_arithmetic_mean_matches_statistics(self, rng):
        for n in (1, 2, 5, 50, 500):
            d = _sample(n, rng=rng)
            assert ps.arithmetic_mean(d) == pytest.approx(py_statistics.fmean(d), abs=TOL)

    def test_median_matches_statistics(self, rng):
        for n in (1, 2, 5, 50, 101):
            d = _sample(n, rng=rng)
            assert ps.median(d) == pytest.approx(py_statistics.median(d), abs=TOL)

    def test_geometric_mean_matches_scipy(self, rng):
        for n in (2, 5, 50):
            d = _sample(n, 0.01, 100.0, rng=rng)
            assert ps.geometric_mean(d) == pytest.approx(scipy_stats.gmean(d), rel=1e-12)

    def test_harmonic_mean_matches_statistics(self, rng):
        for n in (2, 5, 50):
            d = _sample(n, 0.01, 100.0, rng=rng)
            assert ps.harmonic_mean(d) == pytest.approx(py_statistics.harmonic_mean(d), rel=1e-12)

    def test_mode_matches_statistics(self):
        """ps.mode returns *all* modal values as a list (statistics.multimode),
        not the single first one that statistics.mode returns."""
        d = [1, 2, 2, 3, 3, 3, 4]
        assert ps.mode(d) == [py_statistics.mode(d)]
        assert ps.mode([1, 1, 2, 2, 3]) == py_statistics.multimode([1, 1, 2, 2, 3])

    def test_midrange_is_the_mean_of_the_extremes(self, rng):
        d = _sample(30, rng=rng)
        assert ps.midrange(d) == pytest.approx((min(d) + max(d)) / 2, abs=TOL)


class TestSpreadVsReferences:

    def test_variance_is_the_sample_variance(self, rng):
        for n in (2, 5, 50, 500):
            d = _sample(n, rng=rng)
            assert ps.variance(d) == pytest.approx(py_statistics.variance(d), rel=1e-12)
            assert ps.variance(d) == pytest.approx(np.var(d, ddof=1), rel=1e-12)

    def test_standard_deviation_is_the_sample_sd(self, rng):
        for n in (2, 5, 50, 500):
            d = _sample(n, rng=rng)
            assert ps.standard_deviation(d) == pytest.approx(py_statistics.stdev(d), rel=1e-12)

    def test_coefficient_of_variation_is_sample_sd_over_mean_as_a_decimal(self, rng):
        """Not a percentage, and the sample (ddof=1) SD -- not scipy.stats.variation,
        which uses the population SD by default."""
        for n in (5, 50):
            d = _sample(n, 10.0, 100.0, rng=rng)
            expected = py_statistics.stdev(d) / py_statistics.fmean(d)
            assert ps.coefficient_of_variation(d) == pytest.approx(expected, rel=1e-12)

    def test_range_matches_numpy_ptp(self, rng):
        d = _sample(40, rng=rng)
        assert ps.range_value(d) == pytest.approx(np.ptp(d), abs=TOL)

    def test_average_deviation_is_about_the_mean(self, rng):
        d = _sample(40, rng=rng)
        m = py_statistics.fmean(d)
        assert ps.average_deviation(d) == pytest.approx(
            sum(abs(x - m) for x in d) / len(d), rel=1e-12)

    def test_median_absolute_deviation_matches_scipy(self, rng):
        """scipy's median_abs_deviation with scale=1 (no 1.4826 consistency factor)."""
        d = _sample(41, rng=rng)
        assert ps.median_absolute_deviation(d) == pytest.approx(
            scipy_stats.median_abs_deviation(d, scale=1), rel=1e-12)


class TestShapeVsScipy:

    def test_skewness_is_fisher_pearson_g1(self, rng):
        """scipy.stats.skew(bias=False): the sample-corrected G1, not the
        population g1."""
        for n in (5, 20, 200):
            d = _sample(n, rng=rng)
            assert ps.skewness(d) == pytest.approx(
                scipy_stats.skew(d, bias=False), rel=1e-9, abs=1e-12)

    def test_coefficient_of_skewness_is_the_same_statistic_as_skewness(self, rng):
        """The two names compute the identical Fisher-Pearson G1 value.

        coefficient_of_skewness is kept as an alias for readers who know the
        statistic by that name; it is not a different (e.g. Pearson mode- or
        median-based) coefficient.
        """
        for n in (5, 20, 200):
            d = _sample(n, rng=rng)
            assert ps.coefficient_of_skewness(d) == ps.skewness(d)

    def test_kurtosis_is_sample_excess_kurtosis_g2(self, rng):
        """scipy.stats.kurtosis(bias=False) -- excess, so a normal sample sits
        near 0, not near 3."""
        for n in (5, 20, 200):
            d = _sample(n, rng=rng)
            assert ps.kurtosis(d) == pytest.approx(
                scipy_stats.kurtosis(d, bias=False), rel=1e-9, abs=1e-12)

    def test_coefficient_of_kurtosis_is_the_same_statistic_as_kurtosis(self, rng):
        """Like coefficient_of_skewness, an alias rather than a distinct
        coefficient."""
        for n in (5, 20, 200):
            d = _sample(n, rng=rng)
            assert ps.coefficient_of_kurtosis(d) == ps.kurtosis(d)

    def test_simple_normality_test_is_the_documented_skew_kurtosis_heuristic(self, rng):
        """It is |G1| < 1.0 and |G2| < 2.0 -- not Shapiro-Wilk, and no p-value.

        Pinned here so the bounds cannot drift away from what the README says.
        """
        for n in (10, 25, 100):
            for _ in range(20):
                d = _sample(n, rng=rng)
                expected = abs(ps.skewness(d)) < 1.0 and abs(ps.kurtosis(d)) < 2.0
                assert ps.simple_normality_test(d) is expected

    def test_simple_normality_test_refuses_too_small_a_sample(self):
        with pytest.raises(ValueError):
            ps.simple_normality_test([1, 2, 3, 4, 5, 6, 7, 8, 9])


# --------------------------------------------------------------------------
# Quantiles and robust statistics
# --------------------------------------------------------------------------

class TestQuantilesVsNumpy:

    def test_percentile_matches_numpy_linear_interpolation(self, rng):
        d = _sample(37, rng=rng)
        for q in (0, 1, 5, 25, 50, 75, 95, 99, 100):
            assert ps.percentile(d, q) == pytest.approx(
                np.percentile(d, q), rel=1e-12, abs=1e-12)

    def test_quartiles_match_numpy(self, rng):
        d = _sample(37, rng=rng)
        q1, q2, q3 = ps.quartiles(d)
        assert q1 == pytest.approx(np.percentile(d, 25), rel=1e-12)
        assert q2 == pytest.approx(np.percentile(d, 50), rel=1e-12)
        assert q3 == pytest.approx(np.percentile(d, 75), rel=1e-12)

    def test_interquartile_range_matches_scipy(self, rng):
        d = _sample(37, rng=rng)
        assert ps.interquartile_range(d) == pytest.approx(scipy_stats.iqr(d), rel=1e-12)

    def test_trimean_uses_interpolated_quartiles(self, rng):
        """(Q1 + 2*Q2 + Q3) / 4 with linear-interpolation quartiles.

        Tukey's original trimean uses his *hinges*, which differ on most sample
        sizes. This library documents and implements the quartile form; the
        hinge form is available separately via ``hinges()``.
        """
        d = _sample(37, rng=rng)
        q1, q2, q3 = (np.percentile(d, q) for q in (25, 50, 75))
        assert ps.trimean(d) == pytest.approx((q1 + 2 * q2 + q3) / 4, rel=1e-12)

    def test_midhinge_is_the_mean_of_the_tukey_hinges(self, rng):
        for n in (9, 10, 37, 40):
            d = _sample(n, rng=rng)
            lower, upper = ps.hinges(d)
            assert ps.midhinge(d) == pytest.approx((lower + upper) / 2, rel=1e-12)

    def test_hinges_are_tukey_hinges(self, rng):
        """Tukey's lower/upper hinges: medians of the halves, the lower half
        including the overall median when n is odd."""
        d = _sample(37, rng=rng)
        s = sorted(d)
        n = len(s)
        lo = s[: (n + 1) // 2]
        hi = s[n // 2:]
        lower, upper = ps.hinges(d)
        assert lower == pytest.approx(py_statistics.median(lo), rel=1e-12)
        assert upper == pytest.approx(py_statistics.median(hi), rel=1e-12)


class TestRobustVsScipy:

    @pytest.mark.parametrize("n", [7, 10, 11, 14, 17, 40])
    @pytest.mark.parametrize("percent", [0.0, 5.0, 10.0, 20.0, 25.0])
    def test_trimmed_mean_matches_scipy_trim_mean(self, n, percent, rng):
        d = _sample(n, rng=rng)
        assert ps.trimmed_mean(d, percent) == pytest.approx(
            scipy_stats.trim_mean(d, percent / 100), rel=1e-12, abs=1e-12)

    @pytest.mark.parametrize("n", [7, 10, 11, 14, 17, 40])
    @pytest.mark.parametrize("percent", [0.0, 5.0, 10.0, 20.0, 25.0])
    def test_winsorized_mean_matches_scipy_winsorize(self, n, percent, rng):
        from scipy.stats.mstats import winsorize
        d = _sample(n, rng=rng)
        limits = (percent / 100, percent / 100)
        expected = float(np.mean(winsorize(np.array(d, dtype=float), limits=limits)))
        assert ps.winsorized_mean(d, percent) == pytest.approx(
            expected, rel=1e-12, abs=1e-12)


# --------------------------------------------------------------------------
# Association
# --------------------------------------------------------------------------

class TestCorrelationVsScipy:

    def test_pearson_matches_scipy(self, rng):
        for n in (3, 10, 100):
            x, y = _sample(n, rng=rng), _sample(n, rng=rng)
            assert ps.pearson_correlation(x, y) == pytest.approx(
                scipy_stats.pearsonr(x, y)[0], rel=1e-9, abs=1e-12)

    def test_spearman_matches_scipy_including_ties(self, rng):
        """Ties get midranks, which is what scipy does."""
        cases = [
            (_sample(20, rng=rng), _sample(20, rng=rng)),
            ([1, 2, 2, 3, 4, 4, 4, 5], [2, 1, 3, 3, 5, 4, 6, 6]),
            ([1, 1, 1, 2, 2, 3], [3, 2, 2, 1, 1, 1]),
        ]
        for x, y in cases:
            assert ps.spearman_correlation(x, y) == pytest.approx(
                scipy_stats.spearmanr(x, y)[0], rel=1e-9, abs=1e-12)

    def test_kendall_tau_is_tau_b(self, rng):
        """tau-b, i.e. tie-corrected -- scipy's default. tau-a would differ on
        any input with ties."""
        cases = [
            (_sample(15, rng=rng), _sample(15, rng=rng)),
            ([1, 2, 2, 3, 4, 4, 4, 5], [2, 1, 3, 3, 5, 4, 6, 6]),
        ]
        for x, y in cases:
            assert ps.kendall_tau(x, y) == pytest.approx(
                scipy_stats.kendalltau(x, y)[0], rel=1e-9, abs=1e-12)

    def test_point_biserial_matches_scipy(self, rng):
        continuous = _sample(40, rng=rng)
        binary = [rng.choice([0, 1]) for _ in range(40)]
        if len(set(binary)) == 1:  # degenerate draw
            binary[0] = 1 - binary[0]
        assert ps.point_biserial_correlation(continuous, binary) == pytest.approx(
            scipy_stats.pointbiserialr(binary, continuous)[0], rel=1e-9, abs=1e-12)

    def test_covariance_is_the_sample_covariance(self, rng):
        x, y = _sample(50, rng=rng), _sample(50, rng=rng)
        assert ps.covariance(x, y) == pytest.approx(
            np.cov(x, y, ddof=1)[0][1], rel=1e-12)


# --------------------------------------------------------------------------
# Regression
# --------------------------------------------------------------------------

class TestRegressionVsNumpy:

    def test_simple_linear_regression_matches_numpy_polyfit(self, rng):
        x, y = _sample(60, rng=rng), _sample(60, rng=rng)
        got_slope, got_intercept, got_r2 = ps.linear_regression(x, y)
        slope, intercept = np.polyfit(x, y, 1)
        assert got_slope == pytest.approx(slope, rel=1e-9)
        assert got_intercept == pytest.approx(intercept, rel=1e-9)
        assert got_r2 == pytest.approx(scipy_stats.pearsonr(x, y)[0] ** 2, rel=1e-9)

    def test_multiple_linear_regression_matches_numpy_lstsq(self, rng):
        n, k = 80, 3
        # x_vars is a list of columns (one list per predictor), not of rows.
        x_vars = [[rng.uniform(-5, 5) for _ in range(n)] for _ in range(k)]
        y = [sum((j + 1) * x_vars[j][i] for j in range(k)) + 7 + rng.gauss(0, 0.5)
             for i in range(n)]
        coefficients, intercept, r_squared = ps.multiple_linear_regression(x_vars, y)
        design = np.column_stack([np.ones(n)] + [np.array(col) for col in x_vars])
        beta, *_ = np.linalg.lstsq(design, np.array(y), rcond=None)
        assert intercept == pytest.approx(beta[0], rel=1e-7)
        for got, want in zip(coefficients, beta[1:]):
            assert got == pytest.approx(want, rel=1e-7)
        assert 0.0 <= r_squared <= 1.0

    def test_polynomial_regression_matches_numpy_polyfit(self, rng):
        x = _sample(50, -3, 3, rng=rng)
        y = [2 * v ** 2 - 3 * v + 1 + rng.gauss(0, 0.1) for v in x]
        coefficients, r_squared = ps.polynomial_regression(x, y, degree=2)
        want = np.polyfit(x, y, 2)  # numpy orders highest power first
        assert len(coefficients) == 3
        for got, expected in zip(coefficients, want):
            assert got == pytest.approx(expected, rel=1e-6)
        assert r_squared == pytest.approx(1.0, abs=0.05)


# --------------------------------------------------------------------------
# Inference
# --------------------------------------------------------------------------

class TestInferenceVsScipy:

    def test_confidence_interval_mean_uses_the_t_distribution(self, rng):
        """A normal-quantile interval is too narrow at small n; this uses t."""
        for n in (5, 10, 30, 200):
            d = _sample(n, rng=rng)
            lo, hi = ps.confidence_interval_mean(d, confidence=0.95)
            mean = py_statistics.fmean(d)
            se = py_statistics.stdev(d) / math.sqrt(n)
            tcrit = scipy_stats.t.ppf(0.975, n - 1)
            assert lo == pytest.approx(mean - tcrit * se, rel=1e-8)
            assert hi == pytest.approx(mean + tcrit * se, rel=1e-8)

    def test_standard_error_mean_matches_scipy_sem(self, rng):
        d = _sample(40, rng=rng)
        assert ps.standard_error_mean(d) == pytest.approx(scipy_stats.sem(d), rel=1e-12)

    def test_z_score_matches_scipy_zscore(self, rng):
        """Sample SD (ddof=1), so compare against scipy with ddof=1."""
        d = _sample(30, rng=rng)
        expected = scipy_stats.zscore(d, ddof=1)
        for value, want in zip(d, expected):
            assert ps.z_score(d, value) == pytest.approx(want, rel=1e-9, abs=1e-12)

    def test_chi_square_p_value_matches_scipy_survival_function(self):
        """Computed as the upper tail directly, so far-tail probabilities stay
        accurate instead of collapsing to 0.0 via 1 - cdf."""
        for df in (1, 2, 3, 5, 10, 25):
            for stat in (0.001, 0.5, 1.0, 3.84, 10.0, 50.0, 120.0):
                got = _chi_square_sf(stat, df)
                want = scipy_stats.chi2.sf(stat, df)
                assert got == pytest.approx(want, rel=1e-8, abs=1e-300)

    def test_chi_square_independence_matches_scipy(self):
        table = [[10, 20, 30], [6, 9, 17]]
        got_chi2, got_p, got_dof = ps.chi_square_test(table)
        chi2, p, dof, _ = scipy_stats.chi2_contingency(table, correction=False)
        assert got_chi2 == pytest.approx(chi2, rel=1e-10)
        assert got_dof == dof
        assert got_p == pytest.approx(p, rel=1e-8)

    def test_confidence_interval_proportion_is_the_wald_interval(self):
        """The textbook Wald (normal-approximation) interval, with both bounds
        clamped into [0, 1].

        It is *not* Wilson, which would differ on small samples and extreme
        proportions. The cases below are chosen so the raw Wald bounds already
        lie inside [0, 1] and the clamp does not fire; the clamp itself is
        covered in test_properties.py.
        """
        for successes, n in ((50, 100), (5, 20), (95, 100)):
            lo, hi = ps.confidence_interval_proportion(successes, n, confidence=0.95)
            p = successes / n
            z = scipy_stats.norm.ppf(0.975)
            half = z * math.sqrt(p * (1 - p) / n)
            assert lo == pytest.approx(p - half, rel=1e-8)
            assert hi == pytest.approx(p + half, rel=1e-8)


class TestDocumentedApiSurface:
    """The README states exact function counts; keep them honest.

    It previously claimed "60+ statistical functions" and "20+ multivariate
    functions" against an actual 59 and 17.
    """

    def test_function_counts_match_the_readme(self):
        import inspect
        import py_stats.univariate as univariate
        import py_stats.multivariate as multivariate

        def public_functions(module):
            return [
                name for name, obj in vars(module).items()
                if inspect.isfunction(obj)
                and not name.startswith("_")
                and obj.__module__ == module.__name__
            ]

        assert len(public_functions(univariate)) == 42
        assert len(public_functions(multivariate)) == 17

    def test_the_package_exports_every_public_function(self):
        import inspect
        import py_stats.univariate as univariate
        import py_stats.multivariate as multivariate

        for module in (univariate, multivariate):
            for name, obj in vars(module).items():
                if (inspect.isfunction(obj) and not name.startswith("_")
                        and obj.__module__ == module.__name__):
                    assert hasattr(ps, name), f"{name} is not exported from py_stats"
