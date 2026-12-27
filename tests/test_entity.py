import json

import yaml

from nlp.entity import CallbackEntityParser, ExtractionPipeline, RegexEntityParser
from nlp.parsers import load_parser
from nlp.parsers.event.loader import load_patterns
from nlp.parsers.number.ejtoken import tokenize
from nlp.tokenizers import RegexTokenizer
from nlp.tokens import DumpFormat, Token


def test_pipeline_covers_the_whole_text():
    text = "Mail me@example.com or ping 127.0.0.1 twenty five times, http://a.org!"
    pipeline = ExtractionPipeline(
        [load_parser(n) for n in ("email", "ip", "uri", "number", "symbol")])
    tokens = pipeline(text)
    assert "".join(t.text for t in tokens) == text
    assert all(text[slice(*t.span)] == t.text for t in tokens)
    assert [(t.entity, t.text) for t in tokens if t.entity] == [
        ("email", "me@example.com"),
        ("ip_address", "127.0.0.1"),
        ("number", "twenty five"),
        ("symbol", ","),
        ("uri", "http://a.org"),
        ("symbol", "!"),
    ]


def test_regex_entity_parser_metadata():
    parser = RegexEntityParser(
        [("word", r"[a-z]+")], metadata_func=lambda token: {"length": len(token[0])})
    assert [t.metadata for t in parser("two words")] == [{"length": 3}, {"length": 5}]


def test_callback_entity_parser_without_matches():
    assert CallbackEntityParser(lambda text: None)("text") == []


def test_regex_tokenizer_first_pattern_wins():
    tokenizer = RegexTokenizer([("digit", r"\d+"), ("word", r"\w+")])
    assert tokenizer.tokenize("ab 12") == [("ab", "word", (0, 2)), ("12", "digit", (3, 5))]
    assert tokenizer.tokenize("ab 12", merge=True)[1] == (" ", None, (2, 3))


def test_token_dumps():
    token = Token("4i", span=(0, 2), entity="number", metadata={"value": 4j})
    expected = {"text": "4i", "span": [0, 2], "lineno": None,
                "entity": "number", "metadata": {"value": "4j"}}
    assert json.loads(token.dumps()) == expected
    token = Token("5", entity="number")
    assert yaml.unsafe_load(token.dumps(DumpFormat.YAML))["text"] == "5"


def test_number_tokenizer_keeps_numbers_whole():
    text = """
    1 -89 +799 588 2.5 .577 1.2e2 23E3 -208.89 -2.7e2 +199.123E90 +5e-12
    2,000 124,799,799,588.8981349901 2,008e10 -134,799 +13,689E-12
    2'000 124'799'799'588.8981349901 2'008e10 -134'799 +13'689E-12
    1k -89M +799B 588m 2.5c .577G 1.2e2T 23E3Z -208.89y
    """
    assert tokenize(text) == text.split()


def test_event_patterns():
    patterns = load_patterns()
    assert len(patterns) == 1069
    assert all(entity == "event" for _, entity in patterns)
