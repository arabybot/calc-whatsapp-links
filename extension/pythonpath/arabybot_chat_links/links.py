"""The address that opens a chat, and the message that waits in it."""
import re
from urllib.parse import quote

from . import phones

PLACE = re.compile(r"\{([^{}\n]+)\}")


def chat(value, country=None, message=None):
    digits = phones.read(value, country)[1]
    text = "" if message is None else str(message).strip()
    return "https://wa.me/" + digits + ("?text=" + quote(text, safe="") if text else "")


def column(name, headings):
    """{B}, or {Name} when a column has that heading: its place in the row, None when there is no such column"""
    name = name.strip()
    for index, heading in enumerate(headings):
        if str(heading).strip().casefold() == name.casefold() and name:
            return index
    if re.fullmatch("[A-Za-z]{1,3}", name):
        index = 0
        for letter in name.upper():
            index = index * 26 + ord(letter) - 64
        return index - 1
    return None


def unknown_places(message, headings):
    return [found[1] for found in PLACE.finditer(message) if column(found[1], headings) is None]


def fill(message, headings, cell):
    """Puts the cells of one row in the message. `cell` gives the text of the cell in a column."""
    return PLACE.sub(lambda found: cell(column(found[1], headings)).strip(), message)
