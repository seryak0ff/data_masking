"""
Демонстрация работы библиотеки маскирования данных.
"""

from dotenv import load_dotenv
import csv
import os
from data_masking_core import (
    PhoneNumberMasker,
    EmailMasker,
    NameMasker,
    PhoneMaskingStrategy,
    EmailMaskingStrategy,
    NameMaskingStrategy,
)
from data_masking_core.generation import CoordinatedGenerator
from cryptography.fernet import Fernet


def load_employees(file_path: str) -> list[dict]:
    """Загрузка данных из CSV с проверкой доступа."""
    if not os.path.exists(file_path):
        raise FileNotFoundError("Файл с персональными данными не найден!")

    with open(file_path, encoding='utf-8-sig') as file:
        reader = csv.DictReader(file)
        return list(reader)


if __name__ == '__main__':
    load_dotenv() # активируем .env

    # Использование (путь из переменных окружения)
    employees = load_employees(os.getenv('EMPLOYEES_CSV_PATH', 'secure_data/employees.csv'))
    
    print("=" * 60)
    print("ДЕМОНСТРАЦИЯ МАСКИРОВАНИЯ ДАННЫХ")
    print("=" * 60)
    
    # Демонстрация маскирования телефонов
    print("\n1. МАСКИРОВАНИЕ ТЕЛЕФОННЫХ НОМЕРОВ")
    print("-" * 60)
    
    strategies = [
        (PhoneMaskingStrategy.FIRST_LAST, "Первые и последние цифры"),
        (PhoneMaskingStrategy.FIRST_THREE, "Первые три цифры"),
        (PhoneMaskingStrategy.LAST_THREE, "Последние три цифры"),
        (PhoneMaskingStrategy.ALTERNATING, "Чередование цифр"),
        (PhoneMaskingStrategy.SYNTHETIC, "Синтетический номер"),
    ]
    
    for strategy, description in strategies:
        print(f"\n{description}:")
        masker = PhoneNumberMasker(strategy=strategy)
        for employee in employees[:3]:  # Показываем первые 3
            masked_phone = masker.mask(employee['phone'])
            print(f"  {employee['phone']} -> {masked_phone}")
    
    # Демонстрация маскирования email
    print("\n\n2. МАСКИРОВАНИЕ EMAIL АДРЕСОВ")
    print("-" * 60)
    
    # Обратимое шифрование
    encryption_key = Fernet.generate_key()
    email_masker = EmailMasker(
        strategy=EmailMaskingStrategy.REVERSIBLE,
        key=encryption_key
    )
    
    print("\nОбратимое шифрование:")
    for employee in employees[:3]:
        masked_email = email_masker.mask(employee['email'])
        original_email = email_masker.unmask(masked_email)
        print(f"  {employee['email']} -> {masked_email[:50]}...")
        print(f"    Восстановлено: {original_email}")
    
    # Синтетическая генерация
    print("\nСинтетическая генерация:")
    synthetic_email_masker = EmailMasker(strategy=EmailMaskingStrategy.SYNTHETIC)
    for employee in employees[:3]:
        masked_email = synthetic_email_masker.mask(employee['email'])
        print(f"  {employee['email']} -> {masked_email}")
    
    # Демонстрация маскирования ФИО
    print("\n\n3. МАСКИРОВАНИЕ ФИО")
    print("-" * 60)
    
    # Синтетическая генерация
    print("\nСинтетическая генерация:")
    name_masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
    for employee in employees[:3]:
        masked_name = name_masker.mask(employee['full_name'])
        original_name = name_masker.unmask(masked_name)
        print(f"  {employee['full_name']} -> {masked_name}")
        print(f"    Восстановлено: {original_name}")
    
    # Только инициалы
    print("\nТолько инициалы:")
    initials_masker = NameMasker(strategy=NameMaskingStrategy.INITIALS_ONLY)
    for employee in employees[:3]:
        masked_name = initials_masker.mask(employee['full_name'])
        print(f"  {employee['full_name']} -> {masked_name}")
    
    # Полное маскирование всех данных с консистентностью
    print("\n\n4. ПОЛНОЕ МАСКИРОВАНИЕ ВСЕХ ДАННЫХ (СИНТЕТИЧЕСКИЕ С КОНСИСТЕНТНОСТЬЮ)")
    print("-" * 60)
    
    # Используем координированный генератор для консистентности ФИО ↔ Email
    coordinated_gen = CoordinatedGenerator()
    
    print("\nИсходные данные -> Замаскированные данные:")
    print("(Обратите внимание: если в email есть фамилия, она соответствует синтетической фамилии)")
    for employee in employees[:3]:
        # Сначала генерируем ФИО (создаёт маппинг фамилии)
        synthetic_name = coordinated_gen.generate_name(employee['full_name'])
        # Затем генерируем email с учётом ФИО
        synthetic_email = coordinated_gen.generate_email(employee['email'], original_name=employee['full_name'])
        # Генерируем телефон
        synthetic_phone = coordinated_gen.generate_phone(employee['phone'])
        
        print(f"\n  ФИО: {employee['full_name']} -> {synthetic_name}")
        print(f"  Телефон: {employee['phone']} -> {synthetic_phone}")
        print(f"  Email: {employee['email']} -> {synthetic_email}")
    
    print("\n" + "=" * 60)
    print("ДЕМОНСТРАЦИЯ ЗАВЕРШЕНА")
    print("=" * 60)
