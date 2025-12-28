"""
Примеры генерации синтетических данных.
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


def example_synthetic_generation():
    """Демонстрация генерации синтетических данных."""
    
    print("=" * 60)
    print("ГЕНЕРАЦИЯ СИНТЕТИЧЕСКИХ ДАННЫХ")
    print("=" * 60)
    
    # Исходные данные
    original_data = {
        "full_name": "Иванов Иван Иванович",
        "phone": "+79123456789",
        "email": "ivanov@company.com"
    }
    
    print("\nИсходные данные:")
    print(f"  ФИО: {original_data['full_name']}")
    print(f"  Телефон: {original_data['phone']}")
    print(f"  Email: {original_data['email']}\n")
    
    # Создаём маскировщики с синтетической генерацией
    name_masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
    phone_masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.SYNTHETIC)
    email_masker = EmailMasker(strategy=EmailMaskingStrategy.SYNTHETIC)
    
    # Генерируем синтетические данные
    synthetic_data = {
        "full_name": name_masker.mask(original_data['full_name']),
        "phone": phone_masker.mask(original_data['phone']),
        "email": email_masker.mask(original_data['email'])
    }
    
    print("Синтетические данные:")
    print(f"  ФИО: {synthetic_data['full_name']}")
    print(f"  Телефон: {synthetic_data['phone']}")
    print(f"  Email: {synthetic_data['email']}\n")
    
    # Восстанавливаем оригинальные данные
    restored_data = {
        "full_name": name_masker.unmask(synthetic_data['full_name']),
        "phone": phone_masker.unmask(synthetic_data['phone']),
        "email": email_masker.unmask(synthetic_data['email'])
    }
    
    print("Восстановленные данные:")
    print(f"  ФИО: {restored_data['full_name']}")
    print(f"  Телефон: {restored_data['phone']}")
    print(f"  Email: {restored_data['email']}\n")
    
    # Демонстрация детерминированности
    print("Детерминированность (одинаковый вход = одинаковый выход):")
    synthetic1 = name_masker.mask(original_data['full_name'])
    synthetic2 = name_masker.mask(original_data['full_name'])
    print(f"  Первая генерация: {synthetic1}")
    print(f"  Вторая генерация: {synthetic2}")
    print(f"  Совпадают: {synthetic1 == synthetic2}\n")
    
    print("=" * 60)


if __name__ == "__main__":
    example_synthetic_generation()

