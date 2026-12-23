import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "extension", "pythonpath"))
from arabybot_chat_links import links, phones, texts  # noqa: E402


class Links(unittest.TestCase):
    def test_a_link(self):
        self.assertEqual(links.chat("0100 123 4567", "EG"), "https://wa.me/201001234567")
        self.assertEqual(links.chat("0100 123 4567", "EG", " Hi & bye?\n50% "), "https://wa.me/201001234567?text=Hi%20%26%20bye%3F%0A50%25")
        self.assertEqual(links.chat("+966501234567", None, "أهلًا"), "https://wa.me/966501234567?text=%D8%A3%D9%87%D9%84%D9%8B%D8%A7")

    def test_the_cells_of_the_row_go_in_the_message(self):
        headings, row = ["Phone", "Name", "الطلب"], ["0100", " Mona ", "#12"]
        fill = lambda text: links.fill(text, headings, row.__getitem__)  # noqa: E731
        self.assertEqual(fill("Hello {name}, order {الطلب} ({C}) left."), "Hello Mona, order #12 (#12) left.")
        self.assertEqual(links.unknown_places("{B} {Name} {City}", headings), ["City"])
        self.assertEqual(links.column("AA", []), 26)
        self.assertEqual(fill("no places"), "no places")

    def test_every_text_is_in_three_languages(self):
        for key, row in texts.TEXTS.items():
            self.assertEqual(len(row), 3, key)
            for sign in ("%d", "%s", "{country}"):
                self.assertEqual(len({text.count(sign) for text in row}), 1, (key, sign))
        source = open(phones.__file__, encoding="utf-8").read()
        for part in source.split('Wrong("')[1:]:
            self.assertIn(part.split('"')[0], texts.TEXTS)
        self.assertEqual(texts.reason("ar", "not_in_country", "EG"), "لا يوجد رقم بهذا الشكل في مصر. هل سقط منه رقم؟")


if __name__ == "__main__":
    unittest.main()
