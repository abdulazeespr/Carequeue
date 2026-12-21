"""Keeps phone numbers out of logs and traces."""

import logging
import re

PHONE = re.compile(r"(?<!\d)(\+91[\s-]?)?\d{5}[\s-]?\d{5}(?!\d)")


def mask_phones(text: str) -> str:
    return PHONE.sub("[phone]", text)


class MaskingFormatter(logging.Formatter):
    """Masks the finished line, so tracebacks are covered too."""

    def __init__(self, inner: logging.Formatter) -> None:
        super().__init__()
        self.inner = inner

    def format(self, record: logging.LogRecord) -> str:
        return mask_phones(self.inner.format(record))


def mask_logs() -> None:
    root = logging.getLogger()
    if not root.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        root.addHandler(handler)
    for name in (None, "uvicorn", "uvicorn.access", "uvicorn.error"):
        for handler in logging.getLogger(name).handlers:
            if not isinstance(handler.formatter, MaskingFormatter):
                handler.setFormatter(MaskingFormatter(handler.formatter or logging.Formatter()))
