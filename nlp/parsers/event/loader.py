import json
from functools import lru_cache

from nlp.constants import EVENT
from nlp.data import get_data_path


patterns_file = get_data_path("event/preprocessed_patterns.json")


@lru_cache(maxsize=1)
def load_patterns():
    with patterns_file.open(encoding="utf-8") as f:
        patterns = json.load(f)
    return [(pattern, EVENT) for pattern in patterns]
