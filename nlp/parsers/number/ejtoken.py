import re
from typing import List


class Tokenizer:

    # starting quotes
    STARTING_QUOTES = [
        (re.compile(r"^[\"']"), r"``"),
        (re.compile(r"(``)"), r" \1 "),
        (re.compile(r"([ \(\[{<])(\"|\'{2})"), r"\1 `` "),
    ]

    # punctuation
    PUNCTUATION = [
        (re.compile(r"([,'])([^\d])"), r"  \1   \2"),
        (re.compile(r"([:,])$"), r" \1 "),
        (re.compile(r"[;@#%&/:?!]"), r"   \g<0>   "),
    ]

    # Pads parentheses
    PARENS_BRACKETS = (re.compile(r"[\]\[\(\)\{\}\<\>]"), r"   \g<0>   ")

    DOUBLE_DASHES = (re.compile(r"--"), r"   --   ")

    # ending quotes
    ENDING_QUOTES = [
        (re.compile(r"([\D])([\"'])(\d)"), r"  \1   \2   \3  "),
        (re.compile(r"([\"'])([\D])"), r"  \1   \2  "),
        (re.compile(r"([\D])([\"'])"), r"  \1   \2  "),
    ]

    def tokenize(
        self, text: str
    ) -> List[str]:
        text = f" {text} "
        for regexp, substitution in self.STARTING_QUOTES:
            text = regexp.sub(substitution, text)

        for regexp, substitution in self.PUNCTUATION:
            text = regexp.sub(substitution, text)

        # Handles parentheses.
        regexp, substitution = self.PARENS_BRACKETS
        text = regexp.sub(substitution, text)

        # Handles double dash.
        regexp, substitution = self.DOUBLE_DASHES
        text = regexp.sub(substitution, text)

        # add extra space to make things easier
        text = " " + text + " "

        for regexp, substitution in self.ENDING_QUOTES:
            text = regexp.sub(substitution, text)

        return text.split()

    def __call__(self, text):
        return self.tokenize(text)


tokenizer = Tokenizer()


def tokenize(text: str) -> list[str]:
    return tokenizer.tokenize(text)
