from dotenv import load_dotenv
import csv
import os
from data_masking import (
    mask_employee_phone, 
    mask_employee_email,
    PhoneMaskingStrategy,
    EmailMaskingStrategy,
    EmailMasker
)
from cryptography.fernet import Fernet


def load_employees(file_path: str) -> list[dict]:
    """Загрузка данных из CSV с проверкой доступа."""
    if not os.path.exists(file_path):
        raise FileNotFoundError("Файл с персональными данными не найден!")

    with open(file_path, encoding='utf-8-sig') as file:  # используем utf-8-sig для корректной обработки BOM
        reader = csv.DictReader(file)
        return list(reader)

if __name__ == '__main__':
    load_dotenv() # активируем .env

    # Использование (путь из переменных окружения)
    employees = load_employees(os.getenv('EMPLOYEES_CSV_PATH'))
    
    # Демонстрация различных стратегий маскирования
    strategies = [
        (PhoneMaskingStrategy.FIRST_LAST, "Первые и последние цифры"),
        (PhoneMaskingStrategy.FIRST_THREE, "Первые три цифры"),
        (PhoneMaskingStrategy.LAST_THREE, "Последние три цифры"),
        (PhoneMaskingStrategy.ALTERNATING, "Чередование цифр")
    ]
    
    for strategy, description in strategies:
        print(f"\n{description}:")
        print("-" * 50)
        for employee in employees:
            masked_employee = mask_employee_phone(employee, strategy=strategy)
            print(f"ФИО: {masked_employee['full_name']}")
            print(f"Телефон: {masked_employee['phone']}")
            print(f"Email: {masked_employee['email']}")
            print("-" * 50)
    
    # Демонстрация маскирования email
    print("\nМаскирование email адресов:")
    print("-" * 50)
    
    # Создаем ключ для шифрования
    encryption_key = Fernet.generate_key()
    
    # Создаем маскировщик с обратимым шифрованием
    email_masker = EmailMasker(
        strategy=EmailMaskingStrategy.REVERSIBLE,
        key=encryption_key
    )
    
    for employee in employees:
        # Маскируем email используя тот же ключ
        masked_employee = mask_employee_email(
            employee,
            strategy=EmailMaskingStrategy.REVERSIBLE,
            key=encryption_key
        )
        print(f"\nФИО: {masked_employee['full_name']}")
        print(f"Email (замаскированный): {masked_employee['email']}")
        
        # Демонстрируем восстановление
        try:
            original_email = email_masker.unmask(masked_employee['email'])
            print(f"Email (восстановленный): {original_email}")
        except Exception as e:
            print(f"Ошибка восстановления: {e}")
        print("-" * 50)
    
    # Демонстрация других стратегий маскирования email
    strategies = [
        (EmailMaskingStrategy.DOMAIN_VISIBLE, "Видимый домен"),
        (EmailMaskingStrategy.USERNAME_VISIBLE, "Видимое имя пользователя")
    ]
    
    for strategy, description in strategies:
        print(f"\n{description}:")
        print("-" * 50)
        for employee in employees:
            masked_employee = mask_employee_email(employee, strategy=strategy)
            print(f"ФИО: {masked_employee['full_name']}")
            print(f"Email: {masked_employee['email']}")
            print("-" * 50)
    