# Data Masking Core

Профессиональная библиотека для обезличивания персональных данных с поддержкой генерации правдоподобных синтетических данных и обратимости.

## Особенности

- 🔒 **Множественные стратегии** маскирования для разных типов данных
- 🔄 **Обратимое шифрование** с использованием Fernet и FPE
- 🎯 **Генерация синтетических данных** - правдоподобные замены вместо маскировки
- 🚀 **Детерминированная генерация** - одинаковый вход всегда даёт одинаковый выход
- 🔗 **Координированная генерация** - консистентность между связанными данными (ФИО ↔ Email)
- 💾 **Постоянное хранилище маппингов** - JSON и SQLite для сохранения соответствий
- 📊 **Поддержка основных типов ПДн**: ФИО, телефон, email
- 🔐 **Соответствие 152-ФЗ** и требованиям безопасности
- 🌐 **REST API** для интеграции с другими системами

## Установка

```bash
# Установка в режиме разработки
pip install -e .

# Или установка зависимостей
pip install -r requirements.txt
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

**Доступные стратегии для телефонов:**
- `FIRST_LAST` - Первые и последние цифры видны
- `FIRST_THREE` - Первые три цифры видны
- `LAST_THREE` - Последние три цифры видны
- `ALTERNATING` - Чередование видимых и скрытых цифр
- `SYNTHETIC` - Генерация синтетического номера

### Маскирование email

```python
from data_masking_core import EmailMasker, EmailMaskingStrategy
from cryptography.fernet import Fernet

# Обратимое шифрование
key = Fernet.generate_key()
masker = EmailMasker(strategy=EmailMaskingStrategy.REVERSIBLE, key=key)
masked = masker.mask("user@example.com")
original = masker.unmask(masked)  # Восстановление

# FPE шифрование (Format-Preserving Encryption)
fpe_masker = EmailMasker(strategy=EmailMaskingStrategy.FPE)
fpe_masked = fpe_masker.mask("ivan.petrov@example.com")
# Результат: "oe.oitvrovn@xbixdoi.nwn" - формат сохранён!
fpe_original = fpe_masker.unmask(fpe_masked)

# Генерация синтетического email
synthetic_masker = EmailMasker(strategy=EmailMaskingStrategy.SYNTHETIC)
synthetic = synthetic_masker.mask("ivanov@company.com")  # "jeffrey7654@lang.org"
```

**Доступные стратегии для email:**
- `REVERSIBLE` - Обратимое шифрование (Fernet)
- `FPE` - Format-Preserving Encryption (сохраняет формат)
- `DOMAIN_VISIBLE` - Видимый домен, скрыто имя пользователя
- `USERNAME_VISIBLE` - Видимое имя, скрыт домен
- `SYNTHETIC` - Генерация синтетического email

### Маскирование ФИО

```python
from data_masking_core import NameMasker, NameMaskingStrategy

# Генерация синтетического ФИО
masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
masked = masker.mask("Иванов Иван Иванович")  # "Рыбаков Михаил Харитонович"
original = masker.unmask(masked)  # Восстановление через маппинг

# Только инициалы
initials_masker = NameMasker(strategy=NameMaskingStrategy.INITIALS_ONLY)
initials = initials_masker.mask("Иванов Иван Иванович")  # "Иванов И.И."

# Псевдоним
pseudonym_masker = NameMasker(strategy=NameMaskingStrategy.PSEUDONYM)
pseudonym = pseudonym_masker.mask("Иванов Иван Иванович")  # "Рыбаков Михаил Харитонович"
```

**Доступные стратегии для ФИО:**
- `REVERSIBLE` - Обратимое шифрование
- `INITIALS_ONLY` - Только инициалы
- `PSEUDONYM` - Детерминированный псевдоним
- `SYNTHETIC` - Генерация правдоподобного ФИО

### Координированная генерация (консистентность данных)

```python
from data_masking_core.generation import CoordinatedGenerator

# Создаём координированный генератор
generator = CoordinatedGenerator()

# Обрабатываем данные с консистентностью
name = "Иванов Иван Иванович"
email = "ivanov@company.com"
phone = "+79123456789"

# Сначала генерируем ФИО (создаёт маппинг фамилии)
synthetic_name = generator.generate_name(name)
# "Рыбаков Михаил Харитонович"

# Затем генерируем email с учётом ФИО
synthetic_email = generator.generate_email(email, original_name=name)
# "rybakov875@company.com" - фамилия соответствует!

# Генерируем телефон
synthetic_phone = generator.generate_phone(phone)
# "+79924600960"
```

**Почему это важно?**
Если в исходных данных email содержит фамилию человека, то после маскирования фамилия в email будет соответствовать синтетической фамилии из ФИО. Это обеспечивает консистентность и реалистичность данных.

### Постоянное хранилище маппингов

```python
from data_masking_core import JSONMappingStorage, SQLiteMappingStorage
from data_masking_core.generation import NameGenerator

# JSON хранилище
json_storage = JSONMappingStorage("mappings.json")
name_gen = NameGenerator(mapping_storage=json_storage)

synthetic = name_gen.generate("Иванов Иван Иванович")
json_storage.close()

# Загружаем маппинги из файла
json_storage2 = JSONMappingStorage("mappings.json")
name_gen2 = NameGenerator(mapping_storage=json_storage2)
original = name_gen2.reverse(synthetic)  # Восстановление!

# SQLite хранилище
sqlite_storage = SQLiteMappingStorage("mappings.db")
email_gen = EmailGenerator(mapping_storage=sqlite_storage)
synthetic_email = email_gen.generate("test@example.com")
sqlite_storage.close()
```

## Структура проекта

```
data_masking_core/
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
│   │   ├── email_generator.py # Генератор email
│   │   └── coordinated_generator.py # Координированная генерация
│   ├── storage/               # Постоянное хранилище маппингов
│   │   ├── base.py           # Базовый класс хранилища
│   │   ├── json_storage.py   # JSON хранилище
│   │   └── sqlite_storage.py # SQLite хранилище
│   ├── encryption/            # Модули шифрования
│   │   └── fpe.py            # Format-Preserving Encryption
│   ├── integrations/          # Интеграции с фреймворками
│   │   └── sqlalchemy/       # SQLAlchemy proxy
│   └── utils/                 # Утилиты
├── api_service/               # REST API сервис
│   ├── main.py               # FastAPI приложение
│   └── requirements.txt      # Зависимости API
├── examples/                  # Примеры использования
│   ├── basic_usage.py        # Базовые примеры
│   ├── synthetic_generation.py # Генерация синтетических данных
│   ├── complete_demo.py      # Комплексная демонстрация
│   ├── coordinated_generation_demo.py # Координированная генерация
│   ├── api_service.py        # Использование API
│   └── database_proxy.py     # Database Proxy
└── main.py                   # Демонстрация работы
```

## Примеры использования

### Запуск демонстрации

```bash
# Основная демонстрация
python main.py

# Комплексная демонстрация всех функций
python examples/complete_demo.py

# Демонстрация координированной генерации
python examples/coordinated_generation_demo.py
```

### Запуск API сервиса

```bash
cd api_service
pip install -r requirements.txt
python main.py
```

API будет доступен по адресу: http://localhost:8000

Документация API (Swagger): http://localhost:8000/docs

### Обработка CSV файла

```python
import csv
from data_masking_core.generation import CoordinatedGenerator

# Создаём генератор
generator = CoordinatedGenerator()

# Читаем CSV
with open('employees.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    employees = list(reader)

# Обрабатываем данные
masked_data = []
for employee in employees:
    masked_data.append({
        'name': generator.generate_name(employee['name']),
        'email': generator.generate_email(employee['email'], employee['name']),
        'phone': generator.generate_phone(employee['phone']),
    })

# Записываем результат
with open('employees_masked.csv', 'w', encoding='utf-8', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['name', 'email', 'phone'])
    writer.writeheader()
    writer.writerows(masked_data)
```

## Особенности реализации

### Детерминированная генерация

Все синтетические данные генерируются детерминированно на основе хеша оригинального значения. Это означает:
- Одинаковый вход всегда даёт одинаковый выход
- Возможность восстановления через маппинг
- Не требуется хранение оригинальных данных для повторной генерации

### Обратимость

- **Синтетические данные**: обратимы через маппинг (хранится в памяти, JSON или SQLite)
- **Зашифрованные данные**: обратимы через Fernet или FPE шифрование
- **Маскированные данные**: необратимы (только частичное скрытие)

### Консистентность данных

`CoordinatedGenerator` обеспечивает консистентность между связанными данными:
- Если email содержит фамилию, она будет соответствовать синтетической фамилии
- Детерминированная генерация гарантирует повторяемость
- Поддержка транслитерации для корректной обработки русских фамилий

### Format-Preserving Encryption (FPE)

FPE шифрование сохраняет формат данных:
- Email остаётся валидным email
- Длина символов сохраняется
- Набор допустимых символов сохраняется
- Обратимость через хранение маппинга

## API Endpoints

### POST /mask/phone
Маскирование телефонного номера

```json
{
  "phone": "+79123456789",
  "strategy": "first_last"
}
```

### POST /mask/email
Маскирование email адреса

```json
{
  "email": "user@example.com",
  "strategy": "domain_visible"
}
```

### POST /mask/name
Маскирование ФИО

```json
{
  "name": "Иванов Иван Иванович",
  "strategy": "synthetic"
}
```

### POST /generate/synthetic
Генерация полного набора синтетических данных

```json
{
  "name": "Иванов Иван Иванович",
  "email": "ivanov@company.com",
  "phone": "+79123456789"
}
```

## Требования

- Python >= 3.9
- cryptography >= 41.0.0
- faker >= 19.0.0
- fastapi >= 0.104.0 (для API сервиса)
- uvicorn >= 0.24.0 (для API сервиса)

## Безопасность

- Все ключи шифрования должны храниться в безопасном месте
- Рекомендуется использовать переменные окружения для ключей
- Маппинги содержат связь оригинал ↔ синтетика, храните их безопасно
- Для production используйте SQLite или внешнюю БД для хранения маппингов

## Лицензия

MIT License

## Автор

Дипломный проект по обезличиванию персональных данных

## Поддержка

Для вопросов и предложений создавайте Issues в репозитории проекта.
