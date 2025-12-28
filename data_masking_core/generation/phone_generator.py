"""Генератор синтетических телефонных номеров."""

import re
from typing import Dict, Optional

from .base_generator import BaseGenerator


class PhoneGenerator(BaseGenerator):
    """Генератор правдоподобных телефонных номеров."""
    
    # Популярные коды операторов (первые 3 цифры после +7 или 8)
    OPERATOR_CODES = [
        "900", "901", "902", "903", "904", "905", "906", "907", "908", "909",
        "910", "911", "912", "913", "914", "915", "916", "917", "918", "919",
        "920", "921", "922", "923", "924", "925", "926", "927", "928", "929",
        "930", "931", "932", "933", "934", "935", "936", "937", "938", "939",
        "950", "951", "952", "953", "954", "955", "956", "957", "958", "959",
        "960", "961", "962", "963", "964", "965", "966", "967", "968", "969",
        "977", "978", "979", "980", "981", "982", "983", "984", "985", "986",
        "987", "988", "989", "991", "992", "993", "994", "995", "996", "997",
        "998", "999",
    ]
    
    def __init__(self, mapping_storage: Optional[Dict[str, str]] = None):
        """
        Инициализация генератора телефонов.
        
        Args:
            mapping_storage: Хранилище маппингов
        """
        super().__init__(mapping_storage)
    
    def _extract_prefix(self, phone: str) -> str:
        """
        Извлекает префикс номера (+7 или 8).
        
        Args:
            phone: Номер телефона
            
        Returns:
            str: Префикс
        """
        cleaned = ''.join(c for c in phone if c.isdigit() or c == '+')
        if cleaned.startswith('+7'):
            return '+7'
        elif cleaned.startswith('8'):
            return '8'
        else:
            return '+7'  # По умолчанию
    
    def _generate_synthetic(self, original: str) -> str:
        """
        Генерирует синтетический номер телефона.
        
        Args:
            original: Оригинальный номер телефона
            
        Returns:
            str: Синтетический номер телефона
        """
        prefix = self._extract_prefix(original)
        
        # Очищаем номер
        cleaned = ''.join(c for c in original if c.isdigit() or c == '+')
        main_number = cleaned[-10:] if len(cleaned) >= 10 else cleaned
        
        # Генерируем код оператора на основе оригинального
        if len(main_number) >= 3:
            original_code = main_number[:3]
            code_index = self._generate_deterministic_index(
                original_code, len(self.OPERATOR_CODES)
            )
            operator_code = self.OPERATOR_CODES[code_index]
        else:
            code_index = self._generate_deterministic_index(
                main_number, len(self.OPERATOR_CODES)
            )
            operator_code = self.OPERATOR_CODES[code_index]
        
        # Генерируем остальные 7 цифр на основе оригинального номера
        remaining_digits = main_number[3:] if len(main_number) > 3 else main_number
        remaining_index = self._generate_deterministic_index(
            remaining_digits, 10000000  # 7 цифр
        )
        
        # Форматируем остальные цифры с ведущими нулями
        remaining_str = str(remaining_index).zfill(7)
        
        # Собираем синтетический номер
        synthetic_number = f"{operator_code}{remaining_str}"
        
        return f"{prefix}{synthetic_number}"

