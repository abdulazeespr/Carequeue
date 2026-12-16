import datetime as dt
import re

from app.domain.entities import Schedule
from app.domain.errors import Conflict, InvalidInput, InvalidPhone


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


BOOKING_DAYS = 7


def upcoming_dates(weekday: int, end_time: dt.time, now: dt.datetime) -> list[dt.date]:
    """Dates on this weekday within the booking window, skipping one that has already ended.

    `now` is the hospital's local time.
    """
    dates = (now.date() + dt.timedelta(days=offset) for offset in range(BOOKING_DAYS))
    return [
        date
        for date in dates
        if date.weekday() == weekday and (date > now.date() or end_time > now.time())
    ]


def check_schedule(new: Schedule, others: list[Schedule]) -> None:
    if new.end_time <= new.start_time:
        raise InvalidInput("End time must be after start time")
    if not new.is_active:
        return
    for other in others:
        if (
            other.id != new.id
            and other.is_active
            and other.doctor_id == new.doctor_id
            and other.weekday == new.weekday
            and new.start_time < other.end_time
            and other.start_time < new.end_time
        ):
            raise Conflict("This doctor already has a schedule at that time")
