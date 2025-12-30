"""Генератор синтетических email адресов."""

import hashlib
from typing import Dict, Optional

from faker import Faker

from .base_generator import BaseGenerator


class EmailGenerator(BaseGenerator):
    """Генератор правдоподобных email адресов с использованием Faker."""
    
    def __init__(self, mapping_storage: Optional[Dict[str, str]] = None, locale: str = 'en_US'):
        """
        Инициализация генератора email.
        
        Args:
            mapping_storage: Хранилище маппингов
            locale: Локаль для Faker (по умолчанию en_US для латинских символов)
        """
        super().__init__(mapping_storage)
        self.locale = locale
    
    def _extract_username(self, email: str) -> str:
        """
        Извлекает имя пользователя из email.
        
        Args:
            email: Email адрес
            
        Returns:
            str: Имя пользователя
        """
        return email.split('@')[0] if '@' in email else email
    
    def _extract_domain(self, email: str) -> str:
        """
        Извлекает домен из email.
        
        Args:
            email: Email адрес
            
        Returns:
            str: Домен
        """
        return email.split('@')[1] if '@' in email else "example.com"
    
    def _get_faker_with_seed(self, seed_value: str) -> Faker:
        """
        Создает экземпляр Faker с детерминированным seed на основе значения.
        
        Args:
            seed_value: Значение для генерации seed
            
        Returns:
            Faker: Экземпляр Faker с установленным seed
        """
        # Генерируем детерминированный seed из значения
        hash_value = hashlib.sha256(seed_value.encode('utf-8')).hexdigest()
        seed = int(hash_value[:8], 16)
        
        fake = Faker(self.locale)
        Faker.seed(seed)
        return fake
    
    def _transliterate(self, text: str) -> str:
        """
        Транслитерирует текст в латиницу (удаляет кириллицу и спецсимволы).
        
        Args:
            text: Текст для транслитерации
            
        Returns:
            str: Транслитерированный текст
        """
        # Простая транслитерация: оставляем только латинские буквы, цифры, точки и дефисы
        result = []
        for char in text:
            if char.isalnum() or char in '.-_':
                # Проверяем, является ли символ латинским
                if ord(char) < 128:  # ASCII символы
                    result.append(char)
        return ''.join(result) if result else 'user'
    
    def _generate_synthetic(self, original: str) -> str:
        """
        Генерирует синтетический email с использованием Faker (только латиница).
        
        Args:
            original: Оригинальный email
            
        Returns:
            str: Синтетический email
        """
        original_username = self._extract_username(original)
        original_domain = self._extract_domain(original)
        
        # Создаем Faker с детерминированным seed на основе оригинального email
        fake = self._get_faker_with_seed(original)
        
        # Генерируем разнообразное имя пользователя
        # Используем комбинацию различных методов Faker для разнообразия
        username_style = self._generate_deterministic_index(original_username, 4)
        
        if username_style == 0:
            # Имя + фамилия
            first = self._transliterate(fake.first_name().lower())
            last = self._transliterate(fake.last_name().lower())
            synthetic_username = f"{first}.{last}"
        elif username_style == 1:
            # Имя + число
            first = self._transliterate(fake.first_name().lower())
            synthetic_username = f"{first}{fake.random_int(min=100, max=9999)}"
        elif username_style == 2:
            # Простое имя пользователя
            synthetic_username = self._transliterate(fake.user_name())
        else:
            # Комбинация имени и фамилии без точки
            first = self._transliterate(fake.first_name().lower())
            last = self._transliterate(fake.last_name().lower())
            synthetic_username = f"{first}{last}"
        
        # Убираем возможные пустые значения и множественные точки/дефисы
        synthetic_username = synthetic_username.replace('..', '.').replace('--', '-').strip('.-_')
        
        # Если username пустой, используем дефолтное значение
        if not synthetic_username:
            synthetic_username = f"user{fake.random_int(min=1000, max=9999)}"
        
        # Ограничиваем длину username (обычно до 64 символов)
        if len(synthetic_username) > 64:
            synthetic_username = synthetic_username[:64]
        
        # Генерируем домен (Faker en_US генерирует только латинские домены)
        synthetic_domain = fake.domain_name()
        
        return f"{synthetic_username}@{synthetic_domain}"

