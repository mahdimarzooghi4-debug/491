"""Normalize Iranian mobile numbers without guessing missing digits."""
import re

_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def normalize_mobile(value: str | None) -> str | None:
    if value is None:
        return None
    text = value.translate(_DIGITS).strip()
    text = re.sub(r"[\s\-()]+", "", text)
    if text.startswith("+98"):
        text = "0" + text[3:]
    elif text.startswith("0098"):
        text = "0" + text[4:]
    elif re.fullmatch(r"9\d{9}", text):
        text = "0" + text
    return text if re.fullmatch(r"09\d{9}", text) else None
