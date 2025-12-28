"""
Базовые примеры использования библиотеки маскирования данных.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_masking_core import (
    PhoneNumberMasker,
    EmailMasker,
    NameMasker,
    PhoneMaskingStrategy,
    EmailMaskingStrategy,
    NameMaskingStrategy,
)
from cryptography.fernet import Fernet


def example_phone_masking():
    """Примеры маскирования телефонных номеров."""
    print("=== Маскирование телефонных номеров ===\n")
    
    phone = "+79123456789"
    
    # Различные стратегии маскирования
    strategies = [
        (PhoneMaskingStrategy.FIRST_LAST, "Первые и последние цифры"),
        (PhoneMaskingStrategy.FIRST_THREE, "Первые три цифры"),
        (PhoneMaskingStrategy.LAST_THREE, "Последние три цифры"),
        (PhoneMaskingStrategy.ALTERNATING, "Чередование цифр"),
        (PhoneMaskingStrategy.SYNTHETIC, "Синтетический номер"),
    ]
    
    for strategy, description in strategies:
        masker = PhoneNumberMasker(strategy=strategy)
        masked = masker.mask(phone)
        print(f"{description}: {phone} → {masked}")
    
    print()


def example_email_masking():
    """Примеры маскирования email адресов."""
    print("=== Маскирование email адресов ===\n")
    
    email = "ivanov@company.com"
    
    # Обратимое шифрование
    key = Fernet.generate_key()
    reversible_masker = EmailMasker(
        strategy=EmailMaskingStrategy.REVERSIBLE,
        key=key
    )
    masked = reversible_masker.mask(email)
    unmasked = reversible_masker.unmask(masked)
    print(f"Обратимое шифрование: {email} → {masked[:50]}...")
    print(f"Восстановлено: {unmasked}\n")
    
    # Другие стратегии
    strategies = [
        (EmailMaskingStrategy.DOMAIN_VISIBLE, "Видимый домен"),
        (EmailMaskingStrategy.USERNAME_VISIBLE, "Видимое имя пользователя"),
        (EmailMaskingStrategy.SYNTHETIC, "Синтетический email"),
    ]
    
    for strategy, description in strategies:
        masker = EmailMasker(strategy=strategy)
        masked = masker.mask(email)
        print(f"{description}: {email} → {masked}")
    
    print()


def example_name_masking():
    """Примеры маскирования ФИО."""
    print("=== Маскирование ФИО ===\n")
    
    name = "Иванов Иван Иванович"
    
    # Генерация синтетического ФИО
    synthetic_masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
    synthetic = synthetic_masker.mask(name)
    original = synthetic_masker.unmask(synthetic)
    print(f"Синтетическое ФИО: {name} → {synthetic}")
    print(f"Восстановлено: {original}\n")
    
    # Другие стратегии
    strategies = [
        (NameMaskingStrategy.INITIALS_ONLY, "Только инициалы"),
        (NameMaskingStrategy.PSEUDONYM, "Псевдоним"),
    ]
    
    for strategy, description in strategies:
        masker = NameMasker(strategy=strategy)
        masked = masker.mask(name)
        print(f"{description}: {name} → {masked}")
    
    print()


def example_complete_masking():
    """Пример полного маскирования данных человека."""
    print("=== Полное маскирование данных ===\n")
    
    # Исходные данные
    original_data = {
        "full_name": "Иванов Иван Иванович",
        "phone": "+79123456789",
        "email": "ivanov@company.com"
    }
    
    print("Исходные данные:")
    print(f"  ФИО: {original_data['full_name']}")
    print(f"  Телефон: {original_data['phone']}")
    print(f"  Email: {original_data['email']}\n")
    
    # Маскирование с синтетической генерацией
    name_masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
    phone_masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.SYNTHETIC)
    email_masker = EmailMasker(strategy=EmailMaskingStrategy.SYNTHETIC)
    
    masked_data = {
        "full_name": name_masker.mask(original_data['full_name']),
        "phone": phone_masker.mask(original_data['phone']),
        "email": email_masker.mask(original_data['email'])
    }
    
    print("Замаскированные данные (синтетические):")
    print(f"  ФИО: {masked_data['full_name']}")
    print(f"  Телефон: {masked_data['phone']}")
    print(f"  Email: {masked_data['email']}\n")
    
    # Восстановление
    restored_data = {
        "full_name": name_masker.unmask(masked_data['full_name']),
        "phone": phone_masker.unmask(masked_data['phone']),
        "email": email_masker.unmask(masked_data['email'])
    }
    
    print("Восстановленные данные:")
    print(f"  ФИО: {restored_data['full_name']}")
    print(f"  Телефон: {restored_data['phone']}")
    print(f"  Email: {restored_data['email']}\n")


if __name__ == "__main__":
    example_phone_masking()
    example_email_masking()
    example_name_masking()
    example_complete_masking()

