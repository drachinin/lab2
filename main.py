import re
from pathlib import Path

ATOM = r"[a-zA-Z0-9!#$%&'*+/=?^_`{|}~-]+"
LABEL = r"[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?"
EMAIL = re.compile(rf"{ATOM}(?:\.{ATOM})*@(?:{LABEL}\.)+[a-zA-Z]{{2,63}}")

# Границы исключают совпадения внутри ошибочного адреса.
EDGE = r"[\w!#$%&'*+/=?^_`{|}~@-]"
SEARCH = re.compile(
    rf"(?<!{EDGE})(?<!\.){EMAIL.pattern}(?![\w@-]|\.[\w.@-])"
)


def valid_email(value):
    return (len(value) <= 254 and 1 <= value.find("@") <= 64
            and EMAIL.fullmatch(value) is not None)


def find_emails(text):
    return [m[0] for m in SEARCH.finditer(text) if valid_email(m[0])]


def read_emails(path):
    with Path(path).open(encoding="utf-8-sig") as file:
        return [email for line in file for email in find_emails(line)]


def main():
    while True:
        print("\n1. Проверить адрес\n2. Найти в тексте\n3. Найти в файле\n0. Выход")
        choice = input("Выбор: ").strip()
        if choice == "0":
            return
        if choice == "1":
            email = input("E-mail: ")
            print("Адрес корректен" if valid_email(email) else "Адрес некорректен")
            continue
        if choice == "2":
            results = find_emails(input("Текст: "))
        elif choice == "3":
            path = input("Путь к файлу: ").strip().strip('"')
            try:
                results = read_emails(path)
            except UnicodeDecodeError:
                print("Нужен файл в кодировке UTF-8")
                continue
            except (OSError, ValueError):
                print("Не удалось открыть файл")
                continue
        else:
            print("Неизвестный пункт меню")
            continue
        print("\n".join(results) or "Адреса не найдены")


if __name__ == "__main__":
    main()
