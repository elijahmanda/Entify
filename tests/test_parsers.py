import importlib
import sys

import pytest

from nlp.parsers import AVAILABLE_PARSERS, load_parser


def found(parser, text):
    return [(t.text, t.metadata) for t in parser(text) if t.entity]


@pytest.mark.parametrize("name", sorted(AVAILABLE_PARSERS))
def test_parsers_load_without_printing(name, capsys):
    sys.modules.pop(f"nlp.parsers.{name}", None)
    importlib.import_module(f"nlp.parsers.{name}")
    text = "nothing here"
    assert "".join(t.text for t in load_parser(name).parse_tokenize(text)) == text
    assert capsys.readouterr().out == ""


def test_unknown_parser():
    with pytest.raises(Exception, match="No parser with name 'gpe'"):
        load_parser("gpe")


@pytest.mark.parametrize("email, username, provider", [
    ("johndoe@example.com", "johndoe", "example.com"),
    ("j.doe+news@mail.example.co.uk", "j.doe+news", "mail.example.co.uk"),
    ("me@münchen.de", "me", "münchen.de"),
    ("user[at]site.com", "user", "site.com"),
    ("user(at)site.com", "user", "site.com"),
    ("user<AT>site.com", "user", "site.com"),
])
def test_email(email, username, provider):
    text = f"Write to {email}, please."
    [token] = load_parser("email")(text)
    assert token.text == email
    assert token.span == (9, 9 + len(email))
    assert token.entity == "email"
    assert token.metadata == {"username": username, "provider": provider}


@pytest.mark.parametrize("text", ["", "no email", "user@", "a@b", "a@b@c.com"])
def test_not_an_email(text):
    assert load_parser("email")(text) == []


def test_ip():
    ip = load_parser("ip")
    text = "127.0.0.1 and 8.8.8.8:8080, fe80::1 but not 3.5.824 or 999.1.1.1"
    assert [(t.text, t.metadata["custom"]["ip_type"]) for t in ip(text)] == [
        ("127.0.0.1", "ipv4"),
        ("8.8.8.8", "ipv4"),
        ("fe80::1", "ipv6"),
    ]


def test_uri():
    [token] = load_parser("uri")("see https://example.com/a?b=1 for more")
    assert token.text == "https://example.com/a?b=1"
    assert token.metadata["scheme"] == "https"
    assert token.metadata["netloc"] == "example.com"
    assert token.metadata["path"] == "/a"
    assert token.metadata["query"] == "b=1"


def test_symbol():
    assert found(load_parser("symbol"), "Hi, you!") == [
        (",", {"name": "comma"}),
        ("!", {"name": "exclamation_mark"}),
    ]
