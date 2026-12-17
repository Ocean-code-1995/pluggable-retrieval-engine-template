from typing import Literal

from ..base import Section


class Memory(Section):
    provider: Literal["memory"] = "memory"
