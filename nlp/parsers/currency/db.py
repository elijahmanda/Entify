import json
from functools import lru_cache
from typing import (
    List,
    Dict,
    Any,
    Iterator,
    Optional,
)

from nlp.data import get_data_path
from nlp.parsers.currency import constants as C

CURRENCY_FILE = get_data_path("currency") / "currencies.json"


@lru_cache(maxsize=1)
def _read_db() -> List[Dict]:
    with CURRENCY_FILE.open(encoding="utf-8") as fp:
        data = list(json.load(fp).values())
    for d in data:
        for currency_alias in C.CURRENCY_ALIASES:
            currency_alias = currency_alias.copy()
            demonym = currency_alias.pop(C.DEMONYM)
            if d[C.DEMONYM] == demonym:
                d[C.ALIAS] = currency_alias
                break
    return data


class CurrencyDB:

    @classmethod
    def all_entries(cls, entry: Optional[str] = None, alias: bool = False) -> Iterator[Any]:
        for value in _read_db():
            if alias:
                value = value.get(C.ALIAS)
                if value is None:
                    continue
            if entry is not None:
                yield value[entry]
            else:
                yield value
