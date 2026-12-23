"""Chat Links for WhatsApp: the functions of Calc and the commands of the menu."""
import unohelper
from com.arabybot.calc import XChatLinks
from com.sun.star.lang import IllegalArgumentException, Locale, XLocalizable, XServiceInfo
from com.sun.star.task import XJobExecutor

from arabybot_chat_links import links, phones, sheet, texts, window

FUNCTIONS = "com.arabybot.calc.ChatLinks"
COMMANDS = "com.arabybot.calc.ChatLinksMenu"


class Functions(unohelper.Base, XChatLinks, XServiceInfo, XLocalizable):
    def __init__(self, context, *_):
        self.context = context
        self.locale = Locale()

    # WAPHONE, WALINK, WAPROBLEM
    def waPhone(self, number, country):
        return self.usable(lambda: "+" + phones.read(number, country)[1])

    def waLink(self, number, country, message):
        if isinstance(message, float) and message == int(message):
            message = int(message)
        return self.usable(lambda: links.chat(number, country, message))

    def waProblem(self, number, country):
        try:
            phones.read(number, country)
        except phones.Wrong as wrong:
            region = phones.region_of(country) if wrong.reason == "not_in_country" else None
            return texts.reason(window.interface_language(self.context), wrong.reason, region)
        return ""

    def usable(self, work):
        try:
            return work()
        except phones.Wrong as wrong:
            raise IllegalArgumentException(wrong.reason, self, 0)

    def setLocale(self, locale):
        self.locale = locale

    def getLocale(self):
        return self.locale

    def getImplementationName(self):
        return FUNCTIONS

    def supportsService(self, name):
        return name in self.getSupportedServiceNames()

    def getSupportedServiceNames(self):
        return ("com.sun.star.sheet.AddIn", FUNCTIONS)


class Commands(unohelper.Base, XJobExecutor, XServiceInfo):
    """service:com.arabybot.calc.ChatLinksMenu?links or ?tidy

    A macro of your own can skip the window: trigger("links:EG:Hello {B}") or trigger("tidy:EG").
    """

    def __init__(self, context, *_):
        self.context = context

    def trigger(self, command):
        desktop = self.context.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", self.context)
        document, frame = desktop.getCurrentComponent(), desktop.getCurrentFrame()
        name, _, given = command.partition(":")
        if name not in ("links", "tidy") or document is None or not hasattr(document, "getSheets"):
            return
        language = window.interface_language(self.context)
        title = texts.say(language, name + "_title")
        try:
            if given:
                region, _, message = given.partition(":")
                region = phones.region_of(region)
            else:
                sheet.Selection(document, language)
                answer = window.ask(self.context, frame, language, name == "links")
                if answer is None:
                    return
                region, message = answer
            if name == "links":
                written, left = sheet.write_links(document, language, region, message)
            else:
                written, left = sheet.tidy(document, language, region)
        except sheet.Refused as refused:
            if not given:
                window.tell(self.context, frame, title, str(refused), texts.say(language, "ok"))
            return
        if not given:
            window.tell(self.context, frame, title, window.summary(language, name + "_done", written, left), texts.say(language, "ok"))

    def getImplementationName(self):
        return COMMANDS

    def supportsService(self, name):
        return name == COMMANDS

    def getSupportedServiceNames(self):
        return (COMMANDS,)


g_ImplementationHelper = unohelper.ImplementationHelper()
g_ImplementationHelper.addImplementation(Functions, FUNCTIONS, ("com.sun.star.sheet.AddIn", FUNCTIONS))
g_ImplementationHelper.addImplementation(Commands, COMMANDS, (COMMANDS,))
