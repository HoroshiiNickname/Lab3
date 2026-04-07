import json
import os
import sys

CONFIG_FILE = "config.json"
DEFAULT_CONFIG = {
    "database": "mydb",
    "host": "localhost",
    "port": 5432,
    "use_ssl": False
}

# ========== ЗАГРУЗКА КОНФИГУРАЦИИ ИЗ ФАЙЛА ==========
def load_config(config_file=None):
    """
    Загружает конфигурацию из файла config.json
    - если файл отсутствует → создаёт с настройками по умолчанию
    - если ошибка JSON → выводит ошибку и использует значения по умолчанию
    - если другая файловая ошибка → обрабатывает и использует значения по умолчанию
    """
    if config_file is None:
        config_file = CONFIG_FILE
    
    if not os.path.exists(config_file):
        print(f" Файл {config_file} не найден. Создаю с настройками по умолчанию.")
        save_config(DEFAULT_CONFIG, config_file)
        return DEFAULT_CONFIG.copy()

    try:
        with open(config_file, "r", encoding="utf-8") as f:
            config = json.load(f)
            print(f" Конфигурация успешно загружена из {config_file}")
            
            # Проверяем, что все ключи из DEFAULT_CONFIG присутствуют
            for key in DEFAULT_CONFIG:
                if key not in config:
                    print(f"В файле отсутствует ключ '{key}', добавляю значение по умолчанию: {DEFAULT_CONFIG[key]}")
                    config[key] = DEFAULT_CONFIG[key]
            
            return config
    except json.JSONDecodeError as e:
        print(f" Ошибка формата JSON в файле {config_file}: {e}")
        print(f"   Использую конфигурацию по умолчанию.")
        return DEFAULT_CONFIG.copy()
    except PermissionError as e:
        print(f" Нет прав доступа к файлу {config_file}: {e}")
        print(f"   Использую конфигурацию по умолчанию.")
        return DEFAULT_CONFIG.copy()
    except Exception as e:
        print(f" Непредвиденная ошибка при чтении файла: {e}")
        print(f"   Использую конфигурацию по умолчанию.")
        return DEFAULT_CONFIG.copy()

def save_config(config, config_file=None):
    """Сохраняет конфигурацию в файл с обработкой ошибок"""
    if config_file is None:
        config_file = CONFIG_FILE
    
    try:
        with open(config_file, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=4, ensure_ascii=False)
        print(f" Конфигурация сохранена в {config_file}")
        return True
    except PermissionError as e:
        print(f" Нет прав для записи в файл {config_file}: {e}")
        return False
    except Exception as e:
        print(f" Ошибка при сохранении: {e}")
        return False

def load_config_from_path(config):
    """Интерактивная загрузка конфигурации из указанного пользователем файла"""
    print("\n" + "=" * 50)
    print("ЗАГРУЗКА КОНФИГУРАЦИИ ИЗ ФАЙЛА")
    print("=" * 50)
    
    file_path = input("Введите путь к файлу конфигурации (Enter для config.json): ").strip()
    if not file_path:
        file_path = CONFIG_FILE
    
    print(f"\nПытаюсь загрузить конфигурацию из: {file_path}")
    new_config = load_config(file_path)
    
    if new_config:
        return new_config
    else:
        print("❌ Не удалось загрузить конфигурацию. Текущая конфигурация не изменена.")
        return config

# ========== ВАЛИДАЦИЯ ПАРАМЕТРОВ ==========
def validate_port(port):
    """Проверяет, что порт — число от 1 до 65535"""
    try:
        port_num = int(port)
        if 1 <= port_num <= 65535:
            return port_num
        else:
            raise ValueError
    except ValueError:
        print(" Ошибка: порт должен быть целым числом от 1 до 65535")
        return None

def validate_use_ssl(value):
    """Проверяет и преобразует значение use_ssl"""
    if isinstance(value, bool):
        return value
    if value.lower() in ["true", "yes", "1", "on"]:
        return True
    elif value.lower() in ["false", "no", "0", "off"]:
        return False
    else:
        print(" Ошибка: use_ssl должно быть true/false (или yes/no, 1/0)")
        return None

def update_config(config, key, value):
    """Обновляет параметр конфигурации с валидацией"""
    if key not in config:
        print(f" Ошибка: ключ '{key}' отсутствует в конфигурации")
        print(f"   Доступные ключи: {', '.join(config.keys())}")
        return False

    old_value = config[key]
    
    if key == "port":
        new_value = validate_port(value)
        if new_value is None:
            return False
    elif key == "use_ssl":
        new_value = validate_use_ssl(str(value))
        if new_value is None:
            return False
    elif key in ["database", "host"]:
        new_value = str(value).strip()
        if not new_value:
            print(f" Ошибка: параметр '{key}' не может быть пустым")
            return False
    else:
        new_value = value

    config[key] = new_value
    print(f" Параметр '{key}' изменён: {old_value} → {new_value}")
    return True

def show_config(config):
    """Красиво выводит текущую конфигурацию"""
    print("\n" + "=" * 50)
    print("ТЕКУЩАЯ КОНФИГУРАЦИЯ")
    print("=" * 50)
    for key, value in config.items():
        print(f"  {key:12} : {value}")
    print("=" * 50 + "\n")

def show_help():
    """Показывает справку по командам"""
    print("\n" + "=" * 60)
    print("ДОСТУПНЫЕ КОМАНДЫ")
    print("=" * 60)
    print("  show     - показать текущую конфигурацию")
    print("  edit     - изменить параметр")
    print("  load     - загрузить конфигурацию из файла")
    print("  save     - сохранить конфигурацию в файл")
    print("  saveas   - сохранить конфигурацию в другой файл")
    print("  reset    - сбросить на настройки по умолчанию")
    print("  help     - показать эту справку")
    print("  exit     - выход")
    print("=" * 60 + "\n")

def save_config_as(config):
    """Сохраняет конфигурацию в указанный пользователем файл"""
    print("\n" + "=" * 50)
    print("СОХРАНЕНИЕ КОНФИГУРАЦИИ В ФАЙЛ")
    print("=" * 50)
    
    file_path = input("Введите путь для сохранения (Enter для config.json): ").strip()
    if not file_path:
        file_path = CONFIG_FILE
    
    if save_config(config, file_path):
        print(f" Конфигурация сохранена в {file_path}")
    else:
        print(" Не удалось сохранить конфигурацию")

def interactive_mode():
    """Интерактивный режим для изменения настроек"""
    config = load_config()
    show_config(config)
    show_help()
    
    while True:
        command = input("\nВведите команду (help - список команд): ").strip().lower()
        
        if command == "exit":
            save_choice = input("Сохранить изменения перед выходом? (y/n): ").strip().lower()
            if save_choice == 'y':
                save_config(config)
            print("До свидания!")
            break
        
        elif command == "show":
            show_config(config)
        
        elif command == "edit":
            print(f"\nДоступные параметры: {', '.join(config.keys())}")
            key = input("Введите имя параметра: ").strip()
            if key in config:
                value = input(f"Введите новое значение для '{key}' (текущее: {config[key]}): ").strip()
                update_config(config, key, value)
            else:
                print(f" Параметр '{key}' не найден")
        
        elif command == "load":
            config = load_config_from_path(config)
            show_config(config)
        
        elif command == "save":
            save_config(config)
        
        elif command == "saveas":
            save_config_as(config)
        
        elif command == "reset":
            confirm = input("Сбросить на настройки по умолчанию? (y/n): ").strip().lower()
            if confirm == 'y':
                config = DEFAULT_CONFIG.copy()
                print(" Конфигурация сброшена на значения по умолчанию")
                show_config(config)
        
        elif command == "help":
            show_help()
        
        else:
            print(f" Неизвестная команда: {command}")
            print("   Введите 'help' для списка доступных команд")

def main():
    if len(sys.argv) == 1 or (len(sys.argv) == 2 and sys.argv[1] == "--interactive"):
        interactive_mode()
        return
    
  
    if len(sys.argv) == 3:
        key, value = sys.argv[1], sys.argv[2]
        config = load_config() 
        show_config(config)
        
        if update_config(config, key, value):
            if save_config(config):
                print("\n Изменения успешно применены и сохранены")
                show_config(config)
    else:
        print(" Неверное количество аргументов")
        print("\nИспользование:")
        print("  Интерактивный режим:    python config_manager.py")
        print("  Интерактивный режим:    python config_manager.py --interactive")
        print("  Командная строка:       python config_manager.py <ключ> <значение>")
        print("\nПримеры:")
        print("  python config_manager.py port 8080")
        print("  python config_manager.py use_ssl true")
        print("  python config_manager.py database test_db")

if __name__ == "__main__":
    main()