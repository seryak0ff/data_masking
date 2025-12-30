"""
Комплексный демо-пример использования библиотеки Data Masking Core.

Демонстрирует:
1. Маскирование данных с различными стратегиями
2. Использование постоянного хранилища маппингов (JSON и SQLite)
3. FPE шифрование для email
4. Обработку CSV файла
5. Обратимость операций
"""

import os
import csv
from pathlib import Path

from data_masking_core import (
    PhoneNumberMasker,
    EmailMasker,
    NameMasker,
    PhoneMaskingStrategy,
    EmailMaskingStrategy,
    NameMaskingStrategy,
    JSONMappingStorage,
    SQLiteMappingStorage,
)
from data_masking_core.generation import (
    PhoneGenerator,
    EmailGenerator,
    NameGenerator,
)


def demo_basic_masking():
    """Демонстрация базового маскирования."""
    print("\n" + "="*60)
    print("1. БАЗОВОЕ МАСКИРОВАНИЕ")
    print("="*60)
    
    # Телефон
    phone_masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.FIRST_LAST)
    phone = "+79161234567"
    masked_phone = phone_masker.mask(phone)
    print(f"\nТелефон:")
    print(f"  Оригинал:      {phone}")
    print(f"  Маскированный: {masked_phone}")
    
    # Email
    email_masker = EmailMasker(strategy=EmailMaskingStrategy.DOMAIN_VISIBLE)
    email = "ivan.petrov@example.com"
    masked_email = email_masker.mask(email)
    print(f"\nEmail:")
    print(f"  Оригинал:      {email}")
    print(f"  Маскированный: {masked_email}")
    
    # ФИО
    name_masker = NameMasker(strategy=NameMaskingStrategy.INITIALS_ONLY)
    name = "Иванов Иван Иванович"
    masked_name = name_masker.mask(name)
    print(f"\nФИО:")
    print(f"  Оригинал:      {name}")
    print(f"  Маскированный: {masked_name}")


def demo_synthetic_generation():
    """Демонстрация генерации синтетических данных."""
    print("\n" + "="*60)
    print("2. ГЕНЕРАЦИЯ СИНТЕТИЧЕСКИХ ДАННЫХ")
    print("="*60)
    
    # Телефон
    phone_generator = PhoneGenerator()
    original_phone = "+79161234567"
    synthetic_phone = phone_generator.generate(original_phone)
    reversed_phone = phone_generator.reverse(synthetic_phone)
    print(f"\nТелефон:")
    print(f"  Оригинал:      {original_phone}")
    print(f"  Синтетический: {synthetic_phone}")
    print(f"  Восстановлен:  {reversed_phone}")
    
    # Email
    email_generator = EmailGenerator()
    original_email = "ivan.petrov@example.com"
    synthetic_email = email_generator.generate(original_email)
    reversed_email = email_generator.reverse(synthetic_email)
    print(f"\nEmail:")
    print(f"  Оригинал:      {original_email}")
    print(f"  Синтетический: {synthetic_email}")
    print(f"  Восстановлен:  {reversed_email}")
    
    # ФИО
    name_generator = NameGenerator()
    original_name = "Иванов Иван Иванович"
    synthetic_name = name_generator.generate(original_name)
    reversed_name = name_generator.reverse(synthetic_name)
    print(f"\nФИО:")
    print(f"  Оригинал:      {original_name}")
    print(f"  Синтетический: {synthetic_name}")
    print(f"  Восстановлен:  {reversed_name}")


def demo_persistent_storage():
    """Демонстрация постоянного хранилища маппингов."""
    print("\n" + "="*60)
    print("3. ПОСТОЯННОЕ ХРАНИЛИЩЕ МАППИНГОВ")
    print("="*60)
    
    # Создаем директорию для хранилищ
    storage_dir = Path("storage_demo")
    storage_dir.mkdir(exist_ok=True)
    
    # JSON хранилище
    print("\n--- JSON хранилище ---")
    json_storage = JSONMappingStorage(str(storage_dir / "mappings.json"))
    name_generator = NameGenerator(mapping_storage=json_storage)
    
    names = ["Петров Петр Петрович", "Сидорова Анна Ивановна", "Козлов Максим Сергеевич"]
    print("\nГенерация синтетических имён:")
    for name in names:
        synthetic = name_generator.generate(name)
        print(f"  {name} -> {synthetic}")
    
    json_storage.close()
    print(f"\nМаппинги сохранены в: {storage_dir / 'mappings.json'}")
    
    # Загружаем маппинги из файла
    print("\nЗагрузка маппингов из файла:")
    json_storage2 = JSONMappingStorage(str(storage_dir / "mappings.json"))
    name_generator2 = NameGenerator(mapping_storage=json_storage2)
    
    for name in names:
        synthetic = name_generator2.generate(name)
        reversed_name = name_generator2.reverse(synthetic)
        print(f"  {name} -> {synthetic} -> {reversed_name}")
    
    json_storage2.close()
    
    # SQLite хранилище
    print("\n--- SQLite хранилище ---")
    sqlite_storage = SQLiteMappingStorage(str(storage_dir / "mappings.db"))
    email_generator = EmailGenerator(mapping_storage=sqlite_storage)
    
    emails = ["ivan@example.com", "anna@test.ru", "maxim@company.com"]
    print("\nГенерация синтетических email:")
    for email in emails:
        synthetic = email_generator.generate(email)
        print(f"  {email} -> {synthetic}")
    
    sqlite_storage.close()
    print(f"\nМаппинги сохранены в: {storage_dir / 'mappings.db'}")


def demo_fpe_encryption():
    """Демонстрация FPE шифрования."""
    print("\n" + "="*60)
    print("4. FPE ШИФРОВАНИЕ (Format-Preserving Encryption)")
    print("="*60)
    
    # Создаем маскировщик с FPE стратегией
    email_masker = EmailMasker(strategy=EmailMaskingStrategy.FPE)
    
    emails = [
        "ivan.petrov@example.com",
        "anna.sidorova@test.ru",
        "maxim.kozlov@company.com",
    ]
    
    print("\nШифрование email с сохранением формата:")
    for email in emails:
        encrypted = email_masker.mask(email)
        decrypted = email_masker.unmask(encrypted)
        print(f"\n  Оригинал:      {email}")
        print(f"  Зашифрован:    {encrypted}")
        print(f"  Расшифрован:   {decrypted}")
        print(f"  Совпадает:     {'ДА' if email == decrypted else 'НЕТ'}")


def demo_csv_processing():
    """Демонстрация обработки CSV файла."""
    print("\n" + "="*60)
    print("5. ОБРАБОТКА CSV ФАЙЛА")
    print("="*60)
    
    # Создаем тестовый CSV файл
    test_data = [
        ["ФИО", "Email", "Телефон"],
        ["Иванов Иван Иванович", "ivan.ivanov@example.com", "+79161234567"],
        ["Петрова Анна Сергеевна", "anna.petrova@test.ru", "+79261234568"],
        ["Сидоров Максим Петрович", "maxim.sidorov@company.com", "+79361234569"],
    ]
    
    input_file = Path("demo_input.csv")
    output_file = Path("demo_output.csv")
    
    # Записываем тестовые данные
    with open(input_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(test_data)
    
    print(f"\nИсходный файл: {input_file}")
    print("\nИсходные данные:")
    for row in test_data:
        print(f"  {row}")
    
    # Создаем маскировщики с синтетической генерацией
    name_masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
    email_masker = EmailMasker(strategy=EmailMaskingStrategy.SYNTHETIC)
    phone_masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.SYNTHETIC)
    
    # Обрабатываем CSV
    masked_data = []
    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader)
        masked_data.append(header)
        
        for row in reader:
            masked_row = [
                name_masker.mask(row[0]),
                email_masker.mask(row[1]),
                phone_masker.mask(row[2]),
            ]
            masked_data.append(masked_row)
    
    # Записываем результат
    with open(output_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(masked_data)
    
    print(f"\n\nОбработанный файл: {output_file}")
    print("\nОбработанные данные:")
    for row in masked_data:
        print(f"  {row}")
    
    # Демонстрация обратимости
    print("\n\nПроверка обратимости:")
    print(f"  Оригинал: {test_data[1][0]}")
    print(f"  Маскированный: {masked_data[1][0]}")
    print(f"  Восстановлен: {name_masker.unmask(masked_data[1][0])}")


def demo_all_strategies():
    """Демонстрация всех стратегий маскирования."""
    print("\n" + "="*60)
    print("6. ВСЕ СТРАТЕГИИ МАСКИРОВАНИЯ")
    print("="*60)
    
    # Телефон
    print("\n--- Стратегии маскирования телефона ---")
    phone = "+79161234567"
    phone_strategies = [
        (PhoneMaskingStrategy.FIRST_LAST, "Первые и последние цифры"),
        (PhoneMaskingStrategy.FIRST_THREE, "Первые три цифры"),
        (PhoneMaskingStrategy.LAST_THREE, "Последние три цифры"),
        (PhoneMaskingStrategy.ALTERNATING, "Чередование"),
        (PhoneMaskingStrategy.SYNTHETIC, "Синтетический"),
    ]
    
    for strategy, description in phone_strategies:
        masker = PhoneNumberMasker(strategy=strategy)
        masked = masker.mask(phone)
        print(f"  {description:25} {phone} -> {masked}")
    
    # Email
    print("\n--- Стратегии маскирования email ---")
    email = "ivan.petrov@example.com"
    email_strategies = [
        (EmailMaskingStrategy.REVERSIBLE, "Обратимое шифрование"),
        (EmailMaskingStrategy.DOMAIN_VISIBLE, "Видимый домен"),
        (EmailMaskingStrategy.USERNAME_VISIBLE, "Видимое имя"),
        (EmailMaskingStrategy.SYNTHETIC, "Синтетический"),
        (EmailMaskingStrategy.FPE, "FPE шифрование"),
    ]
    
    for strategy, description in email_strategies:
        masker = EmailMasker(strategy=strategy)
        masked = masker.mask(email)
        print(f"  {description:25} {email} -> {masked}")
    
    # ФИО
    print("\n--- Стратегии маскирования ФИО ---")
    name = "Иванов Иван Иванович"
    name_strategies = [
        (NameMaskingStrategy.REVERSIBLE, "Обратимое шифрование"),
        (NameMaskingStrategy.INITIALS_ONLY, "Только инициалы"),
        (NameMaskingStrategy.PSEUDONYM, "Псевдоним"),
        (NameMaskingStrategy.SYNTHETIC, "Синтетическое"),
    ]
    
    for strategy, description in name_strategies:
        masker = NameMasker(strategy=strategy)
        masked = masker.mask(name)
        print(f"  {description:25} {name} -> {masked}")


def main():
    """Главная функция для запуска всех демонстраций."""
    print("\n" + "="*60)
    print("КОМПЛЕКСНАЯ ДЕМОНСТРАЦИЯ DATA MASKING CORE")
    print("="*60)
    
    try:
        demo_basic_masking()
        demo_synthetic_generation()
        demo_persistent_storage()
        demo_fpe_encryption()
        demo_csv_processing()
        demo_all_strategies()
        
        print("\n" + "="*60)
        print("ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА УСПЕШНО")
        print("="*60)
        print("\nСозданные файлы:")
        print("  - storage_demo/mappings.json")
        print("  - storage_demo/mappings.db")
        print("  - demo_input.csv")
        print("  - demo_output.csv")
        
    except Exception as e:
        print(f"\n[ОШИБКА] {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()

