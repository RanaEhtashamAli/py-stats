"""
Multivariate statistics functions for py-stats package.

This module provides comprehensive multivariate statistical analysis functions
including correlation coefficients, covariance, regression analysis, and
association measures.
"""

import math
import numbers
from typing import List, Union, Tuple, Optional

from .univariate import _validate_data, arithmetic_mean


def pearson_correlation(x: List[Union[int, float]], y: List[Union[int, float]]) -> float:
    """
    Calculate Pearson's correlation coefficient.
    
    Args:
        x: First variable data
        y: Second variable data
        
    Returns:
        Pearson correlation coefficient (-1 to 1)
        
    Example:
        >>> pearson_correlation([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
        0.7745966692414834
    """
    x = _validate_data(x)
    y = _validate_data(y)
    
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")
    
    if len(x) < 2:
        raise ValueError("At least 2 data points required")
    
    n = len(x)
    sum_x = sum(x)
    sum_y = sum(y)
    sum_xy = sum(xi * yi for xi, yi in zip(x, y))
    sum_x2 = sum(xi ** 2 for xi in x)
    sum_y2 = sum(yi ** 2 for yi in y)
    
    numerator = n * sum_xy - sum_x * sum_y
    denominator = math.sqrt((n * sum_x2 - sum_x ** 2) * (n * sum_y2 - sum_y ** 2))
    
    if denominator == 0:
        return 0.0
    
    return numerator / denominator


def product_concentration_ratio(x: List[Union[int, float]], y: List[Union[int, float]]) -> float:
    """
    Ratio of the geometric to the arithmetic mean of the paired products x*y.

    This measures how EVEN the products are, not whether x and y are related.
    It is 1 when every product is identical and falls towards 0 as they spread
    apart, so it is a concentration (inequality) index rather than a
    correlation. It cannot express direction and never goes negative.

    This function was called q_correlation up to version 1.0.1, which was
    misleading: anti-correlated data scores higher than perfectly correlated
    data under it. q_correlation now implements Yule's Q. For the strength and
    direction of a relationship use pearson_correlation, spearman_correlation
    or kendall_tau.

    Requires every x*y product to be strictly positive, since the geometric
    mean of a negative number is undefined.

    Args:
        x: First variable data
        y: Second variable data

    Returns:
        Ratio in (0, 1]

    Example:
        >>> product_concentration_ratio([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
        0.7514157873352774
        >>> product_concentration_ratio([1, 2, 4], [4, 2, 1])  # products all 4
        1.0
    """
    x = _validate_data(x)
    y = _validate_data(y)
    
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")
    
    if len(x) < 2:
        raise ValueError("At least 2 data points required")
    
    products = [xi * yi for xi, yi in zip(x, y)]

    # The geometric mean is only defined for positive values. A single negative
    # product used to surface as "math domain error" from inside math.pow.
    if any(pr <= 0 for pr in products):
        raise ValueError(
            "This index requires every x*y product to be positive; "
            "it is undefined for data with differing signs or zeros"
        )

    # Sum of logs rather than prod-then-root, which overflows for large inputs.
    geometric_mean = math.exp(
        math.fsum(math.log(pr) for pr in products) / len(products)
    )
    arithmetic_mean_products = arithmetic_mean(products)

    if arithmetic_mean_products == 0:
        return 0.0

    return geometric_mean / arithmetic_mean_products


def q_correlation(x: List[Union[int, float, bool]], y: List[Union[int, float, bool]]) -> float:
    """
    Calculate Yule's Q, the association between two binary variables.

    Yule's Q is the standard coefficient named Q. It is built from the 2x2
    table of counts

        a = both 1      b = x is 1, y is 0
        c = x is 0, y is 1      d = both 0

    as (ad - bc) / (ad + bc), which is equivalent to (OR - 1) / (OR + 1) for
    the odds ratio OR = ad / bc. It runs from -1 (perfect negative
    association) through 0 (none) to +1 (perfect positive association), and
    reaches +-1 as soon as any one cell is empty.

    Both variables must be binary: booleans, or the numbers 0 and 1. For two
    continuous variables use pearson_correlation or spearman_correlation.

    Args:
        x: First binary variable
        y: Second binary variable

    Returns:
        Yule's Q, between -1 and 1

    Raises:
        ValueError: If the inputs are not binary, differ in length, or leave
            a margin of the table empty, which makes Q undefined.

    Example:
        >>> q_correlation([1, 1, 1, 0, 0, 0], [1, 1, 1, 0, 0, 0])
        1.0
        >>> q_correlation([1, 1, 0, 0], [1, 0, 1, 0])
        0.0
    """
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")

    if len(x) < 2:
        raise ValueError("At least 2 data points required")

    def as_binary(values, name):
        out = []
        for v in values:
            if isinstance(v, bool):
                out.append(1 if v else 0)
            elif isinstance(v, numbers.Real) and float(v) in (0.0, 1.0):
                out.append(int(v))
            else:
                raise ValueError(
                    f"{name} must contain only booleans or 0/1 values"
                )
        return out

    xb = as_binary(x, "x")
    yb = as_binary(y, "y")

    a = sum(1 for xi, yi in zip(xb, yb) if xi == 1 and yi == 1)
    b = sum(1 for xi, yi in zip(xb, yb) if xi == 1 and yi == 0)
    c = sum(1 for xi, yi in zip(xb, yb) if xi == 0 and yi == 1)
    d = sum(1 for xi, yi in zip(xb, yb) if xi == 0 and yi == 0)

    # An empty row or column means one variable never varies, so there is no
    # association to measure and both ad and bc are zero.
    if (a + b) == 0 or (c + d) == 0 or (a + c) == 0 or (b + d) == 0:
        raise ValueError(
            "Yule's Q is undefined when either variable is constant"
        )

    return (a * d - b * c) / (a * d + b * c)


def covariance(x: List[Union[int, float]], y: List[Union[int, float]], population: bool = False) -> float:
    """
    Calculate covariance between two variables.
    
    Args:
        x: First variable data
        y: Second variable data
        population: If True, calculate population covariance (n denominator)
                   If False, calculate sample covariance (n-1 denominator)
        
    Returns:
        Covariance
        
    Example:
        >>> covariance([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
        1.5
    """
    x = _validate_data(x)
    y = _validate_data(y)
    
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")
    
    if len(x) < 2:
        raise ValueError("At least 2 data points required")
    
    mean_x = arithmetic_mean(x)
    mean_y = arithmetic_mean(y)
    
    sum_xy = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y))
    
    denominator = len(x) if population else len(x) - 1
    return sum_xy / denominator


def linear_regression(x: List[Union[int, float]], y: List[Union[int, float]]) -> Tuple[float, float, float]:
    """
    Perform simple linear regression.
    
    Args:
        x: Independent variable data
        y: Dependent variable data
        
    Returns:
        Tuple of (slope, intercept, r_squared)
        
    Example:
        >>> slope, intercept, r_squared = linear_regression([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
        >>> print(f"y = {slope:.2f}x + {intercept:.2f}, R-squared = {r_squared:.3f}")
        y = 0.60x + 2.20, R-squared = 0.600
    """
    x = _validate_data(x)
    y = _validate_data(y)
    
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")
    
    if len(x) < 2:
        raise ValueError("At least 2 data points required")
    
    n = len(x)
    sum_x = sum(x)
    sum_y = sum(y)
    sum_xy = sum(xi * yi for xi, yi in zip(x, y))
    sum_x2 = sum(xi ** 2 for xi in x)
    
    # Calculate slope and intercept
    # A constant x has no spread to regress against; without this the division
    # surfaced as a bare ZeroDivisionError.
    denominator = n * sum_x2 - sum_x ** 2
    if denominator == 0:
        raise ValueError(
            "Cannot fit a line when x has no variation (all x values are equal)"
        )

    slope = (n * sum_xy - sum_x * sum_y) / denominator
    intercept = (sum_y - slope * sum_x) / n
    
    # Calculate R-squared
    mean_y = arithmetic_mean(y)
    ss_tot = sum((yi - mean_y) ** 2 for yi in y)
    ss_res = sum((yi - (slope * xi + intercept)) ** 2 for xi, yi in zip(x, y))
    
    # R-squared has no meaning when y is constant: there is no variance to
    # explain. Reported as 0.0 (a float, so the return type does not change
    # with the data) rather than 1.0, which would claim a perfect fit.
    r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0.0
    
    return slope, intercept, r_squared


def sum_xx(x: List[Union[int, float]]) -> float:
    """
    Calculate sum of squared deviations from mean (Sxx).
    
    Args:
        x: Variable data
        
    Returns:
        Sum of squared deviations
        
    Example:
        >>> sum_xx([1, 2, 3, 4, 5])
        10.0
    """
    x = _validate_data(x)
    mean_x = arithmetic_mean(x)
    return sum((xi - mean_x) ** 2 for xi in x)


def sum_yy(y: List[Union[int, float]]) -> float:
    """
    Calculate sum of squared deviations from mean (Syy).
    
    Args:
        y: Variable data
        
    Returns:
        Sum of squared deviations
        
    Example:
        >>> sum_yy([2, 4, 5, 4, 5])
        6.0
    """
    y = _validate_data(y)
    mean_y = arithmetic_mean(y)
    return sum((yi - mean_y) ** 2 for yi in y)


def sum_xy(x: List[Union[int, float]], y: List[Union[int, float]]) -> float:
    """
    Calculate sum of cross-products of deviations (Sxy).
    
    Args:
        x: First variable data
        y: Second variable data
        
    Returns:
        Sum of cross-products
        
    Example:
        >>> sum_xy([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
        6.0
    """
    x = _validate_data(x)
    y = _validate_data(y)
    
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")
    
    mean_x = arithmetic_mean(x)
    mean_y = arithmetic_mean(y)
    
    return sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y))


# Additional correlation functions

def spearman_correlation(x: List[Union[int, float]], y: List[Union[int, float]]) -> float:
    """
    Calculate Spearman's rank correlation coefficient.
    
    Spearman correlation measures the strength of monotonic relationship.
    
    Args:
        x: First variable data
        y: Second variable data
        
    Returns:
        Spearman correlation coefficient (-1 to 1)
        
    Example:
        >>> spearman_correlation([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
        0.7378647873726218
    """
    x = _validate_data(x)
    y = _validate_data(y)
    
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")
    
    if len(x) < 2:
        raise ValueError("At least 2 data points required")
    
    # Create rank mappings
    def get_ranks(data):
        """Rank with ties averaged (the midrank), as Spearman requires.

        Assigning tied values distinct index-ordered ranks made the measure
        depend on input order and reported a perfect 1.0 for data that was
        merely non-decreasing.
        """
        order = sorted(range(len(data)), key=lambda i: data[i])
        ranks = [0.0] * len(data)
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and data[order[j + 1]] == data[order[i]]:
                j += 1
            midrank = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                ranks[order[k]] = midrank
            i = j + 1
        return ranks
    
    rank_x = get_ranks(x)
    rank_y = get_ranks(y)
    
    # Calculate correlation using Pearson's formula on ranks
    n = len(rank_x)
    sum_rank_x = sum(rank_x)
    sum_rank_y = sum(rank_y)
    sum_rank_xy = sum(rx * ry for rx, ry in zip(rank_x, rank_y))
    sum_rank_x2 = sum(rx ** 2 for rx in rank_x)
    sum_rank_y2 = sum(ry ** 2 for ry in rank_y)
    
    numerator = n * sum_rank_xy - sum_rank_x * sum_rank_y
    denominator = math.sqrt((n * sum_rank_x2 - sum_rank_x ** 2) * (n * sum_rank_y2 - sum_rank_y ** 2))

    # A constant variable has no ranking to correlate with. Returning 0.0 here
    # would assert independence we cannot know; the old code reached this only
    # by accident and returned 1.0 for a constant y.
    if denominator == 0:
        raise ValueError(
            "Spearman correlation is undefined when a variable is constant"
        )

    return numerator / denominator


def kendall_tau(x: List[Union[int, float]], y: List[Union[int, float]]) -> float:
    """
    Calculate Kendall's tau correlation coefficient.
    
    Kendall's tau measures ordinal association between variables.
    
    Args:
        x: First variable data
        y: Second variable data
        
    Returns:
        Kendall's tau coefficient (-1 to 1)
        
    Example:
        >>> kendall_tau([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
        0.6708203932499369
    """
    x = _validate_data(x)
    y = _validate_data(y)
    
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")
    
    if len(x) < 2:
        raise ValueError("At least 2 data points required")
    
    n = len(x)
    concordant = 0
    discordant = 0
    ties_x = 0
    ties_y = 0

    for i in range(n):
        for j in range(i + 1, n):
            # Classify on the signs of the two differences, never on their
            # product. A product underflows to 0.0 when both differences are
            # tiny -- (1e-300 - 0.0) ** 2 is exactly 0.0 -- and the pair then
            # looked tied on neither variable, so it fell out of the numerator
            # while staying in the denominator. [1e-310, 2e-310, 3e-310,
            # 4e-310] against itself reported tau = 0.0 instead of 1.0.
            x_sign = (x[i] > x[j]) - (x[i] < x[j])
            y_sign = (y[i] > y[j]) - (y[i] < y[j])

            if x_sign == 0 or y_sign == 0:
                # Tied on at least one variable. These were previously left in
                # the denominator untouched (tau-a), which silently reported a
                # different statistic than the tau-b every other tool returns.
                if x_sign == 0:
                    ties_x += 1
                if y_sign == 0:
                    ties_y += 1
            elif x_sign == y_sign:
                concordant += 1
            else:
                discordant += 1

    total_pairs = n * (n - 1) / 2

    # tau-b normalises by the pairs that were actually comparable on each
    # variable, so ties do not drag the coefficient towards zero.
    denominator = math.sqrt((total_pairs - ties_x) * (total_pairs - ties_y))

    if denominator == 0:
        raise ValueError(
            "Kendall's tau is undefined when every pair is tied on a variable"
        )

    return (concordant - discordant) / denominator


def point_biserial_correlation(x: List[Union[int, float]], y: List[bool]) -> float:
    """
    Calculate point-biserial correlation coefficient.
    
    Point-biserial correlation measures the relationship between a continuous
    variable and a binary variable.
    
    Args:
        x: Continuous variable data
        y: Binary variable data (True/False or 1/0)
        
    Returns:
        Point-biserial correlation coefficient (-1 to 1)
        
    Example:
        >>> point_biserial_correlation([1, 2, 3, 4, 5], [False, False, True, True, True])
        0.8660254037844385
    """
    x = _validate_data(x)
    
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")
    
    if len(x) < 2:
        raise ValueError("At least 2 data points required")
    
    # Convert boolean to numeric. "1 if yi else 0" accepted any truthy object,
    # so a stray string like "maybe" was silently counted as the 1 group.
    y_numeric = []
    for yi in y:
        if isinstance(yi, bool):
            y_numeric.append(1 if yi else 0)
        elif isinstance(yi, numbers.Real) and float(yi) in (0.0, 1.0):
            y_numeric.append(int(yi))
        else:
            raise ValueError(
                "Binary variable must contain only booleans or 0/1 values"
            )
    
    # Calculate means for each group
    group_1 = [xi for xi, yi in zip(x, y_numeric) if yi == 1]
    group_0 = [xi for xi, yi in zip(x, y_numeric) if yi == 0]
    
    if not group_1 or not group_0:
        return 0.0
    
    mean_1 = arithmetic_mean(group_1)
    mean_0 = arithmetic_mean(group_0)
    
    # Calculate standard deviation
    # Population SD (divide by n). The point-biserial coefficient is defined to
    # equal Pearson's r on the same data; using the sample SD (n-1) made the
    # two disagree, e.g. -0.7746 against Pearson's -0.8660.
    std_x = math.sqrt(sum_xx(x) / len(x))
    
    if std_x == 0:
        return 0.0
    
    # Calculate proportions
    p = len(group_1) / len(x)
    q = 1 - p
    
    # Point-biserial correlation formula
    return (mean_1 - mean_0) / std_x * math.sqrt(p * q)


# Multiple regression functions

def multiple_linear_regression(x_vars: List[List[Union[int, float]]], y: List[Union[int, float]]) -> Tuple[List[float], float, float]:
    """
    Perform multiple linear regression.
    
    Args:
        x_vars: List of independent variable data (each inner list is one variable)
        y: Dependent variable data
        
    Returns:
        Tuple of (coefficients, intercept, r_squared)
        
    Example:
        >>> x1 = [1, 2, 3, 4, 5]
        >>> x2 = [1, 1, 2, 3, 5]
        >>> y = [1 + 2 * a + 3 * b for a, b in zip(x1, x2)]
        >>> coeffs, intercept, r_sq = multiple_linear_regression([x1, x2], y)
        >>> [round(c, 6) for c in coeffs], round(intercept, 6)
        ([2.0, 3.0], 1.0)
    """
    if not x_vars:
        raise ValueError("At least one independent variable required")
    
    # Validate all variables have same length
    lengths = [len(x) for x in x_vars] + [len(y)]
    if len(set(lengths)) != 1:
        raise ValueError("All variables must have the same length")
    
    # Validate data
    x_vars = [_validate_data(x) for x in x_vars]
    y = _validate_data(y)
    
    n = len(y)
    k = len(x_vars)
    
    if n <= k:
        raise ValueError("Number of observations must be greater than number of variables")
    
    # Solve the normal equations (X'X) b = X'y by Gaussian elimination with
    # partial pivoting. The previous implementation special-cased k == 1 and
    # returned [0.0] * k for anything larger, so every fit with two or more
    # predictors silently reported zero coefficients.
    X = []
    for i in range(n):
        row = [1.0]  # intercept term
        for j in range(k):
            row.append(float(x_vars[j][i]))
        X.append(row)

    size = k + 1
    # Augmented matrix [X'X | X'y]
    aug = []
    for i in range(size):
        row = [sum(X[r][i] * X[r][j] for r in range(n)) for j in range(size)]
        row.append(sum(X[r][i] * y[r] for r in range(n)))
        aug.append(row)

    # Scale the singularity threshold to the matrix, so the test means the same
    # thing whether the data is in millimetres or kilometres.
    scale = max(abs(v) for row in aug for v in row[:size]) or 1.0

    for col in range(size):
        pivot_row = max(range(col, size), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot_row][col]) <= 1e-12 * scale:
            raise ValueError(
                "Singular matrix - variables may be collinear"
            )
        aug[col], aug[pivot_row] = aug[pivot_row], aug[col]

        pivot = aug[col][col]
        for r in range(size):
            if r == col:
                continue
            factor = aug[r][col] / pivot
            if factor:
                for c in range(col, size + 1):
                    aug[r][c] -= factor * aug[col][c]

    solution = [aug[i][size] / aug[i][i] for i in range(size)]
    intercept = solution[0]
    coefficients = solution[1:]

    # Calculate R-squared
    y_pred = [intercept + sum(coeff * x_vars[j][i] for j, coeff in enumerate(coefficients)) for i in range(n)]
    ss_tot = sum((yi - arithmetic_mean(y)) ** 2 for yi in y)
    ss_res = sum((yi - y_pred[i]) ** 2 for i, yi in enumerate(y))
    
    r_squared = 1 - (ss_res / ss_tot) if ss_tot != 0 else 0
    
    return coefficients, intercept, r_squared


def polynomial_regression(x: List[Union[int, float]], y: List[Union[int, float]], degree: int = 2) -> Tuple[List[float], float]:
    """
    Perform polynomial regression.
    
    Args:
        x: Independent variable data
        y: Dependent variable data
        degree: Degree of polynomial (1=linear, 2=quadratic, etc.)
        
    Returns:
        Tuple of (coefficients, r_squared). Coefficients are ordered highest
        degree first, as numpy.polyfit returns them: for degree=2 the list is
        [a, b, c] for a*x**2 + b*x + c.
        
    Example:
        >>> x = [1, 2, 3, 4, 5]
        >>> y = [1, 4, 9, 16, 25]
        >>> coeffs, r_sq = polynomial_regression(x, y, degree=2)
    """
    x = _validate_data(x)
    y = _validate_data(y)
    
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")
    
    if degree < 1:
        raise ValueError("Degree must be at least 1")
    
    if len(x) <= degree:
        raise ValueError("Number of observations must be greater than degree")
    
    # Create polynomial features
    x_vars = []
    for d in range(1, degree + 1):
        x_vars.append([xi ** d for xi in x])
    
    # Use multiple regression
    coefficients, intercept, r_squared = multiple_linear_regression(x_vars, y)
    
    # Highest degree first, matching numpy.polyfit, so coefficients[0] is the
    # leading term. The order was previously undocumented and ran the other
    # way, which made the returned list easy to misread.
    all_coefficients = list(reversed(coefficients)) + [intercept]

    return all_coefficients, r_squared


def residual_analysis(x: List[Union[int, float]], y: List[Union[int, float]]) -> Tuple[List[float], float, float]:
    """
    Perform residual analysis for linear regression.
    
    Args:
        x: Independent variable data
        y: Dependent variable data
        
    Returns:
        Tuple of (residuals, r_squared, adjusted_r_squared)
        
    Example:
        >>> x = [1, 2, 3, 4, 5]
        >>> y = [2, 4, 5, 4, 5]
        >>> residuals, r_sq, adj_r_sq = residual_analysis(x, y)
    """
    x = _validate_data(x)
    y = _validate_data(y)
    
    if len(x) != len(y):
        raise ValueError("Variables must have the same length")
    
    if len(x) < 3:
        raise ValueError("At least 3 data points required")
    
    # Perform regression
    slope, intercept, r_squared = linear_regression(x, y)
    
    # Calculate residuals
    residuals = [yi - (slope * xi + intercept) for xi, yi in zip(x, y)]
    
    # Calculate adjusted R-squared
    n = len(x)
    k = 1  # Number of independent variables
    adjusted_r_squared = 1 - ((1 - r_squared) * (n - 1) / (n - k - 1))
    
    return residuals, r_squared, adjusted_r_squared


# Association measures for categorical data

def _upper_regularized_gamma(s_param: float, x: float) -> float:
    """Regularized upper incomplete gamma Q(s, x) = 1 - P(s, x).

    Returns the UPPER function directly rather than 1 - lower. In the far tail
    the lower function is indistinguishable from 1.0 in double precision, so
    subtracting it collapses the answer to exactly 0.0 -- at df=1, chi2=120
    that turned 6.3e-28 into nothing. The continued fraction below computes Q
    without that cancellation.

    Series expansion for x < s+1, continued fraction otherwise, which is where
    each converges quickly. Pure Python so the package keeps no dependencies.
    """
    if x <= 0:
        return 1.0

    log_gamma_s = math.lgamma(s_param)

    if x < s_param + 1.0:
        # Series for the lower function; Q is not small in this region, so
        # taking 1 - P here costs no meaningful precision.
        term = 1.0 / s_param
        total = term
        for n in range(1, 1000):
            term *= x / (s_param + n)
            total += term
            if abs(term) < abs(total) * 1e-16:
                break
        lower = total * math.exp(-x + s_param * math.log(x) - log_gamma_s)
        return 1.0 - lower

    # Lentz's continued fraction for Q(s, x), accurate deep into the tail.
    tiny = 1e-300
    b = x + 1.0 - s_param
    c = 1.0 / tiny
    d = 1.0 / b
    h = d
    for i in range(1, 1000):
        an = -i * (i - s_param)
        b += 2.0
        d = an * d + b
        if abs(d) < tiny:
            d = tiny
        c = b + an / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-16:
            break
    return math.exp(-x + s_param * math.log(x) - log_gamma_s) * h


def _chi_square_sf(chi_square: float, df: int) -> float:
    """Upper tail probability of the chi-square distribution.

    This replaces two approximations that were wrong in different ways: the
    df == 1 branch halved the z-score, and the df > 1 branch used
    1 - chi/(df+chi), which is not a distribution function at all. Both could
    reverse a significance decision.
    """
    if df <= 0:
        raise ValueError("Degrees of freedom must be positive")
    if chi_square <= 0:
        return 1.0
    return max(0.0, min(1.0, _upper_regularized_gamma(df / 2.0, chi_square / 2.0)))


def chi_square_test(observed: List[List[int]]) -> Tuple[float, float, int]:
    """
    Perform chi-square test of independence.
    
    Args:
        observed: Observed frequency table (2D list)
        
    Returns:
        Tuple of (chi_square_statistic, p_value, degrees_of_freedom)
        
    Example:
        >>> observed = [[10, 20], [15, 25]]
        >>> chi_sq, p_val, df = chi_square_test(observed)
    """
    if not observed or not observed[0]:
        raise ValueError("Invalid observed frequency table")
    
    rows = len(observed)
    cols = len(observed[0])
    
    if rows < 2 or cols < 2:
        raise ValueError("Table must be at least 2x2")

    # A ragged table used to fall through and raise IndexError from deep inside
    # the expected-frequency loop.
    if any(len(row) != cols for row in observed):
        raise ValueError("All rows of the table must have the same length")
    if any(value < 0 for row in observed for value in row):
        raise ValueError("Frequencies cannot be negative")
    
    # Calculate row and column totals
    row_totals = [sum(row) for row in observed]
    col_totals = [sum(observed[i][j] for i in range(rows)) for j in range(cols)]
    total = sum(row_totals)
    
    if total == 0:
        raise ValueError("Total frequency cannot be zero")
    
    # Calculate expected frequencies
    expected = []
    for i in range(rows):
        expected_row = []
        for j in range(cols):
            expected_freq = (row_totals[i] * col_totals[j]) / total
            expected_row.append(expected_freq)
        expected.append(expected_row)
    
    # Calculate chi-square statistic
    chi_square = 0
    for i in range(rows):
        for j in range(cols):
            if expected[i][j] != 0:
                chi_square += ((observed[i][j] - expected[i][j]) ** 2) / expected[i][j]
    
    # Calculate degrees of freedom
    df = (rows - 1) * (cols - 1)
    
    p_value = _chi_square_sf(chi_square, df)
    
    return chi_square, p_value, df


def cramers_v(observed: List[List[int]]) -> float:
    """
    Calculate Cramer's V association measure.
    
    Cramer's V measures the strength of association between categorical variables.
    
    Args:
        observed: Observed frequency table (2D list)
        
    Returns:
        Cramer's V (0 to 1)
        
    Example:
        >>> observed = [[10, 20], [15, 25]]
        >>> v = cramers_v(observed)
    """
    chi_square, _, df = chi_square_test(observed)
    
    rows = len(observed)
    cols = len(observed[0])
    total = sum(sum(row) for row in observed)
    
    # Calculate minimum of rows-1 and cols-1
    min_dim = min(rows - 1, cols - 1)
    
    if min_dim == 0 or total == 0:
        return 0.0
    
    # Cramer's V formula
    v = math.sqrt(chi_square / (total * min_dim))
    
    return min(v, 1.0)  # Ensure V doesn't exceed 1


def contingency_coefficient(observed: List[List[int]]) -> float:
    """
    Calculate contingency coefficient.
    
    Contingency coefficient measures association between categorical variables.
    
    Args:
        observed: Observed frequency table (2D list)
        
    Returns:
        Contingency coefficient (0 to less than 1)
        
    Example:
        >>> observed = [[10, 20], [15, 25]]
        >>> c = contingency_coefficient(observed)
    """
    chi_square, _, _ = chi_square_test(observed)
    total = sum(sum(row) for row in observed)
    
    if total == 0:
        return 0.0
    
    # Contingency coefficient formula
    c = math.sqrt(chi_square / (chi_square + total))
    
    return c 