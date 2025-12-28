"""Маскирование телефонных номеров."""

import re
from typing import Optional

from ..base import DataMasker
from .strategies import PhoneMaskingStrategy
from ..generation.phone_generator import PhoneGenerator


class PhoneNumberMasker(DataMasker):
    """Класс для маскирования телефонных номеров."""
    
    def __init__(self, 
                 strategy: PhoneMaskingStrategy = PhoneMaskingStrategy.FIRST_LAST,
                 mask_char: str = '*',
                 visible_chars: int = 2):
        """
        Инициализация маскировщика телефонных номеров.
        
        Args:
            strategy: Стратегия маскирования
            mask_char: Символ для маскирования
            visible_chars: Количество видимых символов (для некоторых стратегий)
        """
        self.strategy = strategy
        self.mask_char = mask_char
        self.visible_chars = visible_chars
        # Паттерн для российских мобильных номеров: +7XXXXXXXXXX или 8XXXXXXXXXX
        self.phone_pattern = r'^\+?[78]\d{10}$'
        
        # Инициализация генератора для синтетических данных
        if strategy == PhoneMaskingStrategy.SYNTHETIC:
            self.generator = PhoneGenerator()

    def validate(self, phone: str) -> bool:
        """
        Проверяет, соответствует ли номер телефона ожидаемому формату.
        
        Args:
            phone (str): Номер телефона для проверки
            
        Returns:
            bool: True если номер валидный, False если нет
        """
        if not phone:
            return False
        
        # Убираем все не цифровые символы кроме +
        cleaned_phone = ''.join(c for c in phone if c.isdigit() or c == '+')
        return bool(re.match(self.phone_pattern, cleaned_phone))

    def _mask_first_last(self, number: str) -> str:
        """Маскирует номер, оставляя первые и последние цифры."""
        return f"{number[:self.visible_chars]}{self.mask_char * (len(number) - 2 * self.visible_chars)}{number[-self.visible_chars:]}"

    def _mask_first_three(self, number: str) -> str:
        """Маскирует номер, оставляя первые три цифры."""
        return f"{number[:3]}{self.mask_char * (len(number) - 3)}"

    def _mask_last_three(self, number: str) -> str:
        """Маскирует номер, оставляя последние три цифры."""
        return f"{self.mask_char * (len(number) - 3)}{number[-3:]}"

    def _mask_alternating(self, number: str) -> str:
        """Маскирует номер, чередуя видимые и скрытые цифры."""
        result = []
        for i, char in enumerate(number):
            if i % 2 == 0:
                result.append(char)
            else:
                result.append(self.mask_char)
        return ''.join(result)

    def _mask_synthetic(self, phone: str) -> str:
        """Генерирует синтетический номер телефона."""
        return self.generator.generate(phone)

    def mask(self, phone: str) -> str:
        """
        Маскирует номер телефона согласно выбранной стратегии.
        
        Args:
            phone (str): Номер телефона для маскирования
            
        Returns:
            str: Маскированный номер телефона
            
        Raises:
            ValueError: Если номер телефона не соответствует ожидаемому формату
        """
        if not self.validate(phone):
            raise ValueError(f"Неверный формат номера телефона: {phone}")

        # Очищаем номер от всех символов кроме цифр и +
        cleaned_phone = ''.join(c for c in phone if c.isdigit() or c == '+')
        
        # Для синтетической генерации используем оригинальный номер
        if self.strategy == PhoneMaskingStrategy.SYNTHETIC:
            return self._mask_synthetic(phone)
        
        # Определяем, начинается ли номер с +7
        prefix = cleaned_phone[:2] if cleaned_phone.startswith('+') else cleaned_phone[0]
        
        # Получаем основную часть номера (10 цифр)
        main_number = cleaned_phone[-10:]
        
        # Применяем выбранную стратегию маскирования
        if self.strategy == PhoneMaskingStrategy.FIRST_LAST:
            masked_number = self._mask_first_last(main_number)
        elif self.strategy == PhoneMaskingStrategy.FIRST_THREE:
            masked_number = self._mask_first_three(main_number)
        elif self.strategy == PhoneMaskingStrategy.LAST_THREE:
            masked_number = self._mask_last_three(main_number)
        elif self.strategy == PhoneMaskingStrategy.ALTERNATING:
            masked_number = self._mask_alternating(main_number)
        else:
            raise ValueError(f"Неизвестная стратегия маскирования: {self.strategy}")
        
        # Собираем номер обратно с префиксом
        return f"{prefix}{masked_number}"

    def unmask(self, masked_phone: str) -> str:
        """
        Восстанавливает оригинальный номер телефона.
        Для синтетических данных использует детерминированную генерацию.
        
        Args:
            masked_phone (str): Замаскированный номер телефона
            
        Returns:
            str: Восстановленный номер или сообщение о невозможности восстановления
        """
        if self.strategy == PhoneMaskingStrategy.SYNTHETIC:
            # Для синтетических данных можно попытаться восстановить через генератор
            # если он поддерживает обратное преобразование
            return self.generator.reverse(masked_phone)
        return "Восстановление невозможно для данной стратегии"

