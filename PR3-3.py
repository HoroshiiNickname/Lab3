import re
import os
from collections import defaultdict
from datetime import datetime

# ========== НАСТРОЙКИ ==========
REPORT_FILE = "log_analysis_report.txt"

# Регулярное выражение для парсинга логов Apache
LOG_PATTERN = re.compile(
    r'(?P<ip>\d+\.\d+\.\d+\.\d+) - - \[(?P<date>[^\]]+)\] "(?P<method>[A-Z]+) (?P<url>[^ ]+) HTTP/\d\.\d" (?P<status>\d{3}) (?P<size>\d+|-)'
)

# ========== ФУНКЦИИ ДЛЯ РАБОТЫ С ФАЙЛАМИ ==========
def get_log_file_path():
    """
    Запрашивает у пользователя путь к файлу логов
    Возвращает путь к файлу или None, если пользователь решил выйти
    """
    print("\n" + "=" * 60)
    print("АНАЛИЗАТОР ЛОГОВ ВЕБ-СЕРВЕРА")
    print("=" * 60)
    
    while True:
        print("\nВыберите способ указать файл логов:")
        print("  1 - Ввести путь вручную")
        print("  2 - Использовать текущую папку (access.log)")
        print("  3 - Поиск файла .log в текущей папке")
        print("  0 - Выход")
        
        choice = input("\nВаш выбор (0-3): ").strip()
        
        if choice == "0":
            print("До свидания!")
            return None
        
        elif choice == "1":
            file_path = input("\nВведите полный путь к файлу логов: ").strip()
            file_path = file_path.strip('"').strip("'")
            
            if os.path.exists(file_path):
                if os.path.isfile(file_path):
                    print(f" Файл найден: {file_path}")
                    return file_path
                else:
                    print(f" Указанный путь не является файлом: {file_path}")
            else:
                print(f" Файл не найден: {file_path}")
                retry = input("Попробовать снова? (y/n): ").strip().lower()
                if retry != 'y':
                    continue
        
        elif choice == "2":
            file_path = "access.log"
            if os.path.exists(file_path):
                print(f" Файл найден: {os.path.abspath(file_path)}")
                return file_path
            else:
                print(f" Файл access.log не найден в текущей папке: {os.getcwd()}")
                create_choice = input("Создать тестовый файл access.log? (y/n): ").strip().lower()
                if create_choice == 'y':
                    generate_test_logs(file_path)
                    return file_path
        
        elif choice == "3":
            # Поиск всех .log файлов
            log_files = find_log_files()
            if not log_files:
                print(" Файлы .log не найдены в текущей папке")
                continue
            
            print("\nНайденные файлы .log:")
            for i, file in enumerate(log_files, 1):
                size_kb = os.path.getsize(file) / 1024
                print(f"  {i}. {file} ({size_kb:.1f} KB)")
            
            print(f"  {len(log_files) + 1}. Ввести путь вручную")
            print(f"  {len(log_files) + 2}. Назад")
            
            file_choice = input(f"\nВыберите файл (1-{len(log_files) + 2}): ").strip()
            
            if file_choice.isdigit():
                idx = int(file_choice)
                if 1 <= idx <= len(log_files):
                    return log_files[idx - 1]
                elif idx == len(log_files) + 1:
                    continue 
                elif idx == len(log_files) + 2:
                    continue
        else:
            print(" Неверный выбор. Пожалуйста, выберите 0, 1, 2 или 3")

def find_log_files():
    """Находит все файлы с расширением .log в текущей директории"""
    log_files = []
    for file in os.listdir('.'):
        if file.endswith('.log') and os.path.isfile(file):
            log_files.append(file)
    return sorted(log_files)

def generate_test_logs(filename="access.log", num_lines=50):
    """Генерирует тестовый файл логов, если он не существует"""
    print(f"\n🔧 Генерация тестового файла {filename}...")
    
    ip_addresses = [
        "127.0.0.1", "192.168.1.100", "10.0.0.5", "8.8.8.8",
        "185.23.45.67", "172.16.0.2"
    ]
    
    methods = ["GET", "POST", "PUT", "DELETE"]
    
    urls = [
        "/index.html", "/about.html", "/contact", "/api/users",
        "/images/logo.png", "/products", "/admin", "/login",
        "/css/style.css", "/js/script.js"
    ]
    
    status_codes = [200, 201, 204, 301, 302, 400, 401, 403, 404, 500]
    
    import random
    base_date = datetime(2023, 10, 10, 13, 55, 36)
    
    with open(filename, "w", encoding="utf-8") as f:
        for i in range(num_lines):
            ip = random.choice(ip_addresses)
            method = random.choice(methods)
            url = random.choice(urls)
            status = random.choice(status_codes)
            size = random.randint(100, 50000) if status < 400 else random.randint(0, 1000)
            
            date = base_date + timedelta(seconds=i*random.randint(10, 60))
            date_str = date.strftime("%d/%b/%Y:%H:%M:%S +0000")
            
            log_line = f'{ip} - - [{date_str}] "{method} {url} HTTP/1.1" {status} {size}\n'
            f.write(log_line)
    
    print(f" Сгенерировано {num_lines} строк в файл {filename}")
    return filename

# ========== ПАРСИНГ ЛОГОВ ==========
def parse_log_line(line):
    """Парсит одну строку лога, возвращает словарь с данными"""
    match = LOG_PATTERN.match(line.strip())
    if match:
        data = match.groupdict()
        data['size'] = 0 if data['size'] == '-' else int(data['size'])
        data['status'] = int(data['status'])
        return data
    return None

def analyze_logs(filepath):
    """
    Анализирует файл логов и возвращает статистику
    """
    ip_count = defaultdict(int)
    status_count = defaultdict(int)
    method_count = defaultdict(int)
    url_count = defaultdict(int)
    total_bytes = 0
    unique_urls = set()
    error_lines = []
    parsed_lines = 0

    print(f"\n📖 Чтение файла: {filepath}")
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                if line.strip(): 
                    parsed = parse_log_line(line)
                    if parsed:
                        parsed_lines += 1
                        ip_count[parsed['ip']] += 1
                        status_count[parsed['status']] += 1
                        method_count[parsed['method']] += 1
                        url_count[parsed['url']] += 1
                        total_bytes += parsed['size']
                        unique_urls.add(parsed['url'])
                    else:
                        error_lines.append((line_num, line.strip()[:100]))
        
        print(f" Обработано строк: {parsed_lines}")
        if error_lines:
            print(f" Некорректных строк: {len(error_lines)}")
        
        return {
            "ip_count": ip_count,
            "status_count": status_count,
            "method_count": method_count,
            "url_count": url_count,
            "total_bytes": total_bytes,
            "unique_urls_count": len(unique_urls),
            "total_requests": parsed_lines,
            "error_lines": error_lines,
            "file_name": filepath
        }
    except FileNotFoundError:
        print(f" Файл {filepath} не найден.")
        return None
    except PermissionError:
        print(f" Нет прав доступа к файлу {filepath}")
        return None
    except Exception as e:
        print(f" Ошибка при чтении файла: {e}")
        return None

# ========== ВЫВОД СТАТИСТИКИ ==========
def print_stats(stats):
    """Выводит статистику в консоль"""
    if not stats:
        return
    
    print("\n" + "=" * 60)
    print("СТАТИСТИКА ЛОГОВ ВЕБ-СЕРВЕРА")
    print("=" * 60)
    print(f"Файл: {stats['file_name']}")
    print(f"Дата анализа: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)
    
    print("\nСАМЫЕ ПОПУЛЯРНЫЕ IP:")
    print("-" * 40)
    sorted_ips = sorted(stats["ip_count"].items(), key=lambda x: x[1], reverse=True)
    for ip, count in sorted_ips[:5]:
        bar_length = min(count, 40)
        bar = "█" * bar_length
        print(f"  {ip:20} → {count:4} {bar}")
    if len(sorted_ips) > 5:
        print(f"  ... и ещё {len(sorted_ips) - 5} IP-адресов")
    
    print("\nЗАПРОСЫ ПО КОДУ ОТВЕТА:")
    print("-" * 40)
    for status in sorted(stats["status_count"].keys()):
        count = stats["status_count"][status]
        bar_length = min(count, 40)
        bar = "█" * bar_length
        print(f"  {status}: {count:4} {bar}")
    print("\n ЗАПРОСЫ ПО МЕТОДАМ:")
    print("-" * 40)
    for method in sorted(stats["method_count"].keys()):
        count = stats["method_count"][method]
        print(f"  {method:6} → {count} запросов")
    
    print("\nПОПУЛЯРНЫЕ URL: ")
    print("-" * 40)
    sorted_urls = sorted(stats["url_count"].items(), key=lambda x: x[1], reverse=True)
    for url, count in sorted_urls[:5]:
        print(f"  {url:30} → {count} раз")
    
    print("\n ОБЩАЯ СТАТИСТИКА:")
    print("-" * 40)
    print(f"  Всего запросов:      {stats['total_requests']}")
    print(f"  Уникальных IP:       {len(stats['ip_count'])}")
    print(f"  Уникальных URL:      {stats['unique_urls_count']}")
    print(f"  Передано данных:     {stats['total_bytes']:,} байт")
    print(f"  Передано данных:     {stats['total_bytes']/1024:.2f} KB")
    print(f"  Передано данных:     {stats['total_bytes']/1024/1024:.2f} MB")
    
    # Ошибки в логах
    if stats["error_lines"]:
        print(f"\n НЕКОРРЕКТНЫЕ СТРОКИ (первые 5):")
        print("-" * 40)
        for line_num, line in stats["error_lines"][:5]:
            print(f"  Строка {line_num}: {line[:70]}...")
        if len(stats["error_lines"]) > 5:
            print(f"  ... и ещё {len(stats['error_lines']) - 5} ошибок")

def generate_report(stats):
    """Создаёт отчёт в файле log_analysis_report.txt"""
    if not stats:
        return
    
    with open(REPORT_FILE, 'w', encoding='utf-8') as f:
        f.write("=" * 70 + "\n")
        f.write("ОТЧЁТ АНАЛИЗА ЛОГОВ ВЕБ-СЕРВЕРА\n")
        f.write("=" * 70 + "\n")
        f.write(f"Файл логов: {stats['file_name']}\n")
        f.write(f"Дата отчёта: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("=" * 70 + "\n\n")
        
        f.write("1. ЗАПРОСЫ ПО IP-АДРЕСАМ:\n")
        f.write("-" * 40 + "\n")
        for ip, count in sorted(stats["ip_count"].items(), key=lambda x: x[1], reverse=True):
            f.write(f"  {ip:20} → {count} запросов\n")
        
        f.write("\n2. ЗАПРОСЫ ПО КОДУ ОТВЕТА:\n")
        f.write("-" * 40 + "\n")
        for status, count in sorted(stats["status_count"].items()):
            f.write(f"  {status}: {count} запросов\n")
        
        f.write("\n3. ЗАПРОСЫ ПО HTTP-МЕТОДАМ:\n")
        f.write("-" * 40 + "\n")
        for method, count in sorted(stats["method_count"].items()):
            f.write(f"  {method}: {count} запросов\n")
        
        f.write("\n4. ПОПУЛЯРНЫЕ URL:\n")
        f.write("-" * 40 + "\n")
        for url, count in sorted(stats["url_count"].items(), key=lambda x: x[1], reverse=True)[:10]:
            f.write(f"  {url}: {count} раз\n")
        
        f.write("\n5. ОБЩАЯ СТАТИСТИКА:\n")
        f.write("-" * 40 + "\n")
        f.write(f"  Всего запросов:      {stats['total_requests']}\n")
        f.write(f"  Уникальных IP:       {len(stats['ip_count'])}\n")
        f.write(f"  Уникальных URL:      {stats['unique_urls_count']}\n")
        f.write(f"  Объём переданных данных: {stats['total_bytes']} байт ({stats['total_bytes']/1024:.2f} KB)\n")
        
        # 6. Некорректные строки
        if stats["error_lines"]:
            f.write("\n6. НЕКОРРЕКТНЫЕ СТРОКИ:\n")
            f.write("-" * 40 + "\n")
            for line_num, line in stats["error_lines"]:
                f.write(f"  Строка {line_num}: {line}\n")
    
    print(f"\n Отчёт сохранён в файл: {REPORT_FILE}")

def main():
    """Основная функция программы"""
    import random
    from datetime import timedelta
    
    log_file = get_log_file_path()
    if not log_file:
        return
    
    stats = analyze_logs(log_file)
    
    if stats:
        print_stats(stats)
        
        generate_report(stats)

        another = input("\n\nПроанализировать другой файл? (y/n): ").strip().lower()
        if another == 'y':
            main()  
        else:
            print("\n Программа завершена. До свидания!")
    else:
        retry = input("\nПопробовать проанализировать другой файл? (y/n): ").strip().lower()
        if retry == 'y':
            main()

if __name__ == "__main__":
    main()