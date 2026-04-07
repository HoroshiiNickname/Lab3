import os
import shutil
import datetime


def backup_file():

    try:
        source_path = input("Введите путь к исходному файлу: ").strip()

        if not source_path:
            raise ValueError("Путь к файлу не может быть пустым")

        if not os.path.exists(source_path):
            raise FileNotFoundError(f"Файл '{source_path}' не найден")

        if not os.path.isfile(source_path):
            raise ValueError(f"'{source_path}' не является файлом")

        if not os.access(source_path, os.R_OK):
            raise PermissionError(f"Нет прав на чтение файла '{source_path}'")

        dest_folder = input("Введите путь к папке для сохранения копии: ").strip()

        if not dest_folder:
            raise ValueError("Путь к папке не может быть пустым")

        if not os.path.exists(dest_folder):
            print(f"Папка '{dest_folder}' не существует. Создаем...")
            os.makedirs(dest_folder)

        if not os.access(dest_folder, os.W_OK):
            raise PermissionError(f"Нет прав на запись в папку '{dest_folder}'")

        file_name = os.path.basename(source_path)
        name_without_ext, ext = os.path.splitext(file_name)

        current_time = datetime.datetime.now()
        time_str = current_time.strftime("%Y-%m-%d_%H-%M-%S")
        backup_name = f"{name_without_ext}_{time_str}_backup{ext}"

        backup_path = os.path.join(dest_folder, backup_name)

        shutil.copy2(source_path, backup_path)

        print(f"\n✓езервная копия успешно создана!")
        print(f"  Исходный файл: {source_path}")
        print(f"  Файл копии: {backup_path}")
        print(f"  Размер: {os.path.getsize(backup_path)} байт")

    except FileNotFoundError as e:
        print(f"\nОшибка: {e}")
    except PermissionError as e:
        print(f"\nОшибка доступа: {e}")
    except ValueError as e:
        print(f"\nОшибка ввода: {e}")
    except OSError as e:
        print(f"\nСистемная ошибка: {e}")
    except Exception as e:
        print(f"\nНепредвиденная ошибка: {e}")


def file_operations():


    # 1. Создание директории для хранения файлов
    print("\n1. Создание директории...")
    dir_name = "my_files"
    try:
        if not os.path.exists(dir_name):
            os.makedirs(dir_name)
            print(f"   ✓ Директория '{dir_name}' создана")
        else:
            print(f"   Директория '{dir_name}' уже существует")
    except OSError as e:
        print(f"   Ошибка создания директории: {e}")
        return

    # 2. Ввод имени файла
    print("\n2. Ввод имени файла...")
    file_name = input("   Введите имя файла для записи: ").strip()

    if not file_name:
        print("   Имя файла не может быть пустым")
        return

    # Добавляем расширение, если его нет
    if not file_name.endswith('.txt'):
        file_name += '.txt'

    file_path = os.path.join(dir_name, file_name)
    print(f"   Путь к файлу: {file_path}")

    # 3. Проверка наличия файла на диске (перед созданием)
    print("\n3. Проверка наличия файла (до создания)...")
    if os.path.exists(file_path):
        print(f"   Файл '{file_path}' уже существует")
        overwrite = input("   Перезаписать файл? (y/n): ").strip().lower()
        if overwrite != 'y':
            print("   Операция отменена")
            return
    else:
        print(f"   Файл не существует, будет создан новый")

    # 4. Попытка открытия файла для записи
    print("\n4. Попытка открытия файла для записи...")
    try:
        with open(file_path, 'w', encoding='utf-8') as file:
            print("   Введите текст для записи (введите 'END' для завершения):")
            lines = []
            while True:
                line = input("   > ")
                if line == "END":
                    break
                lines.append(line)

            # 8. Сохранение изменений в файл
            file.write('\n'.join(lines))
            print(f"   Данные сохранены в файл '{file_path}'")

    except PermissionError:
        print(f"   Ошибка: Нет прав на запись в файл '{file_path}'")
        return
    except Exception as e:
        print(f"   Ошибка при открытии/записи файла: {e}")
        return

    # 5. Проверка наличия файла на диске (после создания)
    print("\n5. Проверка наличия файла (после создания)...")
    if os.path.exists(file_path):
        print(f"   Файл существует")
        file_size = os.path.getsize(file_path)
        print(f"   Размер файла: {file_size} байт")

        # Чтение и вывод содержимого
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                print(f"   Содержимое файла:\n   {content}")
        except Exception as e:
            print(f"   Ошибка при чтении файла: {e}")
    else:
        print(f"   Файл не найден!")

    # 6. Отслеживание изменений файла
    print("\n6. Отслеживание изменений файла...")

    try:
        # Получаем начальное состояние
        with open(file_path, 'r', encoding='utf-8') as f:
            original_content = f.read()

        print("   Введите новую строку для добавления в файл (или 'skip' для пропуска):")
        new_line = input("   > ")

        if new_line.lower() != 'skip' and new_line:
            # Добавляем новую строку
            with open(file_path, 'a', encoding='utf-8') as file:
                file.write('\n' + new_line)
            print(f"   Строка добавлена в файл")

            # Проверяем изменения
            with open(file_path, 'r', encoding='utf-8') as f:
                new_content = f.read()

            if new_content != original_content:
                print(f"   Обнаружены изменения в файле")
                print(f"   Новое содержимое:\n   {new_content}")
            else:
                print(f"   Изменений не обнаружено")

    except Exception as e:
        print(f"   ✗ Ошибка при отслеживании изменений: {e}")

    # 7. Удаление файла
    print("\n7. Удаление файла...")
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            print(f"    Файл '{file_path}' удален")
        else:
            print(f"   Файл уже удален")
    except Exception as e:
        print(f"    Ошибка при удалении файла: {e}")

    print("\n" + "=" * 50)
    print("✓ Задание 2 выполнено успешно!")


def main():
    """
    Главное меню программы
    """
    while True:
        print("\n" + "=" * 50)
        print("ПРОГРАММА РАБОТЫ С ФАЙЛАМИ")
        print("=" * 50)
        print("1.  Резервное копирование")
        print("2.  Работа с файлами")
        print("3. Выход")
        print("-" * 50)

        choice = input("Выберите задание (1-3): ").strip()

        if choice == '1':
            backup_file()
        elif choice == '2':
            file_operations()
        elif choice == '3':
            print("\nПрограмма завершена. До свидания!")
            break
        else:
            print("\n Неверный выбор. Пожалуйста, введите 1, 2 или 3.")

        input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    main()