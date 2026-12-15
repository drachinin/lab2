import io
import runpy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from main import find_emails, read_emails, valid_email


class EmailTests(unittest.TestCase):
    def check_cases(self, values, expected):
        for value in values:
            with self.subTest(value=value):
                self.assertEqual(valid_email(value), expected)
                self.assertEqual(find_emails(value), [value] if expected else [])

    def test_valid(self):
        self.check_cases(["a@b.ru", "Name.Last+tag@my-site.EXAMPLE.com",
                          "x_2@a1.info", "o'connor@ex.org", "7@123.io"], True)

    def test_local(self):
        self.check_cases(["", "@a.ru", ".x@a.ru", "x.@a.ru", "x..y@a.ru",
                          "x@@a.ru", "яx@a.ru", "a@b@c.ru"], False)

    def test_domain(self):
        self.check_cases(["x@", "x@host", "x@-a.ru", "x@a-.ru", "x@a..ru",
                          "x@a_b.ru", "x@a.1", "x@a.c", "x@a.com.1",
                          "x@a.com_", "x@a.com-"], False)

    def test_boundaries(self):
        self.check_cases(["a" * 64 + "@x.ru", "x@" + "a" * 63 + ".ru",
                          "x@a." + "b" * 63], True)
        self.check_cases(["a" * 65 + "@x.ru", "x@" + "a" * 64 + ".ru",
                          "x@a." + "b" * 64], False)

    def test_total_length(self):
        address = "a" * 64 + "@" + ("b" * 63 + ".") * 2 + "c" * 61
        self.assertEqual(len(address), 254)
        self.check_cases([address], True)
        self.check_cases([address + "c"], False)

    def test_full_string(self):
        for value in [" x@a.ru", "x@a.ru.", "x@a.ru\n", "x y@a.ru"]:
            self.assertFalse(valid_email(value))

    def test_text(self):
        text = "Адреса: <a@b.ru>, (c@d.org); снова a@b.ru."
        self.assertEqual(find_emails(text), ["a@b.ru", "c@d.org", "a@b.ru"])

    def test_file(self):
        self.assertEqual(read_emails("example.txt"), [
            "info@example.org", "sales+pc@shop.example.com",
            "dev_team@lab-9.example.ru"
        ])

    def menu(self, *answers):
        with patch("builtins.input", side_effect=answers), patch(
            "sys.stdout", new_callable=io.StringIO
        ) as output:
            runpy.run_module("main", run_name="__main__")
            return output.getvalue()

    def test_menu(self):
        output = self.menu("9", "1", "a@b.ru", "1", "bad", "2", "нет",
                           "3", '"example.txt"', "0")
        for line in ["Неизвестный пункт меню", "Адрес корректен",
                     "Адрес некорректен", "Адреса не найдены", "info@example.org"]:
            self.assertIn(line, output)

    def test_errors(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.txt"
            path.write_bytes(b"\xff")
            output = self.menu("3", str(path), "3", str(path) + ".missing", "0")
            self.assertIn("UTF-8", output)
            self.assertIn("Не удалось открыть файл", output)
