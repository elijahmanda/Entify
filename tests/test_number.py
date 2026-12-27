import pytest

from nlp.parsers import load_parser
from nlp.parsers.number import Config


@pytest.fixture(scope="module")
def np():
    return load_parser("number")


def values(parser, text):
    return [t.metadata["value"] for t in parser(text) if t.entity == "number"]


@pytest.mark.parametrize("text, value, number_type, value_type", [
    ("two hundred and twenty five point nine", 225.9, "spoken", "float"),
    ("two and a half", 2.5, "spoken", "float"),
    ("minus five", -5, "spoken", "integer"),
    ("minus 5", -5, "spoken", "integer"),
    ("zero", 0, "spoken", "integer"),
    ("one hundred and twenty-one", 121, "spoken", "integer"),
    ("two thousand and five", 2005, "spoken", "integer"),
    ("two hundred and twenty-one thousand six hundred and fifty six",
     221_656, "spoken", "integer"),
    ("nine million sixty five", 9_000_065, "spoken", "integer"),
    ("one point two", 1.2, "spoken", "float"),
    ("one point five nine two billion", 1_592_000_000, "spoken", "float"),
    ("seventy seven and a half", 77.5, "spoken", "float"),
    ("six and quarter", 6.25, "spoken", "float"),
    ("twelve and half", 12.5, "spoken", "float"),
    ("789 and half", 789.5, "spoken", "float"),
    ("half a million", 500_000, "spoken", "float"),
    ("3 dozens", 36, "spoken", "integer"),
    ("509 million", 509_000_000, "spoken", "integer"),
    ("2.9 trillion", 2.9e12, "spoken", "float"),
    ("5 hundred", 500, "spoken", "integer"),
    ("21st", 21, "ordinal", "integer"),
    ("twenty third", 23, "ordinal", "integer"),
    ("588", 588, "integer", "integer"),
    ("2,078,689", 2_078_689, "integer", "integer"),
    ("124'799'799'588", 124_799_799_588, "integer", "integer"),
    ("79.6818", 79.6818, "float", "float"),
    (".578", 0.578, "float", "float"),
    ("1'230.0971", 1230.0971, "float", "float"),
    ("2.22E+5", 222_000, "float", "float"),
    ("2,078e-8", 2.078e-05, "float", "float"),
    ("5k", 5000, "integer", "integer"),
    ("0x12f1", 0x12F1, "hexadecimal", "integer"),
    ("0b1001", 0b1001, "binary", "integer"),
    ("0o1723", 0o1723, "octal", "integer"),
    ("²³", 23, "superscript", "integer"),
    ("½", 0.5, "superscript", "float"),
])
def test_single_number(np, text, value, number_type, value_type):
    [token] = np(text)
    assert token.text == text
    assert token.span == (0, len(text))
    assert token.entity == "number"
    assert token.metadata["value"] == pytest.approx(value)
    assert token.metadata["number_type"] == number_type
    assert token.metadata["value_type"] == value_type


@pytest.mark.parametrize("text, expected", [
    ("one two three", [1, 2, 3]),
    ("1,2,3,4,5 list of nums", [1, 2, 3, 4, 5]),
    ("1 200 6 899,799 95 123,689", [1, 200, 6, 899_799, 95, 123_689]),
    ("10 million 200 million 1 thousand",
     [10_000_000, 200_000_000, 1000]),
    ("5-7", [5, 7]),
    ("a 5kg bag and 3 boxes", [5, 3]),
    ("Area51", [51]),
    ("this is a hex number: \"0x12f1\".", [0x12F1]),
])
def test_several_numbers(np, text, expected):
    assert values(np, text) == expected


def test_spans_point_at_the_original_text(np):
    text = "It had twelve and half ratings, 688,799 views and a score of 79.6"
    for token in np(text):
        start, end = token.span
        assert text[start:end] == token.text


def test_ordinal_suffix(np):
    [token] = np("21st")
    assert token.metadata["suffix"] == "st"


@pytest.mark.parametrize("text", ["hello there", "", "   "])
def test_text_without_numbers_is_returned_whole(np, text):
    [token] = np(text)
    assert token.text == text
    assert token.entity is None


def test_signs_allowed():
    np = load_parser("number", config=Config(signs_allowed=True))
    assert values(np, "-89 +799 588") == [-89, 799, 588]
    assert values(np, "-2.7e2 +5e-12") == [-270.0, 5e-12]


def test_parse_complex():
    np = load_parser("number", config=Config(parse_complex=True))
    [token] = np("4i")
    assert token.metadata["value"] == 4j
    assert token.metadata["number_type"] == "complex"
    assert token.metadata["value_type"] == "complex"
    assert values(np, "5j") == [5j]
