"""
Repair of UTF-8 text that was decoded as Windows-1252 ("mojibake"):
'ModÃ©lisation' -> 'Modélisation', 'Ù†Ù…Ø°Ø¬Ø©' -> 'نمذجة'.

Conservative: a value is changed only if it contains typical mojibake
sequences AND the reverse transformation decodes as valid UTF-8.
"""
import re

_MARKERS = re.compile('[ÃÂØÙâ][\u0080-\u00bf\u0152\u0153\u0160\u0161\u0178\u017d\u017e\u0192\u02c6\u02dc\u2013\u2014\u2018-\u201e\u2020-\u2022\u2026\u2030\u2039\u203a\u20ac\u2122]')


def _to_bytes(text):
    out = bytearray()
    for ch in text:
        code = ord(ch)
        if code < 0x80 or 0x80 <= code <= 0x9f and ch.encode('cp1252', 'ignore') == b'':
            out.append(code)            # ASCII or undefined cp1252 byte kept as C1 char
            continue
        try:
            out += ch.encode('cp1252')
        except UnicodeEncodeError:
            if code <= 0xff:
                out.append(code)
            else:
                raise
    return bytes(out)


def repair_mojibake(value):
    if not isinstance(value, str) or not _MARKERS.search(value):
        return value
    try:
        fixed = _to_bytes(value).decode('utf-8')
    except (UnicodeEncodeError, UnicodeDecodeError):
        return value
    return fixed if fixed != value else value
