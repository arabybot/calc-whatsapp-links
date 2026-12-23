# Chat Links for WhatsApp

An extension for LibreOffice Calc. It turns a column of phone numbers into links that open a WhatsApp chat, and puts each customer's own message in the chat, ready to send.

![A sheet of customers with a link in every row](docs/links-en.png)

Made by [ArabyBot](https://arabybot.com/?lang=en), a customer messaging platform for WhatsApp, Instagram and Messenger. The extension works on its own: it needs no account, sends nothing by itself and never connects to the internet.

## Install

Download `chat-links-for-whatsapp.oxt` from the [latest release](https://github.com/arabybot/calc-whatsapp-links/releases/latest) and open it: LibreOffice asks and installs it. Then restart LibreOffice. It needs version 7.0 or later, on Windows, macOS or Linux. On Debian and Ubuntu, install the package `python3-uno` too.

## Write a link beside every number

1. Select the cells that hold the phone numbers, or the whole column.
2. Choose **Tools ▸ Add-Ons ▸ WhatsApp links ▸ Write chat links beside the numbers**.
3. Pick the country of the numbers that do not start with `+`, and write the message.

![The window with the country and the message](docs/window-en.png)

`{B}` in the message writes what column B holds in the same row, and so does the heading of a column: *Hello {Name}, your order {Order} is on its way.* The links go in the first free column. A number that cannot be opened gets the reason instead of a link, so you can fix it. Undo takes everything back in one step, and the links stay when you save the sheet for Excel.

Press Ctrl and click a link to open the chat. You read the message and press send yourself.

**Tidy the selected numbers**, in the same menu, puts the numbers themselves in their international form: `0100 123 4567` becomes `+201001234567`.

## Functions

| Function | Gives |
| --- | --- |
| `=WAPHONE(A2; "EG")` | `+201001234567` |
| `=WALINK(A2; "EG"; "Hello " & B2)` | `https://wa.me/201001234567?text=Hello%20Mona` |
| `=WAPROBLEM(A2; "EG")` | What is wrong with the number; empty when it is fine |

The country can be its two letters (`"EG"`), its calling code (`20`) or its name in English, Arabic or French (`"مصر"`). Leave it out when the numbers start with `+` or `00`.

## The numbers it reads

- Numbers of every country, as people write them there: `0100 123 4567`, `(0155) 123-4567`, `+20 (0)100 123 4567`, `00971 50 123 4567`, `٠١٢٢٣٤٥٦٧٨٩`.
- Numbers that Calc took for an amount and cut the first 0 from: `1001234567`.
- Numbers copied from a chat or a page, with the invisible marks around them, and `wa.me` links.

The rules come from Google's [libphonenumber](https://github.com/google/libphonenumber), and the tests compare the answers with it for every country. A number that exists is not always on WhatsApp: only WhatsApp knows that, when you open the chat.

## Without LibreOffice

The same links can be written with a formula in Google Sheets and in Excel on Windows, or by pasting the list in a page: [a WhatsApp message with each customer's name](https://arabybot.com/tools/whatsapp-bulk-message-personalizer?lang=en). For one number there is the [WhatsApp link generator](https://arabybot.com/tools/whatsapp-link-generator?lang=en).

## From a macro

```python
menu = ctx.ServiceManager.createInstanceWithContext("com.arabybot.calc.ChatLinksMenu", ctx)
menu.trigger("links:EG:Hello {Name}")   # or "tidy:EG"
```

## العربية

إضافة لبرنامج LibreOffice Calc تحوّل عمود أرقام الهواتف إلى روابط تفتح محادثة واتساب، ومع كل رابط رسالة تحمل اسم العميل ورقم طلبه. حدد الأرقام، ثم اختر **أدوات ◂ وظائف إضافية ◂ روابط واتساب**، ثم الدولة والرسالة. تقرأ الإضافة الأرقام كما تُكتب في كل دولة، بالأرقام العربية أيضًا، وتوضح سبب المشكلة بجوار الرقم الخاطئ. لا ترسل شيئًا من تلقاء نفسها ولا تتصل بالإنترنت.

![كتابة رسالة لكل عميل](docs/window-ar.png)

## Français

Une extension pour LibreOffice Calc qui transforme une colonne de numéros en liens ouvrant une conversation WhatsApp, chacun avec le message du client. Sélectionnez les numéros, puis **Outils ▸ Add-ons ▸ Liens WhatsApp**. Elle n'envoie rien d'elle-même et ne se connecte pas à internet.

## Build and test

```sh
python3 tools/build.py                                   # needs libreoffice-dev
python3 -m unittest discover tests                       # the numbers and the messages
python3 tests/office.py dist/chat-links-for-whatsapp.oxt # inside a real LibreOffice
```

This extension was written with the help of an AI assistant and tested in LibreOffice on Linux and Windows. MIT licence; `regions.json` comes from libphonenumber (Apache License 2.0). WhatsApp is a trademark of Meta, which has no part in this extension.
