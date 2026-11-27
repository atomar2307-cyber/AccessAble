import enum
from typing import Any, Dict, Tuple


class FactValue(enum.Enum):
    TRUE = "True"
    FALSE = "False"
    UNKNOWN = "Unknown"

    @classmethod
    def from_raw(cls, raw: Any) -> "FactValue":
        """Convert raw input (bool, str, None) to a FactValue.
        """
        if isinstance(raw, bool):
            return cls.TRUE if raw else cls.FALSE
        if isinstance(raw, str):
            low = raw.strip().lower()
            if low in {"true", "t", "yes", "1"}:
                return cls.TRUE
            if low in {"false", "f", "no", "0"}:
                return cls.FALSE
        if raw is None:
            return cls.UNKNOWN
        # Default fallback – treat as unknown to be safe
        return cls.UNKNOWN


class FactBase:
    """Container for facts used by the inference engine.

    Facts are stored as a dictionary mapping a *dot‑separated* key (e.g.
    "mobility.ramp_available") to a :class:`FactValue`.
    """

    def __init__(self, initial: Dict[str, Any] | None = None):
        self._facts: Dict[str, FactValue] = {}
        if initial:
            for k, v in initial.items():
                self.set(k, v)

    def set(self, key: str, value: Any) -> None:
        self._facts[key] = FactValue.from_raw(value)

    def get(self, key: str) -> FactValue:
        return self._facts.get(key, FactValue.UNKNOWN)

    def items(self):
        return self._facts.items()

    def __contains__(self, key: str) -> bool:
        return key in self._facts

    def __repr__(self) -> str:
        return f"FactBase({self._facts})"

    def to_dict(self) -> Dict[str, str]:
        """Serialisable representation – values as strings (True/False/Unknown)."""
        return {k: v.value for k, v in self._facts.items()}
