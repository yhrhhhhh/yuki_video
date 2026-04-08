class AppException(Exception):
    def __init__(self, message: str, status_code: int) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class NotFoundError(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, status_code=404)


class BadRequestError(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, status_code=400)


class ExternalServiceError(AppException):
    def __init__(self, message: str) -> None:
        super().__init__(message=message, status_code=502)
