# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
  not one `np.` reference in the package.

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

## [1.0.1] - earlier

Version bump; see git history.

## [1.0.0] - earlier

Initial release.
