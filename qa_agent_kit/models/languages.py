from enum import StrEnum
from typing import Final


class Language(StrEnum):
    BASE = "base"
    GO = "go"
    PYTHON = "python"

    @property
    def groups(self) -> tuple["Language", ...]:
        if self is Language.BASE:
            return (self,)
        return Language.BASE, self


DEFAULT_LANGUAGE: Final = Language.PYTHON
