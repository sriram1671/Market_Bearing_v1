class AppError(Exception):
    def __init__(self, message: str, status_code: int = 400, code: str = "bad_request") -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.code = code


class NotConfigured(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=503, code="not_configured")


class QueryRejected(AppError):
    def __init__(self, message: str) -> None:
        super().__init__(message, status_code=400, code="query_rejected")
