import re
from typing import List

from nlp.constants import CURRENCY
from nlp.parsers import load_parser
from nlp.entity import (
    RegexEntityParser,
    ExtractionPipeline
)
from nlp.tokens import Token
from nlp.utils.regex import (
    bound,
    join,
    preprocess_names_to_patterns,
    B_LEFT_NO_LETTER,
    B_RIGHT_NO_LETTER,
)
from nlp.utils.sequences import flatten_sequences
from nlp.constants import CURRENCY
from nlp.parsers.currency.db import CurrencyDB
from nlp.parsers.currency import constants as C


def _symbols_regex(entry: str) -> str:
    # Case matters in a symbol: "OR" is the Omani rial, "or" is a word
    symbols = join(map(re.escape, CurrencyDB.all_entries(entry)))
    return bound(
        f"(?-i:{symbols})",
        sides=[B_LEFT_NO_LETTER, B_RIGHT_NO_LETTER]
    )


CURRENCY_SYMBOL_REGEX = _symbols_regex(C.SYMBOL)
CURRENCY_SYMBOL_NATIVE_REGEX = _symbols_regex(C.SYMBOL_NATIVE)

CURRENCY_NAME_REGEX = bound(
    join(
        preprocess_names_to_patterns(
            CurrencyDB.all_entries(C.NAME)
        )
    ),
    sides=[B_LEFT_NO_LETTER, B_RIGHT_NO_LETTER]
)

CURRENCY_MAJOR_SINGLE_REGEX = bound(
    join(
        preprocess_names_to_patterns(
            CurrencyDB.all_entries(C.MAJOR_SINGLE)
        )
    ),
    sides=[B_LEFT_NO_LETTER, B_RIGHT_NO_LETTER]
)

CURRENCY_MAJOR_PLURAL_REGEX = bound(
    join(
        preprocess_names_to_patterns(
            CurrencyDB.all_entries(C.MAJOR_PLURAL)
        )
    ),
    sides=[B_LEFT_NO_LETTER, B_RIGHT_NO_LETTER]
)

CURRENCY_MINOR_SINGLE_REGEX = bound(
    join(
        preprocess_names_to_patterns(
            CurrencyDB.all_entries(C.MINOR_SINGLE)
        )
    ),
    sides=[B_LEFT_NO_LETTER, B_RIGHT_NO_LETTER]
)

CURRENCY_MINOR_PLURAL_REGEX = bound(
    join(
        preprocess_names_to_patterns(
            CurrencyDB.all_entries(C.MINOR_PLURAL)
        )
    ),
    sides=[B_LEFT_NO_LETTER, B_RIGHT_NO_LETTER]
)

CURRENCY_ALIAS_MAJOR_SINGLE_REGEX = bound(
    join(
        preprocess_names_to_patterns(
            flatten_sequences(CurrencyDB.all_entries(C.MAJOR_SINGLE, alias=True)
                              ))
    ),
    sides=[B_LEFT_NO_LETTER, B_RIGHT_NO_LETTER]
)

CURRENCY_ALIAS_MAJOR_PLURAL_REGEX = bound(
    join(
        preprocess_names_to_patterns(
            flatten_sequences(CurrencyDB.all_entries(C.MAJOR_PLURAL, alias=True)
                              ))
    ),
    sides=[B_LEFT_NO_LETTER, B_RIGHT_NO_LETTER]
)

CURRENCY_ALIAS_MINOR_SINGLE_REGEX = bound(
    join(
        preprocess_names_to_patterns(
            flatten_sequences(CurrencyDB.all_entries(C.MINOR_SINGLE, alias=True)
                              ))
    ),
    sides=[B_LEFT_NO_LETTER, B_RIGHT_NO_LETTER]
)

CURRENCY_ALIAS_MINOR_PLURAL_REGEX = bound(
    join(
        preprocess_names_to_patterns(
            flatten_sequences(CurrencyDB.all_entries(C.MINOR_PLURAL, alias=True)
                              ))
    ),
    sides=[B_LEFT_NO_LETTER, B_RIGHT_NO_LETTER]
)

PATTERNS = [
    # Symbols
    (CURRENCY_SYMBOL_REGEX, CURRENCY + "-" + C.SYMBOL),
    (CURRENCY_SYMBOL_NATIVE_REGEX, CURRENCY + "-" + C.SYMBOL_NATIVE),
    # Name. eg: Zambian kwacha
    (CURRENCY_NAME_REGEX, CURRENCY + "-" + C.NAME),
    # Major
    (CURRENCY_MAJOR_PLURAL_REGEX, CURRENCY + "-" + C.MAJOR_PLURAL),
    (CURRENCY_MAJOR_SINGLE_REGEX, CURRENCY + "-" + C.MAJOR_SINGLE),
    # Minor
    (CURRENCY_MINOR_PLURAL_REGEX, CURRENCY + "-" + C.MINOR_PLURAL),
    (CURRENCY_MINOR_SINGLE_REGEX, CURRENCY + "-" + C.MINOR_SINGLE),
    # Alias Plural
    (CURRENCY_ALIAS_MAJOR_PLURAL_REGEX, CURRENCY + "-" + C.MAJOR_PLURAL + "-alias"),
    (CURRENCY_ALIAS_MINOR_PLURAL_REGEX, CURRENCY + "-" + C.MINOR_PLURAL + "-alias"),
    # Alias Single
    (CURRENCY_ALIAS_MAJOR_SINGLE_REGEX, CURRENCY + "-" + C.MAJOR_SINGLE + "-alias"),
    (CURRENCY_ALIAS_MINOR_SINGLE_REGEX, CURRENCY + "-" + C.MINOR_SINGLE + "-alias")
]

# No letter of any alphabet on either side, so that "eur" isn't found in "Europe"
_OTHER_SIDES = [r"(?<![^\W\d_])", r"(?![^\W\d_])"]
PATTERNS.extend(
    (bound(re.escape(currency.strip()), sides=_OTHER_SIDES), "OTHER-CURRENCIES")
    for currency in C.OTHER_CURRENCIES
)

PATTERNS = filter(
    lambda p: p[0] not in (
        bound(join([])),
        bound(
            join([]),
            sides=[
                B_LEFT_NO_LETTER,
                B_RIGHT_NO_LETTER,
            ]
        )
    ),
    PATTERNS,
)
PATTERNS = [(name.upper(), pattern) for (pattern, name) in PATTERNS]


class CurrencyTokenizer:

    def __init__(self):
        self._parser = RegexEntityParser(PATTERNS)

    @property
    def parser(self) -> RegexEntityParser:
        return self._parser

    def tokenize(self, text: str):
        tokens = self._parser(text)
        self._merge_demonym(tokens)
        self._norm_entities(tokens)
        return tokens

    def _merge_demonym(self, tokens):
        pass

    def _norm_entities(self, tokens: List[Token]) -> None:
        for token in tokens:
            token.metadata["fine_grained_entity"] = token.entity
            token.entity = CURRENCY
