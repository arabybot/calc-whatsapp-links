"""Installs the package in a real LibreOffice, with an empty profile, and uses it.

    python3 tests/office.py dist/chat-links-for-whatsapp.oxt [soffice]

Run it with a Python that has the module `uno`: the one of the system on Linux, the one inside LibreOffice elsewhere.
"""
import os
import subprocess
import sys
import tempfile
import time

import uno
from com.sun.star.beans import PropertyValue

sys.stdout.reconfigure(encoding="utf-8")
package = os.path.abspath(sys.argv[1])
office = sys.argv[2] if len(sys.argv) > 2 else "soffice"
folder = tempfile.mkdtemp()
profile = "-env:UserInstallation=" + uno.systemPathToFileUrl(os.path.join(folder, "profile"))
unopkg = os.path.join(os.path.dirname(office), "unopkg" + (".com" if os.name == "nt" else ""))
subprocess.run([unopkg, "add", "--suppress-license", package, profile], check=True, timeout=300)
place = "socket,host=127.0.0.1,port=2002;urp;"
process = subprocess.Popen([office, profile, "--headless", "--norestore", "--nologo", "--accept=" + place])


def connect():
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    for _ in range(90):
        try:
            return resolver.resolve("uno:" + place + "StarOffice.ComponentContext")
        except Exception:
            time.sleep(1)
    raise SystemExit("LibreOffice did not start")


def same(found, wanted, what):
    print("ok " if found == wanted else "BAD", what, repr(found) if found == wanted else "%r, not %r" % (found, wanted))
    failures.append(what) if found != wanted else None


failures = []
context = connect()
desktop = context.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", context)
document = desktop.loadComponentFromURL("private:factory/scalc", "_blank", 0, ())
document.getCurrentController().getFrame().activate()  # without a screen, Windows makes no window the current one
sheet = document.getSheets().getByIndex(0)
cell = sheet.getCellRangeByName

rows = (("Phone", "Name", "Order"), ("0100 123 4567", "Mona", 12.0), (1112345678.0, "Ali", 13.0), ("+966 50 123 4567", "Sara", 14.0),
        ("0100 12", "Omar", 15.0), ("", "Nobody", 16.0), ("٠١٢٢٣٤٥٦٧٨٩", "هدى", 17.0))
cell("A1:C7").setDataArray(rows)
for place_, formula, wanted in (
        ("E1", '=WAPHONE(A2;"EG")', "+201001234567"), ("E2", '=WAPHONE(A3;20)', "+201112345678"), ("E3", "=WAPHONE(A4)", "+966501234567"),
        ("E4", '=WALINK(A2;"مصر";"Hello "&B2)', "https://wa.me/201001234567?text=Hello%20Mona"), ("E5", '=WALINK(A4)', "https://wa.me/966501234567"),
        ("E6", '=WAPROBLEM(A2;"EG")', ""), ("E7", '=WAPROBLEM(A5;"EG")', "Egypt has no number like this one. Is a digit missing?"),
        ("E8", "=WAPROBLEM(A2)", "Write the country, or start the number with +.")):
    cell(place_).setFormula(formula)
    same(cell(place_).getString(), wanted, formula)
cell("E9").setFormula('=WAPHONE(A5;"EG")')
same(cell("E9").getError() != 0, True, "a wrong number gives an error")
cell("E10").setFormula('=IFERROR(WAPHONE(A5;"EG");"?")')
same(cell("E10").getString(), "?", "IFERROR catches it")
cell("E1:E10").clearContents(1023)

menu = context.ServiceManager.createInstanceWithContext("com.arabybot.calc.ChatLinksMenu", context)
document.getCurrentController().select(cell("A1:A1048576"))
menu.trigger("links:EG:Hello {Name}, order {C} left.")
same(cell("D1").getString(), "WhatsApp", "the heading of the new column")
fields = [cell("D%d" % row).getTextFields() for row in (2, 3, 4, 7)]
same([field.getCount() for field in fields], [1, 1, 1, 1], "a link in every row")
same(fields[1].getByIndex(0).URL, "https://wa.me/201112345678?text=Hello%20Ali%2C%20order%2013%20left.", "the link of row 3")
same(fields[3].getByIndex(0).URL.split("?")[0], "https://wa.me/201223456789", "Arabic digits")
same(cell("D2").getString(), "Open chat", "what is read in the cell")
same(cell("D5").getString(), "Egypt has no number like this one. Is a digit missing?", "the reason beside a wrong number")
same(cell("D6").getString(), "", "nothing beside an empty cell")

saved = uno.systemPathToFileUrl(os.path.join(folder, "links.xlsx"))
document.storeToURL(saved, (PropertyValue("FilterName", 0, "Calc MS Excel 2007 XML", 0),))
excel = desktop.loadComponentFromURL(saved, "_blank", 0, (PropertyValue("Hidden", 0, True, 0),))
again = excel.getSheets().getByIndex(0).getCellRangeByName("D3")
same(again.getTextFields().getCount() and again.getTextFields().getByIndex(0).URL.split("?")[0], "https://wa.me/201112345678", "the link in an Excel file")
excel.close(True)

document.getUndoManager().undo()
same(cell("D3").getString() + cell("D1").getString(), "", "one step of Undo takes all of it back")
document.getCurrentController().select(cell("A2:A7"))
menu.trigger("tidy:EG")
same([cell("A%d" % row).getString() for row in range(2, 8)],
     ["+201001234567", "+201112345678", "+966501234567", "0100 12", "", "+201223456789"], "the numbers in order, the wrong one as it was")
menu.trigger("links:EG:{City}")
same(cell("D2").getString() + cell("D1").getString(), "", "a column that is not there writes nothing")

menu.trigger("links:EG:")
same([cell("D1").getString(), cell("D2").getTextFields().getByIndex(0).URL], ["WhatsApp", "https://wa.me/201001234567"], "the heading above a selection")

document.close(True)
try:
    desktop.terminate()
except Exception:
    pass
process.wait(60)
sys.exit("%d wrong" % len(failures) if failures else 0)
