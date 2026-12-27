# Entify NLP

This project is an NLP library that provides tools for entity extraction, tokenization, and parsing. It allows users to define custom entity parsers, tokenize text based on regex patterns, and build pipelines for extracting multiple entities from text. This library is suitable for parsing and identifying structured entities like numbers, IP addresses, emails, and more.

## Features

- **Custom Entity Parsers:**
  - Base class `EntityParser` to create custom parsers.
  - `RegexEntityParser` for parsing entities based on regex patterns.
  - `CallbackEntityParser` to define parsers with a custom callback function.
  
- **Tokenization:**
  - A flexible `RegexTokenizer` for matching custom entities in text.

- **Entity Extraction Pipeline:**
  - `ExtractionPipeline` to combine multiple parsers into a sequential processing pipeline for extracting various entities from a text input.

## Installation

The library requires Python 3.11+. To install, follow these steps:

```bash
# Clone the repository
git clone https://github.com/elijahmanda/Entify.git

# Navigate to the project directory
cd Entify

# Install the library and its dependencies
pip install .
```

A few helper modules need heavier packages, which are only installed if you ask for them:

| Command | Needed for |
| --- | --- |
| `pip install ".[nltk]"` | `nlp.dictionary`, `nlp.utils.nltk_utils` |
| `pip install ".[numpy]"` | `nlp.utils.numpy_utils` |
| `pip install ".[torch]"` | `nlp.utils.pytorch` |
| `pip install ".[tools]"` | `nlp.utils.timer` |

`nlp.dictionary` also needs the NLTK word list: `python -m nltk.downloader words`.

The package is called `entify-nlp`, and is imported as `nlp`. Don't install it next to the `nlp` package on PyPI, which uses the same import name.

The available parsers are `number`, `currency`, `email`, `ip`, `uri` and `symbol`. Dates, places and events are not finished yet.

## Usage

### 1. **Basic Entity Parsing**

You can create a basic entity parser using the `EntityParser` class or its subclasses.

```python
from nlp.parsers import load_parser

# Load a number parser
np = load_parser("number")

# Parse numbers from text
text = "two hundred and twenty five point nine"
tokens = np(text)
for token in tokens:
    print(token.dumps())

# Output:
# {
#   "text": "two hundred and twenty five point nine",
#   "span": [
#     0,
#     38
#   ],
#   "lineno": null,
#   "entity": "number",
#   "metadata": {
#     "number_type": "spoken",
#     "value_type": "float",
#     "value": 225.9
#   }
# }
```

Fractions and complex numbers are read as one number if you turn them on. They are off by default, because "1/2" can also be a date.

```python
from nlp.parsers import load_parser
from nlp.parsers.number import Config

np = load_parser("number", config=Config(parse_fractions=True, parse_complex=True))
for token in np("add 1/2 to 3+4i"):
    print(token.text, token.metadata["value"])

# Output:
# 1/2 0.5
# 3+4i (3+4j)
```

### 2. **Custom Regex-Based Entity Parser**

To create a custom entity parser based on regular expressions, use the `RegexEntityParser`.

```python
from nlp.entity import RegexEntityParser

# Define patterns for custom entities (e.g., number, word)
patterns = [
    ("number", r"\d+(?:\.\d+)?"),
    ("word", r"\w+")
]

# Initialize a RegexEntityParser
parser = RegexEntityParser(patterns)

# Parse entities from text
text = "The price is 23.45 dollars."
tokens = parser(text)
for token in tokens:
    print(token.entity, repr(token.text), token.span)

# Output:
# word 'The' (0, 3)
# word 'price' (4, 9)
# word 'is' (10, 12)
# number '23.45' (13, 18)
# word 'dollars' (19, 26)
```

### 3. **Using the Extraction Pipeline**

The `ExtractionPipeline` allows you to combine multiple entity parsers into a single processing pipeline. This is useful for extracting various entities (e.g., numbers, IPs, and emails) from the same text.

```python
from nlp.parsers import load_parser
from nlp.entity import ExtractionPipeline

# Load individual parsers
ip = load_parser("ip")
email = load_parser("email")
np = load_parser("number")

# Create an extraction pipeline
pipeline = ExtractionPipeline([ip, email, np])

# Extract entities from text
text = "My IP is 127.0.0.1 and email is johndoe@example.com."
tokens = pipeline.extract(text)
for token in tokens:
    if token.entity:
        print(token.entity, token.text, token.span, token.metadata)

# Output:
# ip_address 127.0.0.1 (9, 18) {'custom': {'ip_type': 'ipv4'}}
# email johndoe@example.com (32, 51) {'username': 'johndoe', 'provider': 'example.com'}
```

### 4. **Callback-Based Entity Parser**

To use a parser with a custom callback function, you can define a `CallbackEntityParser`.

```python
from nlp.entity import CallbackEntityParser

# Define a callback function for custom entity extraction
def extract_dates(text):
    # Assume we extract dates in a certain format (for demo purposes)
    return [("2024-01-01", "date", (0, 10))]

# Initialize a CallbackEntityParser
date_parser = CallbackEntityParser(callback=extract_dates)

# Parse dates from text
tokens = date_parser("2024-01-01 is the start of the new year.")
for token in tokens:
    print(token.entity, repr(token.text), token.span)

# Output:
# date '2024-01-01' (0, 10)
```

### 5. **Extracting Entities from Tokens**

To extract additional entities from existing tokens, you can use the `extract_entities_from_tokens` method.

```python
from nlp.entity import extract_entities_from_tokens
from nlp.parsers import load_parser
from nlp.tokens import Token

# Assume we have some tokens, one of which is already known
tokens = [
    Token(text="127.0.0.1", span=(0, 9), entity="ip_address"),
    Token(text=" belongs to johndoe@example.com", span=(9, 40)),
]

# Look for emails in the tokens that have no entity yet
email_parser = load_parser("email")
new_tokens = extract_entities_from_tokens(email_parser, tokens)

for token in new_tokens:
    print(token.entity, repr(token.text), token.span)

# Output:
# ip_address '127.0.0.1' (0, 9)
# None ' belongs to ' (9, 21)
# email 'johndoe@example.com' (21, 40)
```

## Running the tests

```bash
pip install -e ".[test]"
pytest
```

## Conclusion

This library provides flexible tools for entity extraction and tokenization, making it easy to customize parsers and extract structured information from unstructured text. By leveraging `RegexEntityParser`, `CallbackEntityParser`, and the `ExtractionPipeline`, you can build sophisticated NLP pipelines tailored to your needs.

## Contributing

Contributions are welcome! Feel free to fork the repository and submit pull requests with improvements or new features.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for details. Parts of the code come from other projects, whose licenses are in [licenses](licenses).
