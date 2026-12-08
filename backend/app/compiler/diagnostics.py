from dataclasses import asdict, dataclass


@dataclass
class Diagnostic:
    code: str
    severity: str
    message: str
    line: int = 1
    column: int = 1
    suggestion: str | None = None

    def to_dict(self):
        return asdict(self)
