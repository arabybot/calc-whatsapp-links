"""Writes regions.json and tests/examples.json.

    python3 tools/regions.py PhoneNumberMetadata.xml names.json

The first file is resources/PhoneNumberMetadata.xml of https://github.com/google/libphonenumber (Apache License 2.0); the
second holds the name of every country in English, Arabic and French, from the Unicode CLDR.
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ElementTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OTHERS = ("fixedLine", "voip", "uan", "tollFree", "personalNumber", "sharedCost")


def tight(text):
    return re.sub(r"\s+", "", text or "")


def write(path, rows):
    lines = ("%s: %s" % (json.dumps(key), json.dumps(row, ensure_ascii=False, separators=(",", ":"))) for key, row in sorted(rows.items()))
    with open(os.path.join(ROOT, path), "w", encoding="utf-8", newline="\n") as target:
        target.write("{\n" + ",\n".join(lines) + "\n}\n")


territories = ElementTree.parse(sys.argv[1]).getroot().find("territories")
with open(sys.argv[2], encoding="utf-8") as source:
    names = json.load(source)
regions, examples = {}, {}
for territory in territories:
    region = territory.get("id")
    if not re.fullmatch("[A-Z]{2}", region or ""):
        continue

    def pattern(kind):
        return tight(territory.findtext(kind + "/nationalNumberPattern"))

    row = {"code": territory.get("countryCode"), "names": names[region], "any": pattern("generalDesc"), "mobile": pattern("mobile"),
           "other": "|".join(dict.fromkeys(filter(None, map(pattern, OTHERS))))}
    if territory.get("mainCountryForCode") == "true":
        row["main"] = True
    for key, value in (("lead", territory.get("leadingDigits")), ("rule", territory.get("nationalPrefixTransformRule")),
                       ("trunk", territory.get("nationalPrefixForParsing") or territory.get("nationalPrefix")),
                       ("out", territory.get("internationalPrefix"))):
        if value and (key, value) != ("out", "00"):
            row[key] = tight(value)
    regions[region] = row
    examples[region] = {kind: territory.findtext(kind + "/exampleNumber") for kind in ("mobile", "fixedLine")
                        if territory.findtext(kind + "/exampleNumber")}
write("extension/pythonpath/arabybot_chat_links/regions.json", regions)
write("tests/examples.json", examples)
print(len(regions), "countries")
