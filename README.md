# Data Masking Core

Профессиональная библиотека для обезличивания персональных данных с поддержкой генерации правдоподобных синтетических данных и обратимости.

## Особенности

- 🔒 **Множественные стратегии** маскирования для разных типов данных
- 🔄 **Обратимое шифрование** с использованием Fernet
- 🎯 **Генерация синтетических данных** - правдоподобные замены вместо маскировки
- 🚀 **Детерминированная генерация** - одинаковый вход всегда даёт одинаковый выход
- 📊 **Поддержка основных типов ПДн**: ФИО, телефон, email
- 🔐 **Соответствие 152-ФЗ** и требованиям безопасности

## Установка

```bash
pip install -e .
```

## Быстрый старт

### Маскирование телефона

```python
from data_masking_core import PhoneNumberMasker, PhoneMaskingStrategy

# Простое маскирование
masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.FIRST_LAST)
masked = masker.mask("+79123456789")  # "+791******89"

# Генерация синтетического номера
synthetic_masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.SYNTHETIC)
synthetic = synthetic_masker.mask("+79123456789")  # "+79987654321"
```

### Маскирование email

```python
from data_masking_core import EmailMasker, EmailMaskingStrategy
from cryptography.fernet import Fernet

# Обратимое шифрование
key = Fernet.generate_key()
masker = EmailMasker(strategy=EmailMaskingStrategy.REVERSIBLE, key=key)
masked = masker.mask("user@example.com")
original = masker.unmask(masked)  # Восстановление

# Генерация синтетического email
synthetic_masker = EmailMasker(strategy=EmailMaskingStrategy.SYNTHETIC)
synthetic = synthetic_masker.mask("ivanov@company.com")  # "petrov@zebra.ru"
```

### Маскирование ФИО

```python
from data_masking_core import NameMasker, NameMaskingStrategy

# Генерация синтетического ФИО
masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
masked = masker.mask("Иванов Иван Иванович")  # "Петров Петр Петрович"
original = masker.unmask(masked)  # Восстановление через маппинг

# Только инициалы
initials_masker = NameMasker(strategy=NameMaskingStrategy.INITIALS_ONLY)
initials = initials_masker.mask("Иванов Иван Иванович")  # "Иванов И.И."
```

## Структура проекта

```
data_masking_service/
├── data_masking_core/          # Основная библиотека
│   ├── masking/                # Модули маскирования
│   │   ├── phone.py           # Маскирование телефонов
│   │   ├── email.py           # Маскирование email
│   │   ├── name.py            # Маскирование ФИО
│   │   └── strategies.py      # Стратегии маскирования
│   ├── generation/            # Генерация синтетических данных
│   │   ├── base_generator.py  # Базовый класс генератора
│   │   ├── name_generator.py  # Генератор ФИО
│   │   ├── phone_generator.py # Генератор телефонов
│   │   └── email_generator.py # Генератор email
│   ├── integrations/          # Интеграции с фреймворками
│   │   └── sqlalchemy/       # SQLAlchemy proxy
│   └── utils/                 # Утилиты
├── api_service/               # REST API сервис
│   ├── main.py               # FastAPI приложение
│   └── requirements.txt      # Зависимости API
├── examples/                  # Примеры использования
│   ├── basic_usage.py        # Базовые примеры
│   ├── synthetic_generation.py # Генерация синтетических данных
│   ├── api_service.py        # Использование API
│   └── database_proxy.py     # Database Proxy
└── main.py                   # Демонстрация работы
```

## Примеры использования

См. директорию `examples/` для более подробных примеров.

### Запуск демонстрации

```bash
python main.py
```

### Запуск API сервиса

```bash
cd api_service
pip install -r requirements.txt
python main.py
```

API будет доступен по адресу: http://localhost:8000

Документация API: http://localhost:8000/docs

## Особенности реализации

### Детерминированная генерация

Все синтетические данные генерируются детерминированно на основе хеша оригинального значения. Это означает:
- Одинаковый вход всегда даёт одинаковый выход
- Возможность восстановления через маппинг
- Не требуется хранение оригинальных данных

### Обратимость

- **Синтетические данные**: обратимы через маппинг (хранится в памяти или БД)
- **Зашифрованные данные**: обратимы через Fernet шифрование
- **Маскированные данные**: необратимы (только частичное скрытие)

## Лицензия

MIT License

