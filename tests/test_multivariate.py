"""
Tests for multivariate statistics functions.
"""

import math

import pytest
from py_stats.multivariate import (
    pearson_correlation, q_correlation, product_concentration_ratio,
    covariance, linear_regression,
    sum_xx, sum_yy, sum_xy,
    # Additional correlation measures
    spearman_correlation, kendall_tau, point_biserial_correlation,
    # Advanced regression
    multiple_linear_regression, polynomial_regression, residual_analysis,
    # Association measures
    chi_square_test, cramers_v, contingency_coefficient
)


class TestCorrelation:
    """Test correlation functions."""
    
    def test_pearson_correlation(self):
        """Test Pearson correlation calculation."""
        # Perfect positive correlation
        assert pearson_correlation([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]) == 1.0
        
        # Perfect negative correlation
        assert pearson_correlation([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]) == -1.0
        
        # No correlation
        assert abs(pearson_correlation([1, 2, 3, 4, 5], [1, 1, 1, 1, 1])) < 1e-10
        
        # Example from docstring
        # scipy.stats.pearsonr gives 0.7745966692414834 for this data; the old
        # 0.8 was simply wrong.
        assert pearson_correlation([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]) == pytest.approx(
            0.7745966692414834)
        
    def test_pearson_correlation_mismatched_lengths(self):
        """Test Pearson correlation with mismatched lengths."""
        with pytest.raises(ValueError):
            pearson_correlation([1, 2, 3], [1, 2])
            
    def test_pearson_correlation_insufficient_data(self):
        """Test Pearson correlation with insufficient data."""
        with pytest.raises(ValueError):
            pearson_correlation([1], [2])
            
    def test_pearson_correlation_zero_variance(self):
        """Test Pearson correlation with zero variance."""
        assert pearson_correlation([1, 1, 1], [1, 2, 3]) == 0.0
        assert pearson_correlation([1, 2, 3], [1, 1, 1]) == 0.0
        
    def test_product_concentration_ratio_behaviour(self):
        """Test Q-correlation calculation."""
        # This is the geometric/arithmetic mean ratio of the products x*y, not
        # a correlation: it lives in (0, 1], never reaches -1, and does not
        # reach 1 for identical inputs. The old assertions assumed otherwise.
        assert product_concentration_ratio([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]) == pytest.approx(
            0.6169923982311979)

        # It reaches 1 only when every product is equal.
        assert product_concentration_ratio([1, 2, 4], [4, 2, 1]) == pytest.approx(1.0)

        # Negative products have no geometric mean.
        with pytest.raises(ValueError):
            product_concentration_ratio([1, 2, 3, 4, 5], [-5, -4, -3, -2, -1])

        # Example from docstring
        assert product_concentration_ratio([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]) == pytest.approx(
            0.7514157873352774)
        
    def test_q_correlation_mismatched_lengths(self):
        """Test Q-correlation with mismatched lengths."""
        with pytest.raises(ValueError):
            product_concentration_ratio([1, 2, 3, 4], [1, 2, 3])
            
    def test_q_correlation_insufficient_data(self):
        """Test Q-correlation with insufficient data."""
        # The function requires at least 2 points; 3 is plenty, so the old
        # call here never raised and the test was asserting the wrong thing.
        with pytest.raises(ValueError):
            product_concentration_ratio([1], [1])


class TestCovariance:
    """Test covariance functions."""
    
    def test_covariance_sample(self):
        """Test sample covariance calculation."""
        # Example from docstring
        assert covariance([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]) == 1.5
        
        # Zero covariance for uncorrelated data
        assert abs(covariance([1, 2, 3, 4, 5], [1, 1, 1, 1, 1])) < 1e-10
        
        # Positive covariance
        assert covariance([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]) > 0
        
        # Negative covariance
        assert covariance([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]) < 0
        
    def test_covariance_population(self):
        """Test population covariance calculation."""
        # Population covariance should be smaller than sample covariance
        sample_cov = covariance([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
        pop_cov = covariance([1, 2, 3, 4, 5], [2, 4, 5, 4, 5], population=True)
        assert pop_cov < sample_cov
        
    def test_covariance_mismatched_lengths(self):
        """Test covariance with mismatched lengths."""
        with pytest.raises(ValueError):
            covariance([1, 2, 3], [1, 2])
            
    def test_covariance_insufficient_data(self):
        """Test covariance with insufficient data."""
        with pytest.raises(ValueError):
            covariance([1], [2])


class TestLinearRegression:
    """Test linear regression functions."""
    
    def test_linear_regression(self):
        """Test linear regression calculation."""
        # Perfect linear relationship
        slope, intercept, r_squared = linear_regression([1, 2, 3, 4, 5], [2, 4, 6, 8, 10])
        assert abs(slope - 2.0) < 1e-10
        assert abs(intercept - 0.0) < 1e-10
        assert abs(r_squared - 1.0) < 1e-10
        
        # Example from docstring
        slope, intercept, r_squared = linear_regression([1, 2, 3, 4, 5], [2, 4, 5, 4, 5])
        assert abs(slope - 0.6) < 1e-10
        assert abs(intercept - 2.2) < 1e-10
        # scipy.stats.linregress gives rvalue**2 = 0.6 for this data; 0.64 was
        # wrong.
        assert r_squared == pytest.approx(0.6)
        
    def test_linear_regression_zero_variance_x(self):
        """Test linear regression with zero variance in x."""
        with pytest.raises(ValueError):
            linear_regression([1, 1, 1], [1, 2, 3])
            
    def test_linear_regression_zero_variance_y(self):
        """Test linear regression with zero variance in y."""
        slope, intercept, r_squared = linear_regression([1, 2, 3], [1, 1, 1])
        assert slope == pytest.approx(0.0)
        assert intercept == pytest.approx(1.0)
        # No variance in y means there is nothing to explain, so r-squared is
        # undefined and reported as 0.0 rather than a perfect 1.0.
        assert r_squared == pytest.approx(0.0)
        
    def test_linear_regression_mismatched_lengths(self):
        """Test linear regression with mismatched lengths."""
        with pytest.raises(ValueError):
            linear_regression([1, 2, 3], [1, 2])
            
    def test_linear_regression_insufficient_data(self):
        """Test linear regression with insufficient data."""
        with pytest.raises(ValueError):
            linear_regression([1], [2])


class TestSums:
    """Test sum functions."""
    
    def test_sum_xx(self):
        """Test sum_xx calculation."""
        # Example from docstring
        assert sum_xx([1, 2, 3, 4, 5]) == 10.0
        
        # Zero variance
        assert sum_xx([1, 1, 1]) == 0.0
        
        # Larger variance
        assert sum_xx([1, 5, 9]) > sum_xx([1, 2, 3])
        
    def test_sum_yy(self):
        """Test sum_yy calculation."""
        # Example from docstring
        assert sum_yy([2, 4, 5, 4, 5]) == 6.0
        
        # Zero variance
        assert sum_yy([1, 1, 1]) == 0.0
        
    def test_sum_xy(self):
        """Test sum_xy calculation."""
        # Example from docstring
        assert sum_xy([1, 2, 3, 4, 5], [2, 4, 5, 4, 5]) == 6.0
        
        # Zero when one variable has zero variance
        assert sum_xy([1, 2, 3], [1, 1, 1]) == 0.0
        assert sum_xy([1, 1, 1], [1, 2, 3]) == 0.0
        
        # Positive when variables are positively correlated
        assert sum_xy([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]) > 0
        
        # Negative when variables are negatively correlated
        assert sum_xy([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]) < 0
        
    def test_sum_xy_mismatched_lengths(self):
        """Test sum_xy with mismatched lengths."""
        with pytest.raises(ValueError):
            sum_xy([1, 2, 3], [1, 2])
            
    def test_sum_xy_insufficient_data(self):
        """Test sum_xy with insufficient data."""
        with pytest.raises(ValueError):
            sum_xy([], [])
            
    def test_sum_xx_insufficient_data(self):
        """Test sum_xx with insufficient data."""
        with pytest.raises(ValueError):
            sum_xx([])
            
    def test_sum_yy_insufficient_data(self):
        """Test sum_yy with insufficient data."""
        with pytest.raises(ValueError):
            sum_yy([])


class TestEdgeCases:
    """Test edge cases and special scenarios."""
    
    def test_identical_data(self):
        """Test functions with identical data."""
        data = [1, 2, 3, 4, 5]
        
        # Perfect correlation
        assert pearson_correlation(data, data) == 1.0
        # The GM/AM ratio does not give 1.0 for identical inputs.
        assert product_concentration_ratio(data, data) == pytest.approx(
            0.6169923982311979)
        
        # Perfect regression
        slope, intercept, r_squared = linear_regression(data, data)
        assert abs(slope - 1.0) < 1e-10
        assert abs(intercept - 0.0) < 1e-10
        assert abs(r_squared - 1.0) < 1e-10
        
    def test_opposite_data(self):
        """Test functions with opposite data."""
        x = [1, 2, 3, 4, 5]
        y = [5, 4, 3, 2, 1]
        
        # Perfect negative correlation
        assert pearson_correlation(x, y) == -1.0
        # The GM/AM ratio cannot express direction and never returns -1.
        assert 0.0 < product_concentration_ratio(x, y) <= 1.0
        
        # Perfect negative regression
        slope, intercept, r_squared = linear_regression(x, y)
        assert abs(slope - (-1.0)) < 1e-10
        assert abs(intercept - 6.0) < 1e-10
        assert abs(r_squared - 1.0) < 1e-10
        
    def test_constant_data(self):
        """Test functions with constant data."""
        x = [1, 2, 3, 4, 5]
        y = [1, 1, 1, 1, 1]
        
        # Zero correlation
        assert pearson_correlation(x, y) == 0.0
        # Products here are 1..5, whose GM/AM ratio is well above zero.
        assert 0.0 < product_concentration_ratio(x, y) <= 1.0
        
        # Zero slope regression
        slope, intercept, r_squared = linear_regression(x, y)
        assert slope == pytest.approx(0.0)
        assert intercept == pytest.approx(1.0)
        # Constant y has no variance to explain, so r-squared is undefined and
        # reported as 0.0 rather than claiming a perfect fit.
        assert r_squared == pytest.approx(0.0)


class TestAdditionalCorrelation:
    """Test additional correlation functions."""
    
    def test_spearman_correlation(self):
        """Test Spearman correlation calculation."""
        # Perfect positive correlation
        assert spearman_correlation([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]) == 1.0
        
        # Perfect negative correlation
        assert spearman_correlation([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]) == -1.0
        
        # A constant variable has no ranking, so the coefficient is undefined
        # rather than zero. It used to return a confident 1.0.
        with pytest.raises(ValueError):
            spearman_correlation([1, 2, 3, 4, 5], [1, 1, 1, 1, 1])
        
        # Example with ties
        # Ties take the midrank, matching scipy.stats.spearmanr.
        assert spearman_correlation([1, 2, 2, 3, 4], [1, 2, 3, 3, 4]) == pytest.approx(
            0.9210526315789473)
        
    def test_spearman_correlation_mismatched_lengths(self):
        """Test Spearman correlation with mismatched lengths."""
        with pytest.raises(ValueError):
            spearman_correlation([1, 2, 3], [1, 2])
            
    def test_kendall_tau(self):
        """Test Kendall's tau calculation."""
        # Perfect positive correlation
        assert kendall_tau([1, 2, 3, 4, 5], [1, 2, 3, 4, 5]) == 1.0
        
        # Perfect negative correlation
        assert kendall_tau([1, 2, 3, 4, 5], [5, 4, 3, 2, 1]) == -1.0
        
        # Every pair is tied on y, so tau-b's denominator vanishes.
        with pytest.raises(ValueError):
            kendall_tau([1, 2, 3, 4, 5], [1, 1, 1, 1, 1])

        # Example with ties: tau-b, matching scipy.stats.kendalltau.
        assert kendall_tau([1, 2, 2, 3, 4], [1, 2, 3, 3, 4]) == pytest.approx(
            0.8888888888888888)
        
    def test_kendall_tau_mismatched_lengths(self):
        """Test Kendall's tau with mismatched lengths."""
        with pytest.raises(ValueError):
            kendall_tau([1, 2, 3], [1, 2])
            
    def test_point_biserial_correlation(self):
        """Test point-biserial correlation calculation."""
        # Perfect positive correlation
        # The True group holds the SMALL values here, so the coefficient is
        # negative. The old assertions had the two signs the wrong way round.
        continuous = [1, 2, 3, 4, 5]
        binary = [True, True, True, False, False]
        assert point_biserial_correlation(continuous, binary) < -0.8

        binary_pos = [False, False, True, True, True]
        assert point_biserial_correlation(continuous, binary_pos) > 0.8
        
        # No correlation
        binary_no_corr = [True, False, True, False, True]
        assert abs(point_biserial_correlation(continuous, binary_no_corr)) < 0.3
        
    def test_point_biserial_correlation_mismatched_lengths(self):
        """Test point-biserial correlation with mismatched lengths."""
        with pytest.raises(ValueError):
            point_biserial_correlation([1, 2, 3], [True, False])
            
    def test_point_biserial_correlation_invalid_binary(self):
        """Test point-biserial correlation with invalid binary data."""
        with pytest.raises(ValueError):
            point_biserial_correlation([1, 2, 3], [True, False, "maybe"])


class TestAdvancedRegression:
    """Test advanced regression functions."""
    
    def test_multiple_linear_regression(self):
        """Test multiple linear regression calculation."""
        # Simple case with two predictors
        x_vars = [[1, 2, 3, 4, 5], [1, 1, 2, 2, 3]]  # Two predictors
        y = [2, 4, 6, 8, 10]
        
        coefficients, intercept, r_squared = multiple_linear_regression(x_vars, y)
        
        assert len(coefficients) == 2
        assert abs(coefficients[0] - 2.0) < 0.1  # First predictor coefficient
        assert abs(coefficients[1] - 0.0) < 0.1  # Second predictor coefficient
        assert abs(intercept - 0.0) < 0.1
        assert abs(r_squared - 1.0) < 0.1
        
    def test_multiple_linear_regression_mismatched_lengths(self):
        """Test multiple linear regression with mismatched lengths."""
        x_vars = [[1, 2, 3], [1, 2, 3]]
        y = [1, 2]
        with pytest.raises(ValueError):
            multiple_linear_regression(x_vars, y)
            
    def test_multiple_linear_regression_insufficient_data(self):
        """Test multiple linear regression with insufficient data."""
        x_vars = [[1, 2], [1, 2]]
        y = [1, 2]
        with pytest.raises(ValueError):
            multiple_linear_regression(x_vars, y)
            
    def test_polynomial_regression(self):
        """Test polynomial regression calculation."""
        x = [1, 2, 3, 4, 5]
        y = [1, 4, 9, 16, 25]  # Perfect quadratic relationship
        
        coefficients, r_squared = polynomial_regression(x, y, degree=2)
        
        # Highest degree first, as numpy.polyfit orders them.
        assert len(coefficients) == 3  # ax**2 + bx + c
        assert coefficients[0] == pytest.approx(1.0, abs=1e-7)  # a
        assert coefficients[1] == pytest.approx(0.0, abs=1e-7)  # b
        assert coefficients[2] == pytest.approx(0.0, abs=1e-7)  # c
        assert abs(r_squared - 1.0) < 0.1
        
    def test_polynomial_regression_degree_1(self):
        """Test polynomial regression with degree 1 (linear)."""
        x = [1, 2, 3, 4, 5]
        y = [2, 4, 6, 8, 10]  # Perfect linear relationship
        
        coefficients, r_squared = polynomial_regression(x, y, degree=1)
        
        assert len(coefficients) == 2  # ax + b
        assert coefficients[0] == pytest.approx(2.0, abs=1e-7)  # slope
        assert coefficients[1] == pytest.approx(0.0, abs=1e-7)  # intercept
        assert abs(r_squared - 1.0) < 0.1
        
    def test_polynomial_regression_invalid_degree(self):
        """Test polynomial regression with invalid degree."""
        x = [1, 2, 3, 4, 5]
        y = [1, 2, 3, 4, 5]
        
        with pytest.raises(ValueError):
            polynomial_regression(x, y, degree=0)
        with pytest.raises(ValueError):
            polynomial_regression(x, y, degree=5)  # Too high for 5 data points
            
    def test_residual_analysis(self):
        """Test residual analysis calculation."""
        x = [1, 2, 3, 4, 5]
        y = [2, 4, 6, 8, 10]  # Perfect linear relationship
        
        residuals, r_squared, adj_r_squared = residual_analysis(x, y)
        
        assert len(residuals) == len(x)
        assert all(abs(r) < 1e-10 for r in residuals)  # Perfect fit
        assert abs(r_squared - 1.0) < 1e-10
        assert abs(adj_r_squared - 1.0) < 1e-10
        
    def test_residual_analysis_imperfect_fit(self):
        """Test residual analysis with imperfect fit."""
        x = [1, 2, 3, 4, 5]
        y = [2, 4, 5, 8, 9]  # Imperfect linear relationship
        
        residuals, r_squared, adj_r_squared = residual_analysis(x, y)
        
        assert len(residuals) == len(x)
        assert not all(abs(r) < 1e-10 for r in residuals)  # Imperfect fit
        assert 0.0 < r_squared < 1.0
        assert adj_r_squared <= r_squared
        
    def test_residual_analysis_mismatched_lengths(self):
        """Test residual analysis with mismatched lengths."""
        with pytest.raises(ValueError):
            residual_analysis([1, 2, 3], [1, 2])


class TestAssociationMeasures:
    """Test association measures functions."""
    
    def test_chi_square_test(self):
        """Test chi-square test calculation."""
        # Example 2x3 contingency table
        observed = [[10, 20, 30], [15, 25, 35]]
        
        chi_sq, p_value, df = chi_square_test(observed)
        
        assert chi_sq > 0  # Chi-square statistic should be positive
        assert 0.0 <= p_value <= 1.0  # p-value should be between 0 and 1
        assert df == 2  # (rows-1) * (cols-1) = (2-1) * (3-1) = 2
        
    def test_chi_square_test_independence(self):
        """Test chi-square test with independent data."""
        # Independent data (no association)
        observed = [[10, 10, 10], [10, 10, 10]]
        
        chi_sq, p_value, df = chi_square_test(observed)
        
        assert abs(chi_sq) < 1e-10  # Should be close to 0 for independence
        assert p_value > 0.05  # Should not reject null hypothesis
        
    def test_chi_square_test_dependence(self):
        """Test chi-square test with dependent data."""
        # Dependent data (strong association)
        observed = [[20, 10, 5], [5, 10, 20]]
        
        chi_sq, p_value, df = chi_square_test(observed)
        
        assert chi_sq > 10  # Should be large for strong association
        assert p_value < 0.05  # Should reject null hypothesis
        
    def test_chi_square_test_invalid_table(self):
        """Test chi-square test with invalid table."""
        # Empty table
        with pytest.raises(ValueError):
            chi_square_test([])
            
        # Single row
        with pytest.raises(ValueError):
            chi_square_test([[1, 2, 3]])
            
        # Single column
        with pytest.raises(ValueError):
            chi_square_test([[1], [2]])
            
        # Unequal row lengths
        with pytest.raises(ValueError):
            chi_square_test([[1, 2, 3], [1, 2]])
            
        # Zero frequencies
        with pytest.raises(ValueError):
            chi_square_test([[0, 0, 0], [0, 0, 0]])
            
    def test_cramers_v(self):
        """Test Cramer's V calculation."""
        # Strong association
        observed = [[20, 10, 5], [5, 10, 20]]
        cramer_v = cramers_v(observed)
        
        assert 0.0 <= cramer_v <= 1.0  # Cramer's V is between 0 and 1
        assert cramer_v > 0.5  # Should be high for strong association
        
        # No association
        observed = [[10, 10, 10], [10, 10, 10]]
        cramer_v = cramers_v(observed)
        
        assert abs(cramer_v) < 1e-10  # Should be close to 0 for independence
        
    def test_cramers_v_edge_cases(self):
        """Test Cramer's V edge cases."""
        # 2x2 table
        observed = [[10, 20], [15, 25]]
        cramer_v = cramers_v(observed)
        assert 0.0 <= cramer_v <= 1.0
        
        # Invalid table
        with pytest.raises(ValueError):
            cramers_v([])
            
    def test_contingency_coefficient(self):
        """Test contingency coefficient calculation."""
        # Strong association
        observed = [[20, 10, 5], [5, 10, 20]]
        coeff = contingency_coefficient(observed)
        
        assert 0.0 <= coeff <= 1.0  # Contingency coefficient is between 0 and 1
        assert coeff > 0.3  # Should be moderate to high for strong association
        
        # No association
        observed = [[10, 10, 10], [10, 10, 10]]
        coeff = contingency_coefficient(observed)
        
        assert abs(coeff) < 1e-10  # Should be close to 0 for independence
        
    def test_contingency_coefficient_edge_cases(self):
        """Test contingency coefficient edge cases."""
        # 2x2 table
        observed = [[10, 20], [15, 25]]
        coeff = contingency_coefficient(observed)
        assert 0.0 <= coeff <= 1.0
        
        # Invalid table
        with pytest.raises(ValueError):
            contingency_coefficient([]) 

class TestRegressionCorrectness:
    """Regression must recover known coefficients, not placeholders."""

    def test_multiple_regression_recovers_two_coefficients(self):
        """y = 1 + 2*x1 + 3*x2 must give back those coefficients.

        The k>=2 branch used to return [0.0] * k, a placeholder that was never
        implemented, so every multi-predictor fit silently returned zeros.
        """
        x1 = [1, 2, 3, 4, 5]
        x2 = [1, 1, 2, 3, 5]
        y = [1 + 2 * a + 3 * b for a, b in zip(x1, x2)]

        coeffs, intercept, r_squared = multiple_linear_regression([x1, x2], y)

        assert coeffs[0] == pytest.approx(2.0, abs=1e-9)
        assert coeffs[1] == pytest.approx(3.0, abs=1e-9)
        assert intercept == pytest.approx(1.0, abs=1e-9)
        assert r_squared == pytest.approx(1.0, abs=1e-12)

    def test_multiple_regression_recovers_three_coefficients(self):
        x1 = [1, 2, 3, 4, 5, 6]
        x2 = [2, 1, 4, 3, 6, 5]
        x3 = [1, 3, 2, 5, 4, 7]
        y = [5 - 1.5 * a + 0.5 * b + 2 * c for a, b, c in zip(x1, x2, x3)]

        coeffs, intercept, r_squared = multiple_linear_regression([x1, x2, x3], y)

        assert coeffs == pytest.approx([-1.5, 0.5, 2.0], abs=1e-8)
        assert intercept == pytest.approx(5.0, abs=1e-8)
        assert r_squared == pytest.approx(1.0, abs=1e-12)

    def test_multiple_regression_rejects_collinear_predictors(self):
        x1 = [1, 2, 3, 4, 5]
        x2 = [2, 4, 6, 8, 10]  # exactly 2 * x1
        with pytest.raises(ValueError, match="[Ss]ingular|collinear"):
            multiple_linear_regression([x1, x2], [1, 2, 3, 4, 5])

    def test_polynomial_regression_recovers_a_square(self):
        """y = x^2 must give coefficients ~[0, 0, 1]."""
        x = [1, 2, 3, 4, 5]
        coeffs, r_squared = polynomial_regression(x, [v ** 2 for v in x], degree=2)

        # Highest degree first: [a, b, c] for a*x**2 + b*x + c.
        assert coeffs == pytest.approx([1.0, 0.0, 0.0], abs=1e-7)
        assert r_squared == pytest.approx(1.0, abs=1e-12)


class TestChiSquarePValue:
    """The p-value must not reverse the significance decision."""

    def test_df1_pvalue_matches_the_closed_form(self):
        """For df=1 the exact survival function is erfc(sqrt(chi2/2)).

        The old code passed sqrt(chi2/2)/sqrt(2) -- half the correct z -- so
        chi2=4.0 reported p=0.157 instead of 0.0455 and flipped the decision
        at alpha=0.05.
        """
        chi2, p_value, df = chi_square_test([[20, 30], [30, 20]])

        assert df == 1
        assert chi2 == pytest.approx(4.0, abs=1e-9)
        assert p_value == pytest.approx(math.erfc(math.sqrt(4.0 / 2)), rel=1e-9)
        assert p_value < 0.05  # the decision this table should produce

    def test_df1_large_chi_square_is_significant(self):
        chi2, p_value, df = chi_square_test([[10, 40], [40, 10]])
        assert df == 1
        assert p_value < 1e-6

    def test_higher_df_pvalue_is_a_real_survival_function(self):
        """A 3x3 table with no association should be nowhere near significant."""
        chi2, p_value, df = chi_square_test(
            [[10, 10, 10], [20, 20, 20], [30, 30, 30]]
        )
        assert df == 4
        assert chi2 == pytest.approx(0.0, abs=1e-9)
        assert p_value == pytest.approx(1.0, abs=1e-9)

    def test_higher_df_strong_association_is_significant(self):
        chi2, p_value, df = chi_square_test(
            [[50, 5, 5], [5, 50, 5], [5, 5, 50]]
        )
        assert df == 4
        assert p_value < 1e-10

    def test_pvalue_is_monotone_in_chi_square(self):
        """More evidence must never give a larger p-value."""
        _, p_weak, _ = chi_square_test([[26, 24], [24, 26]])
        _, p_strong, _ = chi_square_test([[40, 10], [10, 40]])
        assert p_strong < p_weak


class TestYuleQ:
    """q_correlation is Yule's Q, the association measure for 2x2 tables."""

    def test_perfect_positive_association(self):
        """No discordant pairs means Q = +1."""
        x = [1, 1, 1, 0, 0, 0]
        y = [1, 1, 1, 0, 0, 0]
        assert q_correlation(x, y) == pytest.approx(1.0)

    def test_perfect_negative_association(self):
        x = [1, 1, 1, 0, 0, 0]
        y = [0, 0, 0, 1, 1, 1]
        assert q_correlation(x, y) == pytest.approx(-1.0)

    def test_no_association(self):
        """A table with equal cells has odds ratio 1, so Q = 0."""
        x = [1, 1, 0, 0]
        y = [1, 0, 1, 0]
        assert q_correlation(x, y) == pytest.approx(0.0)

    def test_matches_the_odds_ratio_identity(self):
        """Q = (OR - 1) / (OR + 1), which is its definition."""
        x = [1] * 8 + [0] * 12
        y = [1] * 5 + [0] * 3 + [1] * 2 + [0] * 10
        # table: a=5 (1,1), b=3 (1,0), c=2 (0,1), d=10 (0,0)
        odds_ratio = (5 * 10) / (3 * 2)
        expected = (odds_ratio - 1) / (odds_ratio + 1)
        assert q_correlation(x, y) == pytest.approx(expected)

    def test_accepts_booleans(self):
        x = [True, True, False, False]
        y = [True, False, True, False]
        assert q_correlation(x, y) == pytest.approx(0.0)

    def test_is_symmetric(self):
        x = [1, 1, 1, 0, 0, 1, 0, 0]
        y = [1, 0, 1, 0, 1, 1, 0, 0]
        assert q_correlation(x, y) == pytest.approx(q_correlation(y, x))

    def test_rejects_non_binary_data(self):
        with pytest.raises(ValueError):
            q_correlation([1, 2, 3, 4], [0, 1, 0, 1])

    def test_rejects_a_constant_variable(self):
        """A zero margin leaves no association to measure."""
        with pytest.raises(ValueError):
            q_correlation([1, 1, 1, 1], [1, 0, 1, 0])

    def test_rejects_mismatched_lengths(self):
        with pytest.raises(ValueError):
            q_correlation([1, 0, 1], [1, 0])


class TestProductConcentrationRatio:
    """The old q_correlation implementation, under an honest name."""

    def test_equals_one_when_products_are_equal(self):
        assert product_concentration_ratio([1, 2, 4], [4, 2, 1]) == pytest.approx(1.0)

    def test_falls_below_one_as_products_spread(self):
        spread = product_concentration_ratio([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
        assert spread == pytest.approx(0.6169923982311979)
        assert 0.0 < spread < 1.0

    def test_is_not_a_correlation(self):
        """Anti-correlated data can score higher than correlated data."""
        together = product_concentration_ratio([1, 2, 3, 4, 5], [1, 2, 3, 4, 5])
        opposite = product_concentration_ratio([1, 2, 3, 4, 5], [5, 4, 3, 2, 1])
        assert opposite > together

    def test_requires_positive_products(self):
        with pytest.raises(ValueError):
            product_concentration_ratio([1, 2, 3], [-1, -2, -3])

    def test_rejects_insufficient_data(self):
        with pytest.raises(ValueError):
            product_concentration_ratio([1], [1])


class TestKendallTauNumericalRobustness:
    """kendall_tau must classify pairs by the signs of the differences.

    Multiplying the two differences loses the sign when the product underflows
    to 0.0 (both differences tiny) -- the pair then counts as neither
    concordant, nor discordant, nor tied, so it disappears from the numerator
    while still sitting in the denominator.
    """

    def test_perfect_self_correlation_survives_subnormal_magnitudes(self):
        """(1e-300 - 0.0) * (1e-300 - 0.0) underflows to exactly 0.0.

        scipy.stats.kendalltau returns 1.0 here; multiplying returned 2/3.
        """
        data = [0.0, 1.0, 1e-300]
        assert kendall_tau(data, data) == pytest.approx(1.0)

    def test_perfect_anticorrelation_survives_subnormal_magnitudes(self):
        data = [0.0, 1.0, 1e-300]
        assert kendall_tau(data, [-v for v in data]) == pytest.approx(-1.0)

    def test_all_tiny_values_still_rank_correctly(self):
        x = [1e-310, 2e-310, 3e-310, 4e-310]
        y = [1e-310, 2e-310, 3e-310, 4e-310]
        assert kendall_tau(x, y) == pytest.approx(1.0)

    def test_huge_magnitudes_do_not_overflow_the_classification(self):
        x = [0.0, 1e300, -1e300]
        assert kendall_tau(x, x) == pytest.approx(1.0)
        assert kendall_tau(x, [-v for v in x]) == pytest.approx(-1.0)

    def test_genuine_ties_are_still_counted_as_ties(self):
        """The fix must not turn real ties into comparable pairs."""
        x = [1, 1, 2, 2, 3]
        y = [1, 2, 2, 3, 3]
        _s = pytest.importorskip("scipy.stats")
        assert kendall_tau(x, y) == pytest.approx(_s.kendalltau(x, y)[0])
