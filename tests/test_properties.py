"""Property-based tests: invariants that must hold for *all* valid inputs.

The differential suite (``test_differential.py``) pins each statistic to a
reference implementation on particular inputs. This suite complements it by
asserting the mathematical properties that define these statistics, over
inputs Hypothesis chooses -- including the awkward ones a hand-written test
never thinks of: all-identical values, huge magnitudes, tiny magnitudes,
n=1, and heavy ties.

Hypothesis is an optional dev dependency; the module skips without it.
"""

import math

import pytest

hypothesis = pytest.importorskip("hypothesis")
from hypothesis import assume, given, settings, strategies as st

import py_stats as ps

# Bounded magnitudes: these are float algorithms, so an invariant like
# "variance >= 0" is about the mathematics, not about catastrophic
# cancellation at 1e300. allow_nan/allow_infinity are off because the library
# rejects non-finite input by design (see _validate_data).
reals = st.floats(min_value=-1e6, max_value=1e6,
                  allow_nan=False, allow_infinity=False, width=64)

def data(min_size=1, max_size=60):
    return st.lists(reals, min_size=min_size, max_size=max_size)

SLOW = settings(max_examples=200, deadline=None)


# --------------------------------------------------------------------------
# Central tendency
# --------------------------------------------------------------------------

class TestCentralTendencyProperties:

    @given(data(min_size=1))
    @SLOW
    def test_mean_lies_within_the_range(self, d):
        assert min(d) - 1e-9 <= ps.arithmetic_mean(d) <= max(d) + 1e-9

    @given(data(min_size=1))
    @SLOW
    def test_median_lies_within_the_range(self, d):
        assert min(d) <= ps.median(d) <= max(d)

    @given(data(min_size=1), reals)
    @SLOW
    def test_mean_is_translation_equivariant(self, d, shift):
        """mean(x + c) == mean(x) + c."""
        shifted = ps.arithmetic_mean([x + shift for x in d])
        assert shifted == pytest.approx(ps.arithmetic_mean(d) + shift, abs=1e-6, rel=1e-9)

    @given(data(min_size=1), st.floats(min_value=-100, max_value=100,
                                       allow_nan=False, allow_infinity=False))
    @SLOW
    def test_mean_is_scale_equivariant(self, d, factor):
        """mean(k * x) == k * mean(x)."""
        scaled = ps.arithmetic_mean([x * factor for x in d])
        assert scaled == pytest.approx(ps.arithmetic_mean(d) * factor, abs=1e-6, rel=1e-9)

    @given(data(min_size=1))
    @SLOW
    def test_median_is_order_invariant(self, d):
        import random
        shuffled = list(d)
        random.Random(0).shuffle(shuffled)
        assert ps.median(shuffled) == ps.median(d)

    @given(st.lists(st.floats(min_value=0.001, max_value=1e4,
                              allow_nan=False, allow_infinity=False),
                    min_size=1, max_size=40))
    @SLOW
    def test_means_are_ordered_harmonic_le_geometric_le_arithmetic(self, d):
        """The AM-GM-HM inequality, for strictly positive data."""
        h = ps.harmonic_mean(d)
        g = ps.geometric_mean(d)
        a = ps.arithmetic_mean(d)
        assert h <= g * (1 + 1e-9) + 1e-12
        assert g <= a * (1 + 1e-9) + 1e-12

    @given(data(min_size=1))
    @SLOW
    def test_identical_values_collapse_every_average_to_that_value(self, d):
        constant = [d[0]] * len(d)
        assert ps.arithmetic_mean(constant) == pytest.approx(d[0], abs=1e-9)
        assert ps.median(constant) == pytest.approx(d[0], abs=1e-9)
        assert ps.midrange(constant) == pytest.approx(d[0], abs=1e-9)


# --------------------------------------------------------------------------
# Dispersion
# --------------------------------------------------------------------------

class TestDispersionProperties:

    @given(data(min_size=2))
    @SLOW
    def test_variance_is_never_negative(self, d):
        assert ps.variance(d) >= 0

    @given(data(min_size=2))
    @SLOW
    def test_standard_deviation_is_the_square_root_of_variance(self, d):
        assert ps.standard_deviation(d) == pytest.approx(
            math.sqrt(ps.variance(d)), rel=1e-9, abs=1e-12)

    @given(data(min_size=2), reals)
    @SLOW
    def test_variance_is_translation_invariant(self, d, shift):
        """Shifting the data leaves the spread unchanged."""
        assert ps.variance([x + shift for x in d]) == pytest.approx(
            ps.variance(d), rel=1e-6, abs=1e-6)

    @given(data(min_size=2), st.floats(min_value=0.01, max_value=100,
                                       allow_nan=False, allow_infinity=False))
    @SLOW
    def test_standard_deviation_scales_linearly(self, d, factor):
        assert ps.standard_deviation([x * factor for x in d]) == pytest.approx(
            ps.standard_deviation(d) * factor, rel=1e-9, abs=1e-9)

    @given(data(min_size=2))
    @SLOW
    def test_constant_data_has_zero_spread(self, d):
        constant = [d[0]] * len(d)
        assert ps.variance(constant) == pytest.approx(0.0, abs=1e-9)
        assert ps.standard_deviation(constant) == pytest.approx(0.0, abs=1e-9)
        assert ps.range_value(constant) == pytest.approx(0.0, abs=1e-12)

    @given(data(min_size=1))
    @SLOW
    def test_range_equals_max_minus_min(self, d):
        assert ps.range_value(d) == pytest.approx(max(d) - min(d), rel=1e-12, abs=1e-12)

    @given(data(min_size=2))
    @SLOW
    def test_iqr_is_never_negative(self, d):
        assert ps.interquartile_range(d) >= -1e-12

    @given(data(min_size=1))
    @SLOW
    def test_deviation_measures_are_never_negative(self, d):
        assert ps.average_deviation(d) >= -1e-12
        assert ps.median_absolute_deviation(d) >= -1e-12


# --------------------------------------------------------------------------
# Quantiles
# --------------------------------------------------------------------------

class TestQuantileProperties:

    @given(data(min_size=1))
    @SLOW
    def test_percentile_is_monotonic_in_p(self, d):
        """A higher percentile can never return a smaller value."""
        previous = -math.inf
        for p in range(0, 101, 5):
            value = ps.percentile(d, p)
            assert value >= previous - 1e-9
            previous = value

    @given(data(min_size=1))
    @SLOW
    def test_percentile_endpoints_are_the_extremes(self, d):
        assert ps.percentile(d, 0) == pytest.approx(min(d), rel=1e-12, abs=1e-12)
        assert ps.percentile(d, 100) == pytest.approx(max(d), rel=1e-12, abs=1e-12)

    @given(data(min_size=1))
    @SLOW
    def test_percentile_50_is_the_median(self, d):
        assert ps.percentile(d, 50) == pytest.approx(ps.median(d), rel=1e-12, abs=1e-12)

    @given(data(min_size=1))
    @SLOW
    def test_quartiles_are_ordered(self, d):
        q1, q2, q3 = ps.quartiles(d)
        assert q1 <= q2 + 1e-9
        assert q2 <= q3 + 1e-9

    @given(data(min_size=1))
    @SLOW
    def test_quantile_and_percentile_agree(self, d):
        for p in (0, 10, 25, 50, 75, 90, 100):
            assert ps.quantile(d, p / 100) == pytest.approx(
                ps.percentile(d, p), rel=1e-12, abs=1e-12)

    @given(data(min_size=1))
    @SLOW
    def test_trimean_and_midhinge_lie_within_the_range(self, d):
        assert min(d) - 1e-9 <= ps.trimean(d) <= max(d) + 1e-9
        assert min(d) - 1e-9 <= ps.midhinge(d) <= max(d) + 1e-9

    @given(data(min_size=1))
    @SLOW
    def test_hinges_are_ordered_and_bracket_the_median(self, d):
        lower, upper = ps.hinges(d)
        assert lower <= upper + 1e-9
        assert lower <= ps.median(d) + 1e-9
        assert ps.median(d) <= upper + 1e-9


# --------------------------------------------------------------------------
# Robust statistics
# --------------------------------------------------------------------------

class TestRobustProperties:

    @given(data(min_size=1), st.floats(min_value=0, max_value=50,
                                       allow_nan=False, allow_infinity=False))
    @SLOW
    def test_trimmed_and_winsorized_results_stay_within_the_range(self, d, percent):
        for value in (ps.trimmed_mean(d, percent),
                      ps.winsorized_mean(d, percent),
                      ps.winsorized_median(d, percent)):
            assert min(d) - 1e-9 <= value <= max(d) + 1e-9

    @given(data(min_size=1))
    @SLOW
    def test_zero_percent_trimming_is_the_identity(self, d):
        assert ps.trimmed_mean(d, 0) == pytest.approx(
            ps.arithmetic_mean(d), rel=1e-12, abs=1e-12)
        assert ps.winsorized_mean(d, 0) == pytest.approx(
            ps.arithmetic_mean(d), rel=1e-12, abs=1e-12)

    @given(data(min_size=3), st.floats(min_value=1, max_value=1e9,
                                       allow_nan=False, allow_infinity=False))
    @SLOW
    def test_the_median_resists_a_single_arbitrary_outlier(self, d, excess):
        """Adding one point above every observation moves the median up by at
        most one order statistic -- the robustness claim the README makes.

        The point has to be built from max(d), not drawn independently: a
        value merely *large* can still sit inside the data and legitimately
        pull the median down.
        """
        outlier = max(d) + excess
        before = ps.median(d)
        after = ps.median(d + [outlier])
        ordered = sorted(d)
        # It can only move up, and never past the next order statistic.
        assert after >= before - 1e-9
        index = len(ordered) // 2
        assert after <= ordered[min(index + 1, len(ordered) - 1)] + 1e-9
        assert after <= max(ordered) + 1e-9

    @given(data(min_size=4), st.floats(min_value=0.1, max_value=25,
                                       allow_nan=False, allow_infinity=False))
    @SLOW
    def test_trimming_never_keeps_fewer_than_one_observation(self, d, percent):
        """The (n-1)//2 cap guarantees a result instead of an empty slice."""
        assert math.isfinite(ps.trimmed_mean(d, percent))


# --------------------------------------------------------------------------
# Shape
# --------------------------------------------------------------------------

class TestShapeProperties:

    @given(data(min_size=3))
    @SLOW
    def test_skewness_is_scale_invariant(self, d):
        """Skewness is dimensionless: scaling by a positive constant must not
        change it."""
        assume(ps.standard_deviation(d) > 1e-6)
        assert ps.skewness([x * 10 for x in d]) == pytest.approx(
            ps.skewness(d), rel=1e-6, abs=1e-9)

    @given(data(min_size=3))
    @SLOW
    def test_skewness_flips_sign_when_the_data_is_mirrored(self, d):
        assume(ps.standard_deviation(d) > 1e-6)
        assert ps.skewness([-x for x in d]) == pytest.approx(
            -ps.skewness(d), rel=1e-6, abs=1e-9)

    @given(data(min_size=4))
    @SLOW
    def test_kurtosis_is_scale_and_reflection_invariant(self, d):
        assume(ps.standard_deviation(d) > 1e-6)
        baseline = ps.kurtosis(d)
        assert ps.kurtosis([x * 10 for x in d]) == pytest.approx(
            baseline, rel=1e-6, abs=1e-9)
        assert ps.kurtosis([-x for x in d]) == pytest.approx(
            baseline, rel=1e-6, abs=1e-9)

    @given(data(min_size=3))
    @SLOW
    def test_symmetric_data_has_zero_skewness(self, d):
        """A sample made symmetric by mirroring it has skewness 0."""
        symmetric = list(d) + [-x for x in d]
        assume(ps.standard_deviation(symmetric) > 1e-6)
        assert ps.skewness(symmetric) == pytest.approx(0.0, abs=1e-6)


# --------------------------------------------------------------------------
# Association
# --------------------------------------------------------------------------

paired = st.lists(st.tuples(reals, reals), min_size=3, max_size=50)


class TestCorrelationProperties:

    @given(paired)
    @SLOW
    def test_every_correlation_stays_within_minus_one_and_one(self, pairs):
        x = [a for a, _ in pairs]
        y = [b for _, b in pairs]
        assume(ps.standard_deviation(x) > 1e-6 and ps.standard_deviation(y) > 1e-6)
        for value in (ps.pearson_correlation(x, y),
                      ps.spearman_correlation(x, y),
                      ps.kendall_tau(x, y)):
            assert -1 - 1e-9 <= value <= 1 + 1e-9

    @given(paired)
    @SLOW
    def test_correlation_is_symmetric_in_its_arguments(self, pairs):
        x = [a for a, _ in pairs]
        y = [b for _, b in pairs]
        assume(ps.standard_deviation(x) > 1e-6 and ps.standard_deviation(y) > 1e-6)
        assert ps.pearson_correlation(x, y) == pytest.approx(
            ps.pearson_correlation(y, x), rel=1e-9, abs=1e-12)
        assert ps.kendall_tau(x, y) == pytest.approx(
            ps.kendall_tau(y, x), rel=1e-9, abs=1e-12)

    @given(data(min_size=3))
    @SLOW
    def test_a_variable_correlates_perfectly_with_itself(self, d):
        assume(ps.standard_deviation(d) > 1e-6)
        assert ps.pearson_correlation(d, d) == pytest.approx(1.0, abs=1e-9)
        assert ps.spearman_correlation(d, d) == pytest.approx(1.0, abs=1e-9)
        assert ps.kendall_tau(d, d) == pytest.approx(1.0, abs=1e-9)

    @given(data(min_size=3))
    @SLOW
    def test_a_variable_anticorrelates_perfectly_with_its_negation(self, d):
        assume(ps.standard_deviation(d) > 1e-6)
        assert ps.pearson_correlation(d, [-x for x in d]) == pytest.approx(
            -1.0, abs=1e-9)
        assert ps.spearman_correlation(d, [-x for x in d]) == pytest.approx(
            -1.0, abs=1e-9)

    @given(paired, st.floats(min_value=0.1, max_value=100,
                             allow_nan=False, allow_infinity=False),
           reals)
    @SLOW
    def test_pearson_is_invariant_under_positive_affine_rescaling(self, pairs, k, c):
        """r(ax + b, y) == r(x, y) for a > 0."""
        x = [a for a, _ in pairs]
        y = [b for _, b in pairs]
        assume(ps.standard_deviation(x) > 1e-3 and ps.standard_deviation(y) > 1e-3)
        assert ps.pearson_correlation([k * v + c for v in x], y) == pytest.approx(
            ps.pearson_correlation(x, y), rel=1e-6, abs=1e-6)

    @given(paired)
    @SLOW
    def test_spearman_is_invariant_under_any_increasing_transform(self, pairs):
        """Spearman is rank-based, so a monotone map of the inputs cannot
        change it."""
        x = [a for a, _ in pairs]
        y = [b for _, b in pairs]
        assume(ps.standard_deviation(x) > 1e-6 and ps.standard_deviation(y) > 1e-6)
        transformed = [math.atan(v) for v in x]  # strictly increasing
        assume(ps.standard_deviation(transformed) > 1e-9)
        assert ps.spearman_correlation(transformed, y) == pytest.approx(
            ps.spearman_correlation(x, y), rel=1e-6, abs=1e-6)

    @given(paired)
    @SLOW
    def test_covariance_is_symmetric_and_matches_variance_on_the_diagonal(self, pairs):
        x = [a for a, _ in pairs]
        y = [b for _, b in pairs]
        assert ps.covariance(x, y) == pytest.approx(
            ps.covariance(y, x), rel=1e-9, abs=1e-9)
        assert ps.covariance(x, x) == pytest.approx(
            ps.variance(x), rel=1e-9, abs=1e-6)


# --------------------------------------------------------------------------
# Regression and inference
# --------------------------------------------------------------------------

class TestRegressionProperties:

    @given(paired)
    @SLOW
    def test_r_squared_is_the_square_of_pearson_r(self, pairs):
        x = [a for a, _ in pairs]
        y = [b for _, b in pairs]
        assume(ps.standard_deviation(x) > 1e-3 and ps.standard_deviation(y) > 1e-3)
        _, _, r_squared = ps.linear_regression(x, y)
        assert r_squared == pytest.approx(
            ps.pearson_correlation(x, y) ** 2, rel=1e-6, abs=1e-9)
        assert 0 - 1e-9 <= r_squared <= 1 + 1e-9

    @given(paired)
    @SLOW
    def test_the_fitted_line_passes_through_the_centroid(self, pairs):
        """A least-squares line always goes through (mean(x), mean(y))."""
        x = [a for a, _ in pairs]
        y = [b for _, b in pairs]
        assume(ps.standard_deviation(x) > 1e-3)
        slope, intercept, _ = ps.linear_regression(x, y)
        mx, my = ps.arithmetic_mean(x), ps.arithmetic_mean(y)
        assert slope * mx + intercept == pytest.approx(my, rel=1e-6, abs=1e-6)


class TestInferenceProperties:

    @given(data(min_size=2), st.sampled_from([0.80, 0.90, 0.95, 0.99]))
    @SLOW
    def test_the_mean_ci_is_centred_on_the_mean_and_ordered(self, d, confidence):
        lo, hi = ps.confidence_interval_mean(d, confidence=confidence)
        assert lo <= hi + 1e-12
        assert (lo + hi) / 2 == pytest.approx(
            ps.arithmetic_mean(d), rel=1e-9, abs=1e-6)

    @given(data(min_size=2))
    @SLOW
    def test_a_higher_confidence_level_gives_a_wider_interval(self, d):
        assume(ps.standard_deviation(d) > 1e-6)
        widths = []
        for confidence in (0.80, 0.90, 0.95, 0.99):
            lo, hi = ps.confidence_interval_mean(d, confidence=confidence)
            widths.append(hi - lo)
        for narrower, wider in zip(widths, widths[1:]):
            assert wider >= narrower - 1e-9

    @given(st.integers(min_value=0, max_value=500),
           st.integers(min_value=1, max_value=500))
    @SLOW
    def test_the_proportion_ci_stays_inside_zero_and_one(self, successes, n):
        """The bounds are clamped to [0, 1]: a proportion cannot be negative,
        even though the raw Wald formula happily returns -0.2 at 1 of 3."""
        assume(successes <= n)
        lo, hi = ps.confidence_interval_proportion(successes, n)
        assert lo <= hi + 1e-12
        assert 0.0 <= lo <= 1.0
        assert 0.0 <= hi <= 1.0
        assert lo <= successes / n + 1e-9
        assert hi >= successes / n - 1e-9

    @given(st.integers(min_value=0, max_value=500),
           st.integers(min_value=1, max_value=500))
    @SLOW
    def test_the_proportion_ci_is_centred_when_it_does_not_clamp(self, successes, n):
        assume(successes <= n)
        lo, hi = ps.confidence_interval_proportion(successes, n)
        assume(0.0 < lo and hi < 1.0)  # no clamping took effect
        assert (lo + hi) / 2 == pytest.approx(successes / n, rel=1e-9, abs=1e-12)

    @given(data(min_size=2))
    @SLOW
    def test_z_scores_have_mean_zero_and_unit_sample_sd(self, d):
        assume(ps.standard_deviation(d) > 1e-3)
        scores = [ps.z_score(d, value) for value in d]
        assert ps.arithmetic_mean(scores) == pytest.approx(0.0, abs=1e-6)
        assert ps.standard_deviation(scores) == pytest.approx(1.0, rel=1e-6)
