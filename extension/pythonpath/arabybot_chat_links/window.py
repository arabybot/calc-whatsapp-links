"""The two small windows, and the word after the work."""
import json
import os

import uno

from . import phones, sheet, texts

ARAB = ("EG", "SA", "AE", "KW", "QA", "BH", "OM", "JO", "LB", "PS", "SY", "IQ", "YE", "SD", "LY", "TN", "DZ", "MA", "MR", "SO", "DJ", "KM")


def setting(context, path, name):
    provider = context.ServiceManager.createInstanceWithContext("com.sun.star.configuration.ConfigurationProvider", context)
    node = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
    node.Name, node.Value = "nodepath", path
    return provider.createInstanceWithArguments("com.sun.star.configuration.ConfigurationAccess", (node,)).getPropertyValue(name)


def interface_language(context):
    return (setting(context, "/org.openoffice.Setup/L10N", "ooLocale") or "en")[:2]


def usual_country(context):
    """ar-EG -> EG, from the settings of LibreOffice or of the computer"""
    for name in ("ooSetupSystemLocale", "ooLocale"):
        parts = (setting(context, "/org.openoffice.Setup/L10N", name) or "").split("-")
        if parts[-1] in phones.REGIONS:
            return parts[-1]
    variable = (os.environ.get("LANG") or "").split(".")[0].split("_")[-1]
    return variable if variable in phones.REGIONS else "EG"


class Memory:
    """The last country and message, in the user's own profile"""

    def __init__(self, context):
        paths = context.ServiceManager.createInstanceWithContext("com.sun.star.util.PathSubstitution", context)
        self.path = os.path.join(uno.fileUrlToSystemPath(paths.substituteVariables("$(user)", True)), "chat-links-for-whatsapp.json")

    def read(self):
        try:
            with open(self.path, encoding="utf-8") as source:
                kept = json.load(source)
            return kept if isinstance(kept, dict) else {}
        except (OSError, ValueError):
            return {}

    def write(self, **values):
        try:
            with open(self.path, "w", encoding="utf-8") as target:
                json.dump(values, target, ensure_ascii=False)
        except OSError:
            pass


def countries(language):
    """[(region, name with its code)], the Arab countries first"""
    index = texts.LANGUAGES.index(language) if language in texts.LANGUAGES else 0
    rows = [(region, "%s  \u200e+%s" % (rules["names"][index], rules["code"])) for region, rules in phones.REGIONS.items()]
    rest = sorted((row for row in rows if row[0] not in ARAB), key=lambda row: row[1].casefold())
    return [next(row for row in rows if row[0] == region) for region in ARAB] + rest


def centre(frame, dialog):
    outside, inside = frame.getContainerWindow().getPosSize(), dialog.getPosSize()
    dialog.setPosSize(max(0, (outside.Width - inside.Width) // 2), max(0, (outside.Height - inside.Height) // 3), 0, 0, 3)


def ask(context, frame, language, with_message):
    """Gives (region, message), or None when the user cancels"""
    say = lambda key: texts.say(language, key)  # noqa: E731
    create = context.ServiceManager.createInstanceWithContext
    kept, choices = Memory(context).read(), countries(language)
    region = kept.get("country") if kept.get("country") in phones.REGIONS else usual_country(context)
    model = create("com.sun.star.awt.UnoControlDialogModel", context)
    model.Title = say("links_title" if with_message else "tidy_title")
    model.Width, model.Height = 230, 176 if with_message else 92

    def add(kind, name, x, y, width, height, **values):
        control = model.createInstance("com.sun.star.awt.UnoControl%sModel" % kind)
        control.PositionX, control.PositionY, control.Width, control.Height = x, y, width, height
        for key, value in values.items():
            setattr(control, key, value)
        model.insertByName(name, control)
        return control

    add("FixedText", "country_label", 10, 9, 210, 10, Label=say("country"))
    listed = add("ListBox", "country", 10, 20, 210, 14, Dropdown=True, LineCount=14, StringItemList=tuple(name for _, name in choices))
    listed.SelectedItems = ([code for code, _ in choices].index(region),)
    if with_message:
        add("FixedText", "message_label", 10, 43, 210, 10, Label=say("message"))
        add("Edit", "message", 10, 54, 210, 62, MultiLine=True, VScroll=True, Text=str(kept.get("message") or ""))
        add("FixedText", "help", 10, 120, 210, 22, MultiLine=True, NoLabel=True, Label=say("places").replace("%s", say("example")))
    else:
        add("FixedText", "help", 10, 40, 210, 30, MultiLine=True, NoLabel=True, Label=say("tidy_help"))
    bottom = model.Height - 22
    add("Button", "cancel", 108, bottom, 52, 14, Label=say("cancel"), PushButtonType=2)
    add("Button", "go", 168, bottom, 52, 14, Label=say("write" if with_message else "tidy"), PushButtonType=1, DefaultButton=True)

    dialog = create("com.sun.star.awt.UnoControlDialog", context)
    dialog.setModel(model)
    dialog.createPeer(create("com.sun.star.awt.Toolkit", context), frame.getContainerWindow())
    centre(frame, dialog)
    try:
        if not dialog.execute():
            return None
        region = choices[dialog.getControl("country").getSelectedItemPos()][0]
        message = dialog.getControl("message").getText() if with_message else str(kept.get("message") or "")
    finally:
        dialog.dispose()
    Memory(context).write(country=region, message=message)
    return region, message


def tell(context, frame, title, text, close):
    """A window of our own: the message box of LibreOffice puts the signs of an Arabic line on the wrong side"""
    create = context.ServiceManager.createInstanceWithContext
    lines = sum(1 + len(line) // 58 for line in text.split("\n"))
    model = create("com.sun.star.awt.UnoControlDialogModel", context)
    model.Title, model.Width, model.Height = title, 230, 10 * lines + 46
    label = model.createInstance("com.sun.star.awt.UnoControlFixedTextModel")
    label.PositionX, label.PositionY, label.Width, label.Height = 10, 10, 210, 10 * lines + 4
    label.MultiLine, label.NoLabel, label.Label = True, True, text
    model.insertByName("text", label)
    button = model.createInstance("com.sun.star.awt.UnoControlButtonModel")
    button.PositionX, button.PositionY, button.Width, button.Height = 168, model.Height - 22, 52, 14
    button.PushButtonType, button.DefaultButton, button.Label = 1, True, close
    model.insertByName("close", button)
    dialog = create("com.sun.star.awt.UnoControlDialog", context)
    dialog.setModel(model)
    dialog.createPeer(create("com.sun.star.awt.Toolkit", context), frame.getContainerWindow())
    centre(frame, dialog)
    try:
        dialog.execute()
    finally:
        dialog.dispose()


def summary(language, done, written, left):
    lines = [texts.say(language, done) % written]
    if left:
        lines += ["", texts.say(language, "left") % len(left)]
        lines += ["%s: %s" % (sheet.place(column, row), why) for column, row, why in left[:8]]
        if len(left) > 8:
            lines.append("…")
    return "\n".join(lines)
