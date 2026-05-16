import logging
import logging.handlers
import os

# --- Определение путей и форматов ---
LOG_DIR = 'logs'
if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

LOG_FORMAT_DETAILED = '%(asctime)s - %(name)s - %(levelname)s - %(module)s.%(funcName)s:%(lineno)d - %(message)s'
LOG_FORMAT_SIMPLE = '%(levelname)s: %(message)s' # Для консоли, например

# --- Создание Форматтеров ---
detailed_formatter = logging.Formatter(LOG_FORMAT_DETAILED, datefmt='%Y-%m-%d %H:%M:%S')
simple_formatter = logging.Formatter(LOG_FORMAT_SIMPLE)

# --- Создание Хэндлеров ---

# 1. Консольный хэндлер (StreamHandler)
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO) # Уровень для консоли
console_handler.setFormatter(simple_formatter)

# 2. Файл с ротацией (RotatingFileHandler)
#    maxBytes: Максимальный размер файла в байтах (1 МБ = 1024*1024 байт)
#    backupCount: Количество сохраняемых резервных копий
rotating_file_handler = logging.handlers.RotatingFileHandler(
    os.path.join(LOG_DIR, 'app.log'), # Путь к файлу
    maxBytes=1024 * 1024,             # 1 MB
    backupCount=5                     # Хранить 5 старых файлов
)
rotating_file_handler.setLevel(logging.INFO) # Уровень для файла
rotating_file_handler.setFormatter(detailed_formatter)

# 3. Файл с ротацией по времени (TimedRotatingFileHandler)
#    when='D' - ротация каждый день
#    interval=1 - каждый день (1 раз)
#    backupCount=7 - хранить 7 дней логов
timed_rotating_file_handler = logging.handlers.TimedRotatingFileHandler(
    os.path.join(LOG_DIR, 'app_timed.log'),
    when='D',       # 'S' - секунда, 'M' - минута, 'H' - час, 'D' - день, 'W0'-'W6' - день недели, 'midnight' - полночь
    interval=1,     # Ротировать каждый 1 период (т.е. каждый день)
    backupCount=7,  # Хранить 7 резервных копий (7 дней)
    encoding='utf-8' # Важно для поддержки кириллицы
)
timed_rotating_file_handler.setLevel(logging.INFO) # Уровень для файла
timed_rotating_file_handler.setFormatter(detailed_formatter)

# Основной логгер приложения
app_logger = logging.getLogger('users') # Используйте уникальное имя, например, название вашего приложения
app_logger.setLevel(logging.INFO) # Устанавливаем базовый уровень логгера

if not app_logger.handlers:
    app_logger.addHandler(console_handler)
    app_logger.addHandler(rotating_file_handler)
    app_logger.addHandler(timed_rotating_file_handler)

auth_logger = logging.getLogger('users.Auth')
auth_logger.setLevel(logging.INFO)
# Можно добавить свои хэндлеры или использовать общие (здесь используем общие)
if not auth_logger.handlers:
    auth_logger.addHandler(console_handler)
    auth_logger.addHandler(rotating_file_handler)
    auth_logger.addHandler(timed_rotating_file_handler)
# Можно наследовать от parents (MyApp), но явное добавление хэндлеров дает больше контроля
# auth_logger.propagate = True # Если нужно, чтобы логи также писались в логгер-родитель

registration_logger = logging.getLogger('users.views')
registration_logger.setLevel(logging.INFO)
if not registration_logger.handlers:
    registration_logger.addHandler(console_handler)
    registration_logger.addHandler(rotating_file_handler)
    registration_logger.addHandler(timed_rotating_file_handler)

friends_logger = logging.getLogger('users.Friends')
friends_logger.setLevel(logging.INFO)
if not friends_logger.handlers:
    friends_logger.addHandler(console_handler)
    friends_logger.addHandler(rotating_file_handler)
    friends_logger.addHandler(timed_rotating_file_handler)

exception_logger = logging.getLogger('users.Exceptions')
exception_logger.setLevel(logging.ERROR) # Обычно логгер для ошибок может иметь более высокий уровень
if not exception_logger.handlers:
    exception_logger.addHandler(console_handler) # Ошибки тоже выводятся в консоль
    # К файлам также добавляем, чтобы все детали были записаны
    exception_logger.addHandler(rotating_file_handler)
    exception_logger.addHandler(timed_rotating_file_handler)

# --- Функция для получения логгера ---
def get_logger(name):
    """Возвращает настроенный логгер."""
    logger = logging.getLogger(name)
    # Если логгер не имеет настроенных хэндлеров, можно добавить импортные
    if not logger.handlers:
        # Проверяем, настроен ли основной логгер, и если да, наследуем
        if logging.getLogger('users').handlers:
             logger.parent = logging.getLogger('users')
             logger.propagate = True # По умолчанию True, но лучше явно указать
        else:
            # Если родительский не настроен, добавляем основные хэндлеры
            # (Этот случай маловероятен, если конфигурация выполняется один раз)
            logger.addHandler(console_handler)
            logger.addHandler(rotating_file_handler)
            logger.addHandler(timed_rotating_file_handler)
            # Также устанавливаем уровень, если он не задан
            if logger.level == logging.NOTSET:
                logger.setLevel(logging.INFO)
    return logger