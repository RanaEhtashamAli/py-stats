# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.2] - 2026-12-12

Metadata only. No code changed; `py_stats` behaves identically to 2.0.0.

### Fixed

- `py_stats.__version__` reported `2.0.0` in the 2.0.1 release, while the
  distribution metadata reported `2.0.1`. Anything reading the attribute --
  a bug report, a log line, a compatibility check -- got the wrong version.

### Changed

- The version is now declared in one place, `py_stats/__init__.py`, and read
  from there by the build (`dynamic = ["version"]`). It had been written out
  by hand in `pyproject.toml`, `setup.py` and the package itself, which is
  how the three came apart.
- Removed `setup.py`. Every field in it was already declared in
  `pyproject.toml`, which setuptools treats as authoritative, so the file
  could only ever disagree with the metadata actually published.

## [2.0.1] - 2026-12-12

Metadata only. No code changed; `py_stats` behaves identically to 2.0.0.

### Added

- `CITATION.cff`, so GitHub and Zenodo render a citation for the package.
  Carries the concept DOI, which always resolves to the latest archived
  version.

### Fixed

- The author name in the citation metadata was recorded with the family and
  given names transposed.

## [2.0.0] - 2026-12-06

A correctness release. Several functions returned confidently wrong numbers
rather than failing, which in a statistics library is the worst failure mode:
nothing looked broken. Every change below was verified against `scipy`,
`numpy` or the standard library's `statistics` module.

Major version because some functions now raise where they used to return a
value, and one return order changed. Read "Breaking changes" before upgrading.

### Breaking changes

- `q_correlation` is now **Yule's Q**, the standard association measure for
  two binary variables, returning -1 to 1. The old implementation had nothing
  to do with correlation: it returned 0.62 for perfectly correlated data and
  0.97 for perfectly anti-correlated data, and could never go negative. It
  lives on as `product_concentration_ratio`, unchanged, so existing callers
  can switch name and keep their numbers. Passing continuous data to
  `q_correlation` now raises, which is how you will find the call sites.

- `polynomial_regression` returns coefficients **highest degree first**, like
  `numpy.polyfit`: `[a, b, c]` for `a*x**2 + b*x + c`. They were previously
  lowest-degree-first, and the order was undocumented.
- `kendall_tau` now computes **tau-b**, matching `scipy.stats.kendalltau`. It
  previously computed tau-a, leaving tied pairs in the denominator, which
  reported a different statistic than every other tool under the same name.
- `spearman_correlation` and `kendall_tau` raise `ValueError` when a variable
  is constant. Spearman previously returned `1.0` for this.
- `angular_mean` raises `ValueError` when the angles cancel to a zero
  resultant, e.g. `[0, 90, 180, 270]`. It previously returned a confident
  angle derived from floating-point noise.
- `simple_normality_test` raises `ValueError` for fewer than 10 points. It
  previously returned `False`, conflating "not normal" with "cannot tell".
- `_validate_data` rejects numeric strings and booleans. `arithmetic_mean([1,
  "2", 3])` returned `2.0` and now raises.
- `requires-python` is now `>=3.8`. The package used `math.prod`, which needs
  3.8, so the declared 3.7 support never actually worked.
- `numpy` is no longer a dependency. It was required but never used: there was
  not one `np.` reference in the package. (`setup.py` still carried the stale
  `install_requires` and now matches `pyproject.toml`.)
- `trimmed_mean`, `winsorized_mean` and `winsorized_median` trim
  `floor(n * percent / 100)` values per end, where they previously used
  `round(...)`. Rounding trimmed an extra observation per end whenever the
  fraction reached `.5` -- at n=11 and percent=25 it dropped 3 per end instead
  of 2 -- and disagreed with `scipy.stats.trim_mean`,
  `scipy.stats.mstats.winsorize` and R's `mean(trim=)` alike. The count is
  still capped at `(n-1)//2` so the ends cannot overlap.
- `hinges` now returns **Tukey's** hinges, as in R's `fivenum()`: an
  odd-sized sample's median belongs to *both* halves. It previously excluded
  the median (the Moore & McCabe method), which gave different values at
  every odd n -- `(2.5, 7.5)` instead of `(3.0, 7.0)` for 1..9 -- under a name
  that specifically means Tukey's statistic. `midhinge` moves with it. The
  only existing test used n=10, where the two conventions agree, so nothing
  caught it.

### Fixed

- `multiple_linear_regression` returned `[0.0] * k` for two or more
  predictors. The `else` branch was an unimplemented placeholder, so every
  multi-predictor fit silently reported zero coefficients and R-squared 0.0.
  Now solves the normal equations by Gaussian elimination with partial
  pivoting, and raises on collinear predictors. This also fixes
  `polynomial_regression` for `degree >= 2`, which returned
  `([11.0, 0.0, 0.0], 0.0)` for `y = x**2`.
- Chi-square p-values could reverse a significance decision. The `df == 1`
  branch passed half the correct z-score, so chi2=4.0 reported p=0.157 instead
  of 0.0455 -- "fail to reject" where the truth is "reject". The `df > 1`
  branch used `1 - chi/(df+chi)`, which is not a distribution function at all.
  Both are replaced by the regularized upper incomplete gamma, matching
  `scipy.stats.chi2.sf` to about 14 digits including the far tail.
- `confidence_interval_mean` used the normal approximation with a hardcoded
  z-table. With an estimated standard deviation the Student t distribution is
  the correct one, and for n=5 at 95% the critical value is 2.776, not 1.96 --
  the interval was about 30% too narrow. It also fell back to a flat 2.0 for
  any confidence level outside 0.90/0.95/0.99.
- `spearman_correlation` gave tied values distinct index-ordered ranks, so the
  result depended on input order and reported a perfect 1.0 for merely
  non-decreasing data. Ties now take the midrank.
- `point_biserial_correlation` used the sample standard deviation, so it
  disagreed with Pearson's r on the same data (-0.7746 against -0.8660) even
  though the two are equal by definition. It also accepted any truthy value as
  the binary variable, counting a stray string as the 1 group.
- `winsorized_mean` and `winsorized_median` let the two replaced slices
  overlap when the percentage exceeded `n // 2`.
- `geometric_mean` overflowed to `inf` for large inputs; it now falls back to
  summing logarithms when the product would overflow.
- `linear_regression` raised a bare `ZeroDivisionError` for constant x, and
  reported R-squared as an int `0` for constant y.
- `chi_square_test` raised `IndexError` from inside its expected-frequency
  loop for a ragged table, and accepted negative frequencies.
- `product_concentration_ratio` (the old `q_correlation`) raised a bare
  `math domain error` for any negative product, and overflowed for large ones.
- `confidence_interval_proportion` returned an `int` bound when it clamped, so
  the return type changed with the data.
- Input validation rejects `NaN` and infinity, which previously propagated
  silently through every calculation.
- `kendall_tau` classified each pair by the **product** of the two
  differences, which underflows to exactly `0.0` when both are tiny:
  `(1e-300 - 0.0) ** 2 == 0.0`. The pair then matched neither the concordant
  nor the discordant branch, and was not tied on either variable, so it fell
  out of the numerator while still counting in the denominator.
  `kendall_tau([1e-310, 2e-310, 3e-310, 4e-310], ...)` against itself returned
  `0.0` instead of `1.0`. It now compares the signs of the differences
  directly, which also removes the overflow path for very large values.
- `trimmed_mean(data, 50)` raised `ValueError: No data remaining after
  trimming` on an even-sized sample, because it had no cap on the trim count
  (unlike the winsorizing functions). All three now share one helper.

### Changed

- `product_concentration_ratio` documents what it computes and why it is not
  a correlation. Its docstring example previously showed Pearson's value.
- `t_score`'s docstring no longer claims a difference from `z_score`; the two
  compute the same thing here. It is not the T-scale centred on 50.
- `polynomial_regression`'s coefficient order is now documented.

### Testing

- The suite went from 36 failing / 81 passing to 184 passing. Most of those
  failures were wrong expectations rather than wrong code -- `harmonic_mean([1,
  2, 4]) == 2.0`, quantile tests assuming a different interpolation
  convention, point-biserial sign expectations the wrong way round -- and were
  corrected against reference implementations.
- 16 docstring examples contradicted the code and are now correct.
  `--doctest-modules` runs them as part of the suite so they cannot drift
  again.
- `setup.py` no longer ships `tests` as a top-level package.
- **`tests/test_differential.py`** compares every applicable function against
  `scipy`, `numpy` or `statistics` on randomized inputs -- 98 checks over the
  full public API. It exists so the correctness claims are reproducible rather
  than asserted, and each test names the convention it pins. It found the
  `hinges` and trimming-count defects above.
- **`tests/test_properties.py`** checks the invariants that define these
  statistics using Hypothesis: correlation within [-1, 1], variance never
  negative, percentiles monotonic in p, skewness scale-invariant and
  sign-flipping under reflection, AM >= GM >= HM, a least-squares line through
  the centroid, z-scores with mean 0 and unit SD. Hypothesis generated the
  subnormal input that exposed the `kendall_tau` underflow.
- `numpy`, `scipy` and `hypothesis` are dev extras only. Both new modules skip
  themselves when the libraries are absent, so `py_stats` still installs and
  tests with no third-party packages at all.
- The suite is now 352 passing, including doctests.

### Documentation

- The README has a new **Conventions** section: a table giving the exact
  definition behind each function where more than one is defensible --
  Fisher-Pearson G1 skewness, G2 *excess* kurtosis, `ddof=1` throughout,
  linear-interpolation quantiles, Tukey hinges, tau-b, Wald (not Wilson)
  proportion intervals, chi-square without Yates -- with the reference
  implementation each one matches. Every row corresponds to a test.
- Documented that `coefficient_of_skewness` and `coefficient_of_kurtosis` are
  aliases of `skewness` and `kurtosis`, not distinct coefficients.
- Documented that `simple_normality_test` is a heuristic
  (`abs(skewness) < 1.0 and abs(kurtosis) < 2.0`), not Shapiro-Wilk, with no
  p-value, and should not be used to justify a statistical decision.
- Documented that `trimean` uses interpolated quartiles rather than Tukey's
  hinges, and that `hinges()` provides the latter.
- Corrected the advertised function counts: the README claimed "60+
  statistical functions" and "20+ multivariate functions" against an actual
  59 and 17. A test now pins both so they cannot drift again.

## [1.0.1] - earlier

Version bump; see git history.

## [1.0.0] - earlier

Initial release.
