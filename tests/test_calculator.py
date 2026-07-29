"""
Unit tests for app/calculator.py using pytest.
Run with:  pytest --cov=app --cov-report=term-missing
"""

import sys
import os
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from calculator import add, subtract, multiply, divide, is_palindrome, average


class TestArithmetic:
    def test_add(self):
        assert add(2, 3) == 5
        assert add(-1, 1) == 0
        assert add(0, 0) == 0

    def test_subtract(self):
        assert subtract(5, 3) == 2
        assert subtract(3, 5) == -2

    def test_multiply(self):
        assert multiply(4, 3) == 12
        assert multiply(-2, 3) == -6
        assert multiply(0, 100) == 0

    def test_divide(self):
        assert divide(10, 2) == 5
        assert divide(7, 2) == 3.5

    def test_divide_by_zero_raises(self):
        with pytest.raises(ValueError):
            divide(10, 0)


class TestPalindrome:
    def test_simple_palindrome(self):
        assert is_palindrome("madam") is True

    def test_palindrome_with_spaces_and_case(self):
        assert is_palindrome("A man a plan a canal Panama") is True

    def test_not_palindrome(self):
        assert is_palindrome("hello") is False


class TestAverage:
    def test_average_of_list(self):
        assert average([1, 2, 3, 4, 5]) == 3

    def test_average_single_value(self):
        assert average([10]) == 10

    def test_average_empty_list_raises(self):
        with pytest.raises(ValueError):
            average([])
