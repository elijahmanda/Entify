import pytest

from nlp.data import get_data_path
from nlp.parsers import load_parser
from nlp.parsers.currency.db import CurrencyDB
from nlp.parsers.currency.parser import extract_currency_symbol


@pytest.fixture(scope="module")
def currency():
    return load_parser("currency")


@pytest.mark.parametrize("text, expected, kind", [
    ("I paid $5", "$", "SYMBOL"),
    ("20 euros", "euros", "MAJORPLURAL"),
    ("one dollar", "dollar", "MAJORSINGLE"),
    ("5 cents", "cents", "MINORPLURAL"),
    ("100 Zambian kwacha", "Zambian kwacha", "NAME"),
    ("3 bucks", "bucks", "MAJORPLURAL-ALIAS"),
    ("5 OR", "OR", "SYMBOL"),
    ("₿ 2", "₿", None),
    ("US$5", "US$", None),
    ("10 EUR", "EUR", None),
])
def test_currency(currency, text, expected, kind):
    [token] = currency(text)
    assert token.text == expected
    assert token.entity == "currency"
    kind = f"CURRENCY-{kind}" if kind else "OTHER-CURRENCIES"
    assert token.metadata == {"fine_grained_entity": kind}


@pytest.mark.parametrize("text", ["nothing here", "Europe is big", "this or that"])
def test_text_without_currency(currency, text):
    assert currency(text) == []


def test_currency_db():
    assert "Zambian Kwacha" in CurrencyDB.all_entries("name")
    assert ["bucks"] in CurrencyDB.all_entries("majorPlural", alias=True)


def test_loading_does_not_write_to_the_package():
    names = [p.name for p in get_data_path("currency").iterdir()]
    assert names == ["currencies.json"]


@pytest.mark.parametrize("price, symbol", [
    ("$5", "$"),
    ("NZD $123", "NZD"),
    ("12 zł", "zł"),
    ("5", None),
])
def test_extract_currency_symbol(price, symbol):
    assert extract_currency_symbol(price, None) == symbol
