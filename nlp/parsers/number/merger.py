from __future__ import annotations

from math import log10
from typing import Iterator, List, Optional

from more_itertools import windowed

from nlp.tokens import Token
from nlp.constants import NUMBER
from .core import generate_info
from .ejtoken import tokenize
from .normalize import Pipe


def _tok(text, data):
    return tokenize(Pipe(data)(text))


class Merger:

    def __init__(
        self,
        data,
        exceptions: List[str] = None,
        **kwargs,
    ) -> None:
        self.data = data
        self.config = data.config
        if exceptions is None:
            exceptions = ("hundred",)
        self.exceptions = set(exceptions)

    def merge_multiples(self, tokens: List[Token], og_text: str) -> Iterator[Token]:
        # num < 1000 -> multiple thousand, million, billion, ...

        multiples = set(filter(
            lambda x: x not in self.exceptions,
            self.data.MULTIPLES.keys()
        ))
        iterator = list(windowed(tokens, 2))
        i = 0
        last_start = None
        while True:
            try:
                t1, t2 = iterator[i]
                last_start = t2.span[0]
                value1 = t1.metadata["value"]
                value2 = t2.metadata["value"]

            except (IndexError, KeyError):
                break
            if t2 is None:
                if t1.span[0] != last_start:
                    yield t1
                break

            # or value1 > 1000:
            if _tok(t2.text.lower().strip(), self.data)[0] not in multiples:
                if t1.span[0] != last_start:

                    yield t1
                if (i + 1) == len(iterator) and t2 is not None:
                    yield t2
            else:
                span = (t1.span[0], t2.span[1])
                text = og_text[span[0]: span[1]]
                exponent = int(log10(value2))
                if abs(value1) >= 1:
                    value = (value1 * pow(10, exponent + 1)) + \
                        (value2 - pow(10, exponent))
                else:
                    value = value1 * value2
                tokens = _tok(text, self.data)
                info = generate_info(text, tokens, span,
                                     self.data, value=value)
                info.pop("span")
                yield Token(text, span=span, entity=NUMBER, metadata=info)
            i += 1

    def merge_points(self, tokens: List[Token], og_text: str) -> Iterator[Token]:
        return tokens

    def _joined_by_and(self, t1: Token, t2: Token, og_text: str) -> bool:
        """
        Whether "and" makes one number of t1 and t2, as in "5 and a quarter"
        and "2 thousand and 5", but not in "pages 10 and 12"
        """
        between = og_text[t1.span[1]: t2.span[0]].lower().split()
        if between not in (["and"], ["and", "a"]):
            return False
        value1 = t1.metadata["value"]
        value2 = t2.metadata["value"]
        if isinstance(value1, complex) or isinstance(value2, complex):
            return False

        last_word = t2.text.lower().split()[-1]
        if last_word in self.data.INFORMAL_ALL and 0 < value2 < 1:
            return float(value1).is_integer()

        multiple = t1.text.lower().split()[-1]
        if between == ["and", "a"] or multiple in self.data.ORDINAL_MULTIPLES:
            return False
        return 0 < value2 < self.data.MULTIPLES.get(multiple, 0)

    def merge_informals(self, tokens: List[Token], og_text: str) -> Iterator[Token]:
        """
        5 and a quarter
        """
        current = tokens[0]
        for token in tokens[1:]:
            if not self._joined_by_and(current, token, og_text):
                yield current
                current = token
                continue
            span = current.span[0], token.span[1]
            value = current.metadata["value"]
            # minus two and a half -> -2.5
            if value < 0:
                value -= token.metadata["value"]
            else:
                value += token.metadata["value"]
            metadata = {
                "value": value,
                "number_type": "spoken",
                "value_type": "integer" if isinstance(value, int) else "float"
            }
            current = Token(og_text[span[0]: span[1]], span=span,
                            metadata=metadata, entity=NUMBER)
        yield current

    def merge(self, tokens: List[Token], og_text: str) -> List[Token]:
        if len(tokens) <= 1:
            return tokens
        new_tokens = tokens
        if self.config.merge_multiples:
            new_tokens = list(self.merge_multiples(
                tokens, og_text)) or new_tokens

        if self.config.merge_points:
            new_tokens = list(self.merge_points(
                new_tokens, og_text)) or new_tokens
        if self.config.merge_informals:
            new_tokens = list(self.merge_informals(
                new_tokens, og_text)) or new_tokens
        return new_tokens
