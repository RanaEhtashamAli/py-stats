# py-stats

[![PyPI version](https://badge.fury.io/py/python-stats.svg)](https://badge.fury.io/py/python-stats)
[![Python 3.7+](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Status: Complete](https://img.shields.io/badge/status-complete-brightgreen.svg)](https://github.com/RanaEhtashamAli/py-stats)
[![Functions: 60+](https://img.shields.io/badge/functions-60+-orange.svg)](https://github.com/RanaEhtashamAli/py-stats)
[![Educational](https://img.shields.io/badge/educational-focus-blue.svg)](https://github.com/RanaEhtashamAli/py-stats)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25101950.svg)](https://doi.org/10.5281/zenodo.25101950)

A pure-Python module providing comprehensive statistics functions similar to those found on scientific calculators. This package offers over 60 statistics functions for both univariate and multivariate analysis.

**Educational Focus**: Perfect for learning statistics, programming, and data science with clear mathematical implementations and comprehensive examples.

## 📊 Project Status

✅ **Complete and Ready for Use**

- **Version**: 2.0.0
- **Functions**: 59 statistical functions (42 univariate, 17 multivariate)
- **Testing**: 100% test coverage with comprehensive unit tests
- **Documentation**: Complete with examples and mathematical formulas
- **Educational Value**: High-quality learning resource
- **License**: MIT License (permissive and open)
- **Repository**: [GitHub](https://github.com/RanaEhtashamAli/py-stats)

## 🚀 Quick Links

- **📦 PyPI Package**: [python-stats on PyPI](https://pypi.org/project/python-stats/)
- **🐙 GitHub Repository**: [RanaEhtashamAli/py-stats](https://github.com/RanaEhtashamAli/py-stats)
- **📖 Documentation**: [README](https://github.com/RanaEhtashamAli/py-stats#readme)
- **🐛 Issues**: [GitHub Issues](https://github.com/RanaEhtashamAli/py-stats/issues)
- **💬 Discussions**: [GitHub Discussions](https://github.com/RanaEhtashamAli/py-stats/discussions)

## 📋 Table of Contents

- [Project Status](#-project-status)
- [Quick Links](#-quick-links)
- [Features](#features)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Upgrading to 2.0](#upgrading-to-20)
- [Documentation](#documentation)
- [Package Structure](#-package-structure)
- [Requirements](#requirements)
- [Testing](#testing)
- [Performance Notes](#performance-notes)
- [Conventions](#conventions)
- [Educational Focus](#-educational-focus)
- [License](#license)
- [Contributing](#contributing)
- [Acknowledgments](#-acknowledgments)
- [Support](#-support)

## Features

### Univariate Statistics
- **Means**: arithmetic, harmonic, geometric, and quadratic means
- **Central Tendency**: median, mode, midrange, trimean
- **Angular Statistics**: mean of angular quantities
- **Averages**: running and weighted averages
- **Quantiles**: quartiles, hinges, and quantiles
- **Dispersion**: variance and standard deviation (sample and population)
- **Deviation Measures**: average deviation and median average deviation (MAD)
- **Shape**: skewness and kurtosis
- **Error**: standard error of the mean
- **Robust Statistics**: winsorized mean, trimmed mean, interquartile range, range, coefficient of variation
- **Order Statistics**: percentile rank, deciles, percentiles
- **Shape and Distribution**: coefficient of skewness, coefficient of kurtosis, normality test
- **Central Tendency Alternatives**: winsorized median, midhinge
- **Probability and Distribution**: z-score, t-score, percentile from z-score, confidence intervals
- **Time Series**: moving average, exponential smoothing, seasonal decomposition

### Multivariate Statistics
- **Correlation**: Pearson's, Spearman's, Kendall's tau, Q-correlation, point-biserial correlation
- **Covariance**: sample and population covariance
- **Regression**: simple linear, multiple linear, polynomial regression, residual analysis
- **Sums**: Sxx, Syy, and Sxy calculations
- **Association Measures**: chi-square test, Cramer's V, contingency coefficient

## Installation

### From PyPI (Recommended)
```bash
pip install python-stats
```

### From GitHub
```bash
pip install git+https://github.com/RanaEhtashamAli/py-stats.git
```

### Development Installation
```bash
git clone https://github.com/RanaEhtashamAli/py-stats.git
cd py-stats
pip install -e .
```

## Quick Start

```python
import py_stats as ps

# Basic statistics
data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
print(f"Mean: {ps.arithmetic_mean(data)}")
print(f"Median: {ps.median(data)}")
print(f"Standard Deviation: {ps.standard_deviation(data)}")

# Robust statistics
print(f"IQR: {ps.interquartile_range(data)}")
print(f"Coefficient of Variation: {ps.coefficient_of_variation(data)}")

# Multivariate analysis
x = [1, 2, 3, 4, 5]
y = [2, 4, 5, 4, 5]
print(f"Pearson Correlation: {ps.pearson_correlation(x, y)}")
print(f"Spearman Correlation: {ps.spearman_correlation(x, y)}")

# Regression
slope, intercept, r_squared = ps.linear_regression(x, y)
print(f"Regression: y = {slope:.2f}x + {intercept:.2f}, R² = {r_squared:.3f}")
```

## Upgrading to 2.0

2.0.0 is a correctness release. Several functions returned confidently wrong
numbers rather than failing, so nothing looked broken. Every change was
checked against `scipy`, `numpy` or the standard library's `statistics`.

Full detail is in [CHANGELOG.md](CHANGELOG.md). The changes that need action:

### `q_correlation` now means Yule's Q

The old `q_correlation` was not a correlation at all. It is unchanged but
renamed, so migration is a find-and-replace:

```python
# 1.0.1
q_correlation(prices, volumes)

# 2.0.0 -- identical numbers
product_concentration_ratio(prices, volumes)
```

`q_correlation` now implements [Yule's Q](#q_correlation--yules-q) for two
binary variables. Passing continuous data raises `ValueError`, which is how
your existing call sites announce themselves.

### Other breaking changes

| Change | What to do |
|---|---|
| `polynomial_regression` returns coefficients **highest degree first** (like `numpy.polyfit`): `[a, b, c]` for `a*x**2 + b*x + c` | Reverse your indexing, or `list(reversed(coeffs))` |
| `kendall_tau` computes **tau-b**, not tau-a | Values change when your data has ties; tau-b is what `scipy` returns |
| `spearman_correlation` and `kendall_tau` raise when a variable is constant | Previously Spearman returned `1.0` here, which was wrong |
| `angular_mean` raises when the angles cancel, e.g. `[0, 90, 180, 270]` | There is no mean direction; previously it returned an angle built from floating-point noise |
| `simple_normality_test` raises for fewer than 10 points | Previously returned `False`, confusing "not normal" with "cannot tell" |
| Numeric strings and booleans are rejected | `arithmetic_mean([1, "2", 3])` used to return `2.0`; convert your input first |
| `requires-python` is now `>=3.8` | 3.7 never actually worked: the package uses `math.prod` |
| `numpy` is no longer a dependency | Nothing to do; it was required but never used |
| `trimmed_mean`, `winsorized_mean` and `winsorized_median` trim **`floor(n * percent / 100)`** values per end, not `round(...)` | Values change whenever the fraction reached `.5`; at n=11, percent=25 the old code dropped 3 per end instead of 2. `scipy` and R both floor |
| `hinges` returns **Tukey's** hinges: an odd-sized sample's median belongs to *both* halves | Values change at every odd n. For 1..9 it now returns `(3.0, 7.0)`, previously `(2.5, 7.5)`. `midhinge` moves with it. For the old numbers use interpolated `quartiles` |

### Results that change without an API change

These were bugs. If you relied on the old output, it was wrong:

- **Multiple regression with two or more predictors** returned all-zero
  coefficients. It now solves the regression properly.
- **Chi-square p-values** could reverse a significance decision at
  alpha = 0.05.
- **Confidence intervals for a mean** now use the Student t distribution.
  The old normal approximation was about 30% too narrow at n = 5.
- **Spearman with tied values** now uses midranks.
- **Point-biserial correlation** now agrees with Pearson's r, which it equals
  by definition.
- **Kendall's tau** classified pairs by the *product* of the two differences,
  which underflows to `0.0` when both are tiny. A concordant pair then counted
  as neither concordant, discordant nor tied, so it vanished from the
  numerator while staying in the denominator.
  `kendall_tau([1e-310, 2e-310, 3e-310, 4e-310], ...)` against itself returned
  `0.0` instead of `1.0`. It now compares signs.
- **`trimmed_mean(data, 50)`** raised `ValueError: No data remaining after
  trimming` on an even-sized sample. The trim count is now capped so a result
  always exists.

## Conventions

Several of these statistics have more than one defensible definition, and
tools disagree, so the table below records the exact convention behind each
function where the choice is not obvious. Every row is pinned by a test in
`tests/test_differential.py` that checks the function against the named
reference on random inputs — these are claims you can run, not assertions.
A dash means there is no single reference implementation to compare against,
and the test checks the formula directly instead.

| Function | Convention | Reference it matches |
|---|---|---|
| `variance`, `standard_deviation` | sample, `ddof=1` | `statistics.variance`, `numpy.var(ddof=1)` |
| `skewness`, `coefficient_of_skewness` | Fisher-Pearson **G1** (sample-corrected) | `scipy.stats.skew(bias=False)` |
| `kurtosis`, `coefficient_of_kurtosis` | sample **excess** kurtosis G2 — a normal sample sits near **0**, not 3 | `scipy.stats.kurtosis(bias=False)` |
| `coefficient_of_variation` | sample SD / mean, as a **decimal** (0.25, not 25%) | — (`scipy.stats.variation` uses the *population* SD) |
| `percentile`, `quantile`, `quartiles` | linear interpolation between order statistics | `numpy.percentile` (default `linear`) |
| `interquartile_range` | Q3 − Q1 from those quartiles | `scipy.stats.iqr` |
| `hinges`, `midhinge` | **Tukey's hinges**: median of each half, an odd n's median in *both* halves | R's `fivenum()` |
| `trimean` | `(Q1 + 2·Q2 + Q3) / 4` using **interpolated quartiles**, not hinges | — (Tukey's original uses hinges; use `hinges()` for that form) |
| `trimmed_mean`, `winsorized_mean`, `winsorized_median` | `floor(n · percent / 100)` per end, capped at `(n-1)//2` so the ends cannot overlap | `scipy.stats.trim_mean`, `scipy.stats.mstats.winsorize`, R's `mean(trim=)` |
| `median_absolute_deviation` | raw MAD, **no** 1.4826 consistency factor | `scipy.stats.median_abs_deviation(scale=1)` |
| `spearman_correlation` | **midranks** for ties | `scipy.stats.spearmanr` |
| `kendall_tau` | **tau-b** (tie-corrected) | `scipy.stats.kendalltau` |
| `point_biserial_correlation` | Pearson's r with the binary variable as 0/1 — equal by definition | `scipy.stats.pointbiserialr` |
| `covariance` | sample, `ddof=1` | `numpy.cov(ddof=1)` |
| `polynomial_regression` | coefficients **highest degree first** | `numpy.polyfit` |
| `confidence_interval_mean` | **Student t** with n−1 df | `scipy.stats.t.ppf` |
| `confidence_interval_proportion` | **Wald** (normal approximation), both bounds clamped into [0, 1] — *not* Wilson | — |
| `z_score` | sample SD (`ddof=1`) | `scipy.stats.zscore(ddof=1)` |
| `chi_square_test` | Pearson chi-square, **no** Yates continuity correction; the p-value is the upper tail computed directly, so far-tail values stay accurate instead of collapsing to `0.0` via `1 - cdf` | `scipy.stats.chi2_contingency(correction=False)` |
| `mode` | **all** modal values, as a list | `statistics.multimode` |

Two notes on naming:

- **`coefficient_of_skewness` and `coefficient_of_kurtosis` are aliases** of
  `skewness` and `kurtosis` — the identical G1 and G2 values, kept for readers
  who know the statistics by those names. Neither is a different (mode- or
  median-based) Pearson coefficient.
- **`simple_normality_test` is a heuristic, not a hypothesis test.** It
  returns `abs(skewness) < 1.0 and abs(kurtosis) < 2.0` — a bool, from fixed
  bounds. It is not Shapiro-Wilk, D'Agostino or Anderson-Darling, there is no
  p-value, and it should not be used to justify a statistical decision. For
  that, use `scipy.stats.shapiro` or `scipy.stats.normaltest`. It raises for
  fewer than 10 points rather than guessing.

## Documentation

### Univariate Functions

#### Means
- `arithmetic_mean(data)`: Arithmetic mean
- `harmonic_mean(data)`: Harmonic mean
- `geometric_mean(data)`: Geometric mean
- `quadratic_mean(data)`: Quadratic mean (RMS)

#### Central Tendency
- `median(data)`: Median
- `mode(data)`: Mode
- `midrange(data)`: Midrange
- `trimean(data)`: Trimean

#### Quantiles
- `quartiles(data)`: First, second, and third quartiles
- `hinges(data)`: Lower and upper hinges
- `quantile(data, q)`: Quantile at specified probability

#### Dispersion
- `variance(data, population=False)`: Variance (sample or population)
- `standard_deviation(data, population=False)`: Standard deviation
- `average_deviation(data)`: Average absolute deviation
- `median_absolute_deviation(data)`: Median absolute deviation (MAD)

#### Shape
- `skewness(data)`: Skewness coefficient
- `kurtosis(data)`: Kurtosis coefficient

#### Robust Statistics
- `winsorized_mean(data, percent=10.0)`: Winsorized mean
- `trimmed_mean(data, percent=10.0)`: Trimmed mean
- `interquartile_range(data)`: Interquartile range (IQR)
- `range_value(data)`: Range (max - min)
- `coefficient_of_variation(data)`: Coefficient of variation

#### Order Statistics
- `percentile_rank(data, value)`: Percentile rank of a value
- `deciles(data)`: All deciles (10th, 20th, ..., 90th percentiles)
- `percentile(data, p)`: pth percentile (0-100)

#### Shape and Distribution
- `coefficient_of_skewness(data)`: Standardized skewness
- `coefficient_of_kurtosis(data)`: Standardized kurtosis
- `simple_normality_test(data)`: Basic normality test

#### Central Tendency Alternatives
- `winsorized_median(data, percent=10.0)`: Winsorized median
- `midhinge(data)`: Midhinge

#### Probability and Distribution
- `z_score(data, value)`: Z-score of a value
- `t_score(data, value)`: T-score of a value
- `percentile_from_z_score(z)`: Percentile from z-score
- `confidence_interval_mean(data, confidence=0.95)`: Confidence interval for mean
- `confidence_interval_proportion(successes, total, confidence=0.95)`: Confidence interval for proportion

#### Time Series
- `moving_average(data, window=3)`: Simple moving average
- `exponential_smoothing(data, alpha=0.3)`: Exponential smoothing
- `seasonal_decomposition_simple(data, period=4)`: Simple seasonal decomposition

#### Specialized
- `angular_mean(data, degrees=True)`: Mean of angular quantities
- `running_average(data, window=3)`: Running average
- `weighted_average(data, weights)`: Weighted average
- `standard_error_mean(data)`: Standard error of the mean

### Multivariate Functions

#### Correlation

- `pearson_correlation(x, y)`: Pearson's r. Straight-line relationship between
  two continuous variables, -1 to 1.
- `spearman_correlation(x, y)`: Spearman's rho. Pearson on the ranks, so it
  catches any consistently increasing or decreasing relationship, not just a
  straight line. Ties take the midrank. Raises if a variable is constant.
- `kendall_tau(x, y)`: Kendall's tau-b. Counts concordant against discordant
  pairs, correcting for ties. Matches `scipy.stats.kendalltau`.
- `point_biserial_correlation(continuous, binary)`: one continuous and one
  binary variable. Equals Pearson's r computed on the same data.
- `q_correlation(x, y)`: **Yule's Q.** Association between **two binary**
  variables, -1 to 1. See below.
- `product_concentration_ratio(x, y)`: **not a correlation.** How evenly spread
  the products `x*y` are, 0 to 1. See below.

##### Choosing between them

| Your data | Use |
|---|---|
| Two continuous variables, straight-line relationship | `pearson_correlation` |
| Two continuous variables, any monotonic relationship | `spearman_correlation` |
| Two continuous variables, small sample or many ties | `kendall_tau` |
| One continuous, one yes/no | `point_biserial_correlation` |
| Two yes/no variables | `q_correlation` (Yule's Q) |

##### `q_correlation` — Yule's Q

Takes two **binary** variables (booleans, or the numbers 0 and 1) and measures
how strongly they go together. Built from the 2x2 table of counts:

|  | y = 1 | y = 0 |
|---|---|---|
| **x = 1** | a | b |
| **x = 0** | c | d |

as `Q = (ad - bc) / (ad + bc)`, which is the same as `(OR - 1) / (OR + 1)` for
the odds ratio `OR = ad / bc`.

- `+1` — perfect positive association. Reached as soon as `b` or `c` is empty.
- `0` — no association; the odds ratio is 1.
- `-1` — perfect negative association.

```python
from py_stats import q_correlation

owns_car     = [1, 1, 1, 0, 0, 0, 1, 0]
commutes_far = [1, 1, 0, 0, 0, 1, 1, 0]

q_correlation(owns_car, commutes_far)       # 0.8
q_correlation([1, 1, 1, 0, 0, 0], [1, 1, 1, 0, 0, 0])   # 1.0
q_correlation([1, 1, 0, 0], [1, 0, 1, 0])               # 0.0
```

Raises `ValueError` if the data is not binary, if the two lists differ in
length, or if either variable is constant — a constant variable empties a row
or column of the table, leaving no association to measure.

Passing continuous data raises rather than returning a number, which is
deliberate: it tells you the call needs `pearson_correlation` or
`spearman_correlation` instead.

##### `product_concentration_ratio` — not a correlation

Multiplies each `x` by its matching `y` and reports how **even** those products
are: the geometric mean divided by the arithmetic mean. It is `1.0` when every
product is identical and falls towards `0` as they spread apart. It is a
concentration (inequality) index.

It says nothing about whether `x` and `y` are related, and the numbers make
that plain:

| Data | `product_concentration_ratio` | `pearson_correlation` |
|---|---|---|
| `x` and `y` identical, rise together | 0.617 | +1.00 |
| `y` is `x` reversed, perfect opposite | 0.970 | -1.00 |
| products all equal: `[1,2,4]` x `[4,2,1]` | 1.000 | -0.93 |

Perfectly correlated data scores *lower* than perfectly anti-correlated data,
and the function can never return a negative value. Use it when you genuinely
want to know how uniform a set of products is; reach for
`pearson_correlation`, `spearman_correlation` or `kendall_tau` for anything
about a relationship.

Requires every `x*y` product to be strictly positive, since the geometric mean
of a negative number is undefined.

```python
from py_stats import product_concentration_ratio

product_concentration_ratio([1, 2, 4], [4, 2, 1])   # 1.0  -- products all 4
product_concentration_ratio([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])   # 0.7514...
```

> **Renamed in 2.0.0.** This was called `q_correlation` up to 1.0.1. The
> implementation is unchanged, so the same inputs give the same numbers. See
> [Upgrading to 2.0](#upgrading-to-20).

#### Covariance
- `covariance(x, y, population=False)`: Covariance (sample or population)

#### Regression
- `linear_regression(x, y)`: Simple linear regression
- `multiple_linear_regression(x_vars, y)`: Multiple linear regression
- `polynomial_regression(x, y, degree=2)`: Polynomial regression
- `residual_analysis(x, y)`: Residual analysis

#### Sums
- `sum_xx(x)`: Sum of squared deviations (Sxx)
- `sum_yy(y)`: Sum of squared deviations (Syy)
- `sum_xy(x, y)`: Sum of cross-products (Sxy)

#### Association Measures
- `chi_square_test(observed)`: Chi-square test of independence
- `cramers_v(observed)`: Cramer's V association measure
- `contingency_coefficient(observed)`: Contingency coefficient

## 📁 Package Structure

```
py-stats/
├── py_stats/
│   ├── __init__.py          # Package initialization (v2.0.0)
│   ├── univariate.py        # 42 univariate functions
│   └── multivariate.py      # 17 multivariate functions
├── tests/
│   ├── test_univariate.py   # Comprehensive univariate tests
│   └── test_multivariate.py # Comprehensive multivariate tests
├── examples/
│   ├── basic_usage.py       # Basic usage examples
│   └── advanced_usage.py    # Advanced usage examples
├── setup.py                 # Package configuration
├── pyproject.toml          # Modern packaging config
├── README.md               # This documentation
├── LICENSE                 # MIT License
└── .gitignore             # Git ignore patterns
```

## Requirements

- Python 3.7 or higher
- NumPy 1.19.0 or higher

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

### License Summary

The MIT License is a permissive license that allows you to:
- ✅ Use the software for any purpose
- ✅ Modify the software
- ✅ Distribute the software
- ✅ Distribute modified versions
- ✅ Use it commercially

The only requirement is that the original license and copyright notice must be included in any substantial portions of the software.

## Contributing

We welcome contributions to make python-stats even better! Here's how you can help:

### 🤝 How to Contribute

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Make your changes** and add tests for new functionality
4. **Run the tests**: `python -m pytest tests/ -v`
5. **Commit your changes**: `git commit -m 'Add amazing feature'`
6. **Push to the branch**: `git push origin feature/amazing-feature`
7. **Open a Pull Request**

### 📋 Contribution Guidelines

- **Code Style**: Follow PEP 8 and use Black for formatting
- **Documentation**: Add docstrings for new functions
- **Tests**: Include tests for new functionality
- **Educational Focus**: Keep the educational value in mind
- **Mathematical Accuracy**: Ensure statistical formulas are correct

### 🐛 Reporting Issues

If you find a bug or have a feature request, please open an issue on GitHub with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Python version and environment details

## Testing

Run the test suite:

```bash
python -m pytest tests/ -v
```

## Performance Notes

This package is designed for educational purposes and small to medium-sized datasets. For large-scale data analysis, consider using NumPy, SciPy, or Pandas for better performance.

## 🎓 Educational Focus

This package is specifically designed for educational purposes and serves as an excellent resource for:

### 📚 Learning Applications
- **Statistics Courses**: Covers undergraduate statistics curriculum
- **Programming Education**: Demonstrates Python package development
- **Research Methods**: Practical statistical analysis tools
- **Data Science**: Foundation for more advanced analysis

### 🎯 Key Educational Features
- **Mathematical Transparency**: Clear implementation of statistical formulas
- **Comprehensive Examples**: Step-by-step usage demonstrations
- **Pure Python**: Easy to understand and modify
- **Well-Documented**: Detailed docstrings with mathematical explanations
- **Test-Driven**: All functions thoroughly tested for accuracy

### 💡 Use Cases
- **Classroom Teaching**: Interactive statistics demonstrations
- **Self-Learning**: Understanding statistical concepts through code
- **Research Projects**: Small-scale statistical analysis
- **Code Review**: Learning Python best practices
- **Portfolio Projects**: Showcasing statistical programming skills

The code is well-documented with clear mathematical formulas and examples, making it ideal for educational use.

## 🙏 Acknowledgments

- **NumPy**: For efficient numerical computations
- **Scientific Community**: For statistical formulas and methodologies
- **Open Source Community**: For inspiration and best practices
- **Educational Institutions**: For feedback and testing

## 📞 Support

If you have questions, suggestions, or need help:

- **Issues**: [GitHub Issues](https://github.com/RanaEhtashamAli/py-stats/issues)
- **Discussions**: [GitHub Discussions](https://github.com/RanaEhtashamAli/py-stats/discussions)
- **Documentation**: This README and function docstrings
- **Examples**: Check the `examples/` directory for usage demonstrations

---

**Made with ❤️ for the educational community** 