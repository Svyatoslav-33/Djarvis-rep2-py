# integrations/file_system.py
import logging
import os
import shutil
from typing import List, Dict

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class FileSystem:
    def __init__(self, base_path: str):
        self.base_path = base_path
        self._validate_path()

    def _validate_path(self):
        try:
            if not os.path.exists(self.base_path):
                raise FileNotFoundError(f"Путь {self.base_path} не существует")
            if not os.path.isdir(self.base_path):
                raise NotADirectoryError(f"{self.base_path} не является директорией")
        except (FileNotFoundError, NotADirectoryError) as e:
            logging.error(str(e))
            raise

    def list_files(self) -> List[str]:
        try:
            files = os.listdir(self.base_path)
            return files
        except PermissionError:
            logging.error("Нет прав доступа к директории")
            return []
        except OSError as e:
            logging.error(f"Ошибка при получении списка файлов: {str(e)}")
            return []

    def read_file(self, file_name: str) -> str:
        try:
            file_path = os.path.join(self.base_path, file_name)
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            return content
        except FileNotFoundError:
            logging.error(f"Файл {file_name} не найден")
            return ""
        except PermissionError:
            logging.error(f"Нет прав доступа к файлу {file_name}")
            return ""
        except UnicodeDecodeError:
            logging.error(f"Ошибка декодирования файла {file_name}")
            return ""
        except Exception as e:
            logging.error(f"Неизвестная ошибка при чтении файла {file_name}: {str(e)}")
            return ""

    def write_file(self, file_name: str, content: str) -> bool:
        try:
            file_path = os.path.join(self.base_path, file_name)
            with open(file_path, 'w', encoding='utf-8') as file:
                file.write(content)
            logging.info(f"Файл {file_name} успешно записан")
            return True
        except PermissionError:
            logging.error(f"Нет прав доступа для записи в файл {file_name}")
            return False
        except IOError as e:
            logging.error(f"Ошибка ввода/вывода при записи файла {file_name}: {str(e)}")
            return False
        except Exception as e:
            logging.error(f"Неизвестная ошибка при записи файла {file_name}: {str(e)}")
            return False

    def delete_file(self, file_name: str) -> bool:
        try:
            file_path = os.path.join(self.base_path, file_name)
            os.remove(file_path)
            logging.info(f"Файл {file_name} успешно удален")
            return True
        except FileNotFoundError:
            logging.error(f"Файл {file_name} не найден для удаления")
            return False
        except PermissionError:
            logging.error(f"Нет прав доступа для удаления файла {file_name}")
            return False
        except OSError as e:
            logging.error(f"Ошибка при удалении файла {file_name}: {str(e)}")
            return False

# Пример использования
if __name__ == "__main__":
    fs = FileSystem("/path/to/directory")
    # fs.list_files()
    # fs.read_file("example.txt")
    # fs.write_file("new_file.txt", "Содержимое файла")
    # fs.delete_file("old_file.txt")
