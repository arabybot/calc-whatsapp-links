"""Reads the example numbers of every country, written in the ways of that country, beside Google's own library (pip install phonenumbers)."""
import json
import os
import sys

import phonenumbers
from phonenumbers import PhoneNumberFormat as Format

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "extension", "pythonpath"))
from arabybot_chat_links import phones  # noqa: E402

with open(os.path.join(ROOT, "tests", "examples.json")) as source:
    examples = json.load(source)
checked, different = 0, []
for region, kinds in examples.items():
    for national in kinds.values():
        number = phonenumbers.parse("+" + phones.REGIONS[region]["code"] + national)
        for form in (Format.NATIONAL, Format.INTERNATIONAL, Format.E164):
            text = phonenumbers.format_number(number, form)
            theirs = phonenumbers.format_number(phonenumbers.parse(text, region), Format.E164)[1:]
            try:
                ours = phones.read(text, region)[1]
            except phones.Wrong as wrong:
                ours = wrong.reason
            checked += 1
            if ours != theirs:
                different.append((region, text, theirs, ours))
print(checked, "numbers read,", len(different), "different")
for row in different:
    print(*row)
sys.exit(bool(different))
