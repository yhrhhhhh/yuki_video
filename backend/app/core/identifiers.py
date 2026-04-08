from uuid import UUID

from app.core.exceptions import BadRequestError


def parse_uuid(raw_value: str, field_name: str) -> UUID:
    try:
        return UUID(raw_value)
    except ValueError as exc:
        raise BadRequestError(f"Invalid {field_name}.") from exc
