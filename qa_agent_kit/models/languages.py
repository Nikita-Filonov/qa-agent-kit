from enum import StrEnum
from typing import Final, Self

from qa_agent_kit.errors import KitError


class Language(StrEnum):
    BASE = "base"
    GO = "go"
    PYTHON = "python"

    @classmethod
    def parse(cls, value: str) -> Self:
        try:
            return cls(value)
        except ValueError:
            raise KitError(f"Unknown language: {value}. Available: {', '.join(cls)}.") from None

    @property
    def groups(self) -> tuple["Language", ...]:
        if self is Language.BASE:
            return (self,)
        return Language.BASE, self


DEFAULT_LANGUAGE: Final = Language.PYTHON
