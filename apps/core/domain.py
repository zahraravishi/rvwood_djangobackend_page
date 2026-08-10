class DomainConflictError(RuntimeError):
    def __init__(self, code: str, message: str, fields: dict[str, list[str]] | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.fields = fields or {}
