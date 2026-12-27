import re
from pathlib import Path

import pytest

README = Path(__file__).parent.parent / "README.md"
EXAMPLES = re.findall(
    r"```python\n(.*?)# Output:\n(.*?)```",
    README.read_text(encoding="utf-8"),
    re.S,
)


def test_every_example_shows_its_output():
    assert len(EXAMPLES) == README.read_text(encoding="utf-8").count("```python") == 6


@pytest.mark.parametrize("code, output", EXAMPLES)
def test_example_prints_the_output_shown(code, output, capsys):
    exec(code, {})
    expected = re.sub(r"(?m)^# ", "", output)
    assert capsys.readouterr().out == expected
