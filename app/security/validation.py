import re
import unicodedata


def sanitize_text(value: str, max_length: int = 100) -> str:
    """
    Normalize and sanitize plain-text input.

    This is a basic text-cleaning helper, not a substitute
    for context-aware output encoding.
    """
    if not isinstance(value, str):
        raise ValueError("Input must be a string.")

    value = unicodedata.normalize("NFKC", value)
    value = value.strip()

    # Remove control characters.
    value = "".join(
        char for char in value
        if unicodedata.category(char)[0] != "C"
    )

    if len(value) > max_length:
        raise ValueError(f"Input must not exceed {max_length} characters.")

    return value


def validate_location(value: str) -> str:
    """Validate a location search string."""
    value = sanitize_text(value, max_length=100)

    if not value:
        raise ValueError("Location cannot be empty.")

    if not re.search(r"[a-zA-Z0-9]", value):
        raise ValueError("Location must contain letters or numbers.")

    return value


def validate_connector_type(value: str) -> str:
    """Allow only supported connector types."""
    allowed_types = {
        "CCS2",
        "Type 2",
        "CHAdeMO",
        "GB/T",
    }

    value = sanitize_text(value, max_length=30)

    for connector in allowed_types:
        if value.lower() == connector.lower():
            return connector

    raise ValueError("Unsupported connector type.")