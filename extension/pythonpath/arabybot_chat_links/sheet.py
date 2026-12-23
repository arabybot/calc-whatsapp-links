"""Reads the selected cells and writes in the sheet."""
from com.sun.star.table.CellContentType import EMPTY

from . import links, phones, texts

RED = 0xB3261E


class Refused(Exception):
    """Nothing was written. The message is for the user."""


class Selection:
    """The visible, filled cells of the first selected column"""

    def __init__(self, document, language):
        self.document, self.language = document, language
        chosen = document.getCurrentSelection()
        if chosen is None or not chosen.supportsService("com.sun.star.sheet.SheetCellRange"):
            raise Refused(texts.say(language, "select"))
        self.sheet = chosen.getSpreadsheet()
        if self.sheet.isProtected():
            raise Refused(texts.say(language, "protected"))
        area = chosen.getRangeAddress()
        self.column = area.StartColumn
        used = self.sheet.createCursor()
        used.gotoEndOfUsedArea(False)
        used = used.getRangeAddress()
        self.last_column, last_row = used.EndColumn, min(area.EndRow, used.EndRow)
        self.rows = []
        if area.StartRow <= last_row:
            cells = self.sheet.getCellRangeByPosition(self.column, area.StartRow, self.column, last_row)
            for part in cells.queryVisibleCells().getRangeAddresses():
                values = self.sheet.getCellRangeByPosition(self.column, part.StartRow, self.column, part.EndRow).getDataArray()
                self.rows += [(part.StartRow + index, row[0]) for index, row in enumerate(values) if row[0] != ""]
        if not self.rows:
            raise Refused(texts.say(language, "select"))
        first = self.sheet.getCellRangeByPosition(0, 0, self.last_column, 0).getDataArray()[0]
        self.headings = [value if isinstance(value, str) else "" for value in first]
        # A heading above the numbers is not a number
        above = self.text(self.column, 0)
        self.heading_row = 0 if above and self.rows[0][0] < 2 and not any(sign.isdecimal() for sign in above) else None
        if self.heading_row == self.rows[0][0]:
            self.rows.pop(0)
        if not self.rows:
            raise Refused(texts.say(language, "select"))

    def text(self, column, row):
        return self.sheet.getCellByPosition(column, row).getString()

    def free_column(self):
        """The first column to the right with nothing beside the numbers"""
        rows = [row for row, _ in self.rows] or [0]
        top, bottom = min(rows + ([self.heading_row] if self.heading_row is not None else [])), max(rows)
        for column in range(self.column + 1, self.last_column + 2):
            cells = self.sheet.getCellRangeByPosition(column, top, column, bottom)
            if not cells.queryContentCells(1023).getCount():
                return column
        return self.last_column + 1

    def step(self, title):
        return Step(self.document, title)


class Step:
    """Everything written inside is one step for Undo, and the sheet is drawn once"""

    def __init__(self, document, title):
        self.document, self.title = document, title

    def __enter__(self):
        self.document.getUndoManager().enterUndoContext(self.title)
        self.document.lockControllers()

    def __exit__(self, *_):
        self.document.unlockControllers()
        self.document.getUndoManager().leaveUndoContext()


def like(source, cells):
    """The new cells take the letters of the column they belong to"""
    for name in ("CharFontName", "CharHeight", "CharFontNameComplex", "CharHeightComplex", "CharWeight", "CharWeightComplex"):
        setattr(cells, name, getattr(source, name))


def write_links(document, language, country, message=""):
    """Gives how many links were written, and the cells that hold no usable number: [(row, reason)]"""
    chosen = Selection(document, language)
    unknown = links.unknown_places(message, chosen.headings)
    if unknown:
        raise Refused(texts.say(language, "no_column").replace("%s", unknown[0]))
    target, written, left = chosen.free_column(), 0, []
    with chosen.step(texts.say(language, "links_title")):
        if chosen.heading_row is not None:
            heading = chosen.sheet.getCellByPosition(target, chosen.heading_row)
            heading.setString(texts.say(language, "heading"))
            like(chosen.sheet.getCellByPosition(chosen.column, chosen.heading_row), heading)
        like(chosen.sheet.getCellByPosition(chosen.column, chosen.rows[0][0]),
             chosen.sheet.getCellRangeByPosition(target, chosen.rows[0][0], target, chosen.rows[-1][0]))
        for row, value in chosen.rows:
            cell = chosen.sheet.getCellByPosition(target, row)
            try:
                text = links.fill(message, chosen.headings, lambda column: chosen.text(column, row))
                address = links.chat(value, country, text)
            except phones.Wrong as wrong:
                left.append((row, texts.reason(language, wrong.reason, country)))
                cell.setString(left[-1][1])
                cell.CharColor = RED
                continue
            field = document.createInstance("com.sun.star.text.TextField.URL")
            field.URL, field.Representation = address, texts.say(language, "open")
            cell.setString("")
            cell.insertTextContent(cell.createTextCursor(), field, False)
            written += 1
        chosen.sheet.getColumns().getByIndex(target).OptimalWidth = True
    return written, [(chosen.column, row, why) for row, why in left]


def tidy(document, language, country):
    """Puts every number in its international form, where it stands"""
    chosen = Selection(document, language)
    written, left = 0, []
    with chosen.step(texts.say(language, "tidy_title")):
        for row, value in chosen.rows:
            try:
                number = "+" + phones.read(value, country)[1]
            except phones.Wrong as wrong:
                left.append((chosen.column, row, texts.reason(language, wrong.reason, country)))
                continue
            cell = chosen.sheet.getCellByPosition(chosen.column, row)
            if cell.getString() != number or cell.Type == EMPTY:
                cell.setString(number)
            written += 1
        chosen.sheet.getColumns().getByIndex(chosen.column).OptimalWidth = True
    return written, left


def place(column, row):
    name = ""
    column += 1
    while column:
        column, letter = divmod(column - 1, 26)
        name = chr(65 + letter) + name
    return "%s%d" % (name, row + 1)
