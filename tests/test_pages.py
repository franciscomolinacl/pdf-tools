"""Tests del parseo de páginas y validaciones."""

import pytest

from pdftools.core.errors import PageRangeError, PdfToolsError
from pdftools.core.pages import normalize_degrees, parse_page_ranges


def test_all_returns_every_page():
    assert parse_page_ranges("all", 4) == [0, 1, 2, 3]
    assert parse_page_ranges(None, 3) == [0, 1, 2]


def test_individual_and_ranges():
    assert parse_page_ranges("1,3,5", 5) == [0, 2, 4]
    assert parse_page_ranges("2-4", 5) == [1, 2, 3]
    assert parse_page_ranges("1-3,5", 5) == [0, 1, 2, 4]


def test_open_ranges():
    assert parse_page_ranges("-2", 5) == [0, 1]
    assert parse_page_ranges("4-", 5) == [3, 4]


def test_order_is_preserved():
    assert parse_page_ranges("3,1,2", 4) == [2, 0, 1]


def test_out_of_range_raises():
    with pytest.raises(PageRangeError):
        parse_page_ranges("1,9", 5)
    with pytest.raises(PageRangeError):
        parse_page_ranges("4-2", 5)


def test_normalize_degrees():
    assert normalize_degrees(90) == 90
    assert normalize_degrees(360) == 0
    with pytest.raises(PdfToolsError):
        normalize_degrees(45)
