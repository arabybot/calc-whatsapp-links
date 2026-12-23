"""Every word the extension shows, in English, Arabic and French."""

TEXTS = {
    "ok": ("OK", "حسنًا", "OK"),
    # Why a number cannot be used
    "empty": ("There is no number here.", "لا يوجد رقم هنا.", "Il n'y a pas de numéro ici."),
    "letters": ("This is not a phone number.", "هذا ليس رقم هاتف.", "Ce n'est pas un numéro de téléphone."),
    "several": ("There is more than one number here.", "في الخلية أكثر من رقم.", "Il y a plus d'un numéro ici."),
    "short": ("The number is too short.", "الرقم ناقص.", "Le numéro est trop court."),
    "long": ("The number is too long.", "الرقم أطول من اللازم.", "Le numéro est trop long."),
    "country_missing": ("Write the country, or start the number with +.", "اكتب الدولة، أو ابدأ الرقم بعلامة +.",
                        "Indiquez le pays, ou commencez le numéro par +."),
    "country_unknown": ("There is no such country.", "لا توجد دولة بهذا الاسم.", "Ce pays n'existe pas."),
    "code_unknown": ("No country has this code.", "لا توجد دولة بهذا الكود.", "Aucun pays n'a cet indicatif."),
    "not_a_number": ("The country has no number like this one. Is a digit missing?", "لا يوجد رقم بهذا الشكل في الدولة. هل سقط منه رقم؟",
                     "Aucun numéro de ce pays n'a cette forme. Manque-t-il un chiffre ?"),
    "not_in_country": ("{country} has no number like this one. Is a digit missing?", "لا يوجد رقم بهذا الشكل في {country}. هل سقط منه رقم؟",
                       "{country} : aucun numéro n'a cette forme. Manque-t-il un chiffre ?"),
    # The two windows
    "links_title": ("Write WhatsApp links", "كتابة روابط واتساب", "Écrire des liens WhatsApp"),
    "tidy_title": ("Tidy phone numbers", "ضبط أرقام الهواتف", "Mettre les numéros en ordre"),
    "country": ("Country of the numbers that do not start with +", "دولة الأرقام التي لا تبدأ بعلامة +",
                "Pays des numéros qui ne commencent pas par +"),
    "message": ("Message, ready to send in the chat (it may stay empty)", "الرسالة التي تنتظر في المحادثة (يمكن تركها فارغة)",
                "Message prêt à envoyer dans la conversation (facultatif)"),
    "places": ("{B} writes what column B holds in the same row. The heading of a column works too: {%s}.",
               "{B} تكتب ما في العمود B من الصف نفسه، ويمكن كتابة عنوان العمود: {%s}.",
               "{B} écrit ce que contient la colonne B sur la même ligne. Le titre d'une colonne convient aussi : {%s}."),
    "example": ("Name", "الاسم", "Nom"),
    "tidy_help": ("The selected numbers are replaced by their international form, such as +201001234567. Numbers that cannot be read stay as they are.",
                  "تتحول الأرقام المحددة إلى الصيغة الدولية مثل ‎+201001234567، ويبقى الرقم غير المفهوم كما هو.",
                  "Les numéros sélectionnés prennent leur forme internationale, comme +201001234567. Ceux qui ne se lisent pas restent tels quels."),
    "write": ("Write", "كتابة", "Écrire"),
    "tidy": ("Tidy", "ضبط", "Mettre en ordre"),
    "cancel": ("Cancel", "إلغاء", "Annuler"),
    # What is written in the sheet
    "open": ("Open chat", "فتح المحادثة", "Ouvrir la conversation"),
    "heading": ("WhatsApp", "واتساب", "WhatsApp"),
    # After the work
    "select": ("Select the cells that hold the phone numbers first.", "حدد أولًا الخلايا التي فيها أرقام الهواتف.",
               "Sélectionnez d'abord les cellules qui contiennent les numéros."),
    "protected": ("This sheet is protected.", "هذه الورقة محمية من التعديل.", "Cette feuille est protégée."),
    "no_column": ("There is no column called {%s}.", "لا يوجد عمود بالاسم {%s}.", "Aucune colonne ne s'appelle {%s}."),
    "links_done": ("Links written: %d.", "الروابط المكتوبة: %d.", "Liens écrits : %d."),
    "tidy_done": ("Numbers in order: %d.", "الأرقام المضبوطة: %d.", "Numéros en ordre : %d."),
    "left": ("Numbers that could not be read: %d", "أرقام لم تُقرأ: %d", "Numéros illisibles : %d"),
}
LANGUAGES = ("en", "ar", "fr")


def say(language, key, **words):
    text = TEXTS[key][LANGUAGES.index(language) if language in LANGUAGES else 0]
    for name, word in words.items():
        text = text.replace("{" + name + "}", word)
    return text


def reason(language, wrong, region=None):
    from .phones import REGIONS
    names = REGIONS[region]["names"] if region else ("", "", "")
    return say(language, wrong, country=names[LANGUAGES.index(language) if language in LANGUAGES else 0])
