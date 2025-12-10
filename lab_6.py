import os
import logging

header = '<?xml version="1.0" encoding="utf-8"?>'
root_tag = "data"
item_tag = "item"

def logged(exception_cls, mode="console"):
    def decorator(func):
        def log(*args, **kwargs):
            logger = logging.getLogger("logger")
            logger.setLevel(logging.ERROR)

            if logger.hasHandlers():
                logger.handlers.clear()

            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')

            if mode == "file":
                handler = logging.FileHandler("file.log", encoding='utf-8')
            else:
                handler = logging.StreamHandler()

            handler.setFormatter(formatter)
            logger.addHandler(handler)

            try:
                return func(*args, **kwargs)
            except exception_cls as e:
                logger.error(f"помилка в методі '{func.__name__}': {e}")
                raise e

        return log
    return decorator

class XmlFile:
    def __init__(self, filepath):
        self.filepath = filepath

    @logged(OSError, mode="file")
    def create_file(self):
        with open(self.filepath, 'w', encoding='utf-8') as f:
            f.write(f"{header}\n<{root_tag}>\n</{root_tag}>")

    @logged(OSError, mode="file")
    def read_file(self):
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"файл '{self.filepath}' не знайдено")
        with open(self.filepath, 'r', encoding='utf-8') as f:
            return f.read()

    @logged(OSError, mode="file")
    def write_file(self, content):
        file_format = f"{header}\n<{root_tag}>\n    <{item_tag}>{content}</{item_tag}>\n</{root_tag}>"
        with open(self.filepath, 'w', encoding='utf-8') as f:
            f.write(file_format)

    @logged(OSError, mode="file")
    def append_file(self, content):
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"файл '{self.filepath}' не знайдено")
        current = self.read_file()
        closing_tag = f"</{root_tag}>"
        if closing_tag not in current:
            print("неправильна структура")
            self.write_file(content)
            return
        new_entry = f"    <{item_tag}>{content}</{item_tag}>\n"
        new_text = current.replace(closing_tag, new_entry + closing_tag)
        with open(self.filepath, 'w', encoding='utf-8') as f:
            f.write(new_text)

def negative_number(text):
    try:
        a = float(text)
        if a < 0:
            return True
    except ValueError:
        return False
    return False

def main():
    filename = input("назва файлу: ").strip()
    file = None
    try:
        if not os.path.exists(filename):
            raise FileNotFoundError
        file = XmlFile(filename)
        print(f"відкрито: {filename}")
    except FileNotFoundError:
        print(f"файла '{filename}' не має")
        create = input("створити новий файл? : ").lower()
        if create == 'так':
            try:
                file = XmlFile(filename)
                file.create_file()
            except OSError as e:
                print(f"файл не створено: {e}")
                return
        else:
            return

    while True:
        print ("""
                  1 - показати файл
                  2 - перезаписати у файл
                  3 - дописати у файл
                  0 - вихід 
                  """)

        choice = input("твій вибір: ")

        try:
            if choice == "1":
                content = file.read_file()
                print(f"\n{filename} {content}")

            elif choice == "2":
                text = input("текст для запису: ")
                if negative_number(text):
                    print("неможна записати від'ємне число")
                else:
                    file.write_file(text)

            elif choice == "3":
                text = input("текст для дописування: ")
                if negative_number(text):
                    print("неможна записати від'ємне число")
                else:
                    file.append_file(text)

            elif choice == "0":
                break

            else:
                print("не то вибрав")

        except OSError as e:
            print(f"шось пішло не по плану")


if __name__ == "__main__":
    main()