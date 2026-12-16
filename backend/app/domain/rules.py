import re

from app.domain.errors import InvalidPhone


def normalize_phone(raw: str) -> str:
    """Return a 10 digit Indian mobile number, accepting spaces, dashes and +91."""
    phone = re.sub(r"[\s\-()]", "", raw)
    if phone.startswith("+91"):
        phone = phone[3:]
    if not re.fullmatch(r"[0-9]{10}", phone):
        raise InvalidPhone("Enter a 10 digit phone number")
    return phone


def clean_name(raw: str) -> str:
    return " ".join(raw.split())


def same_name(first: str, second: str) -> bool:
    return clean_name(first).casefold() == clean_name(second).casefold()
