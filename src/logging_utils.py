"""Structured, PII-redacted logging helper for analytics scripts."""

from __future__ import annotations

import logging
import re

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


class RedactingFormatter(logging.Formatter):
    """Formats log records with ISO timestamps while redacting email addresses."""

    def format(self, record: logging.LogRecord) -> str:
        msg = super().format(record)
        return EMAIL_PATTERN.sub("[REDACTED_EMAIL]", msg)


def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(
            RedactingFormatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
        )
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger
