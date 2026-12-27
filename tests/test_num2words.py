import pytest

from nlp.parsers import load_parser
from nlp.parsers.number.num2words import num2words


@pytest.mark.parametrize("number, words", [
    (0, "zero"),
    (225.9, "two hundred twenty five point nine"),
    (-5, "negative five"),
    (9_000_065, "nine million sixty five"),
])
def test_num2words(number, words):
    assert num2words(number) == words


@pytest.mark.parametrize("number", [
    7, 13, 40, 99, 100, 101, 219, 1000, 1001, 2005, 12_345, 100_000,
    221_656, 1_000_001, 9_000_065, 27_000_925_099, -42, -3.25,
])
def test_number_parser_reads_back_the_words(number):
    [token] = load_parser("number")(num2words(number))
    assert token.metadata["value"] == number
