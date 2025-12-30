"""Координированный генератор для консистентной генерации связанных данных."""

import hashlib
from typing import Dict, Optional, Union

from .name_generator import NameGenerator
from .email_generator import EmailGenerator
from .phone_generator import PhoneGenerator
from ..storage.base import MappingStorage


class CoordinatedGenerator:
    """
    Координированный генератор для обеспечения консистентности между связанными данными.
    
    Например, если ФИО "Иванов Иван" преобразуется в "Петров Петр",
    то email "ivanov@example.com" будет преобразован в "petrov@...".
    """
    
    def __init__(self, 
                 name_storage: Optional[Union[MappingStorage, Dict[str, str]]] = None,
                 email_storage: Optional[Union[MappingStorage, Dict[str, str]]] = None,
                 phone_storage: Optional[Union[MappingStorage, Dict[str, str]]] = None):
        """
        Инициализация координированного генератора.
        
        Args:
            name_storage: Хранилище для маппинга имён
            email_storage: Хранилище для маппинга email
            phone_storage: Хранилище для маппинга телефонов
        """
        self.name_generator = NameGenerator(mapping_storage=name_storage)
        self.email_generator = EmailGenerator(mapping_storage=email_storage)
        self.phone_generator = PhoneGenerator(mapping_storage=phone_storage)
        
        # Маппинг: оригинальная фамилия -> синтетическая фамилия
        self.surname_mapping: Dict[str, str] = {}
    
    def _extract_surname(self, full_name: str) -> str:
        """
        Извлекает фамилию из полного имени.
        
        Args:
            full_name: Полное ФИО
            
        Returns:
            str: Фамилия
        """
        parts = full_name.strip().split()
        return parts[0] if parts else ""
    
    def _transliterate_surname(self, surname: str) -> str:
        """
        Транслитерирует фамилию в латиницу.
        
        Args:
            surname: Фамилия на русском
            
        Returns:
            str: Транслитерированная фамилия
        """
        # Простая транслитерация для основных букв
        translit_map = {
            'а': 'a', 'б': 'b', 'в': 'v', 'г': 'g', 'д': 'd', 'е': 'e', 'ё': 'e',
            'ж': 'zh', 'з': 'z', 'и': 'i', 'й': 'y', 'к': 'k', 'л': 'l', 'м': 'm',
            'н': 'n', 'о': 'o', 'п': 'p', 'р': 'r', 'с': 's', 'т': 't', 'у': 'u',
            'ф': 'f', 'х': 'h', 'ц': 'ts', 'ч': 'ch', 'ш': 'sh', 'щ': 'sch',
            'ъ': '', 'ы': 'y', 'ь': '', 'э': 'e', 'ю': 'yu', 'я': 'ya',
        }
        
        result = []
        for char in surname.lower():
            if char in translit_map:
                result.append(translit_map[char])
            elif char.isalpha() and ord(char) < 128:
                result.append(char)
        
        return ''.join(result)
    
    def generate_name(self, original_name: str) -> str:
        """
        Генерирует синтетическое ФИО и сохраняет маппинг фамилии.
        
        Args:
            original_name: Оригинальное ФИО
            
        Returns:
            str: Синтетическое ФИО
        """
        synthetic_name = self.name_generator.generate(original_name)
        
        # Сохраняем маппинг фамилий
        original_surname = self._extract_surname(original_name)
        synthetic_surname = self._extract_surname(synthetic_name)
        
        if original_surname and synthetic_surname:
            self.surname_mapping[original_surname.lower()] = synthetic_surname
        
        return synthetic_name
    
    def generate_email(self, original_email: str, original_name: Optional[str] = None) -> str:
        """
        Генерирует синтетический email с учетом связанного ФИО.
        
        Args:
            original_email: Оригинальный email
            original_name: Оригинальное ФИО (если известно)
            
        Returns:
            str: Синтетический email
        """
        # Проверяем, не генерировали ли мы уже этот email
        if hasattr(self.email_generator, 'mapping_storage'):
            if isinstance(self.email_generator.mapping_storage, dict):
                if original_email in self.email_generator.mapping_storage:
                    return self.email_generator.mapping_storage[original_email]
            else:
                existing = self.email_generator.mapping_storage.get(original_email)
                if existing:
                    return existing
        
        # Если указано имя, пытаемся использовать связанную фамилию
        if original_name:
            original_surname = self._extract_surname(original_name)
            
            # Проверяем, есть ли фамилия в email
            username = original_email.split('@')[0] if '@' in original_email else original_email
            surname_lower = original_surname.lower()
            
            # Убираем женское окончание для поиска
            if surname_lower.endswith('а'):
                surname_lower_male = surname_lower[:-1]
            else:
                surname_lower_male = surname_lower
            
            # Транслитерируем оригинальную фамилию для поиска
            surname_translit = self._transliterate_surname(original_surname).lower()
            
            # Если фамилия есть в username (на русском или транслитом)
            if (surname_lower in username.lower() or 
                surname_lower_male in username.lower() or
                surname_translit in username.lower()):
                
                # Используем синтетическую фамилию
                if original_surname.lower() in self.surname_mapping:
                    synthetic_surname = self.surname_mapping[original_surname.lower()]
                    synthetic_surname_translit = self._transliterate_surname(synthetic_surname)
                    
                    # Генерируем email с использованием синтетической фамилии
                    domain = original_email.split('@')[1] if '@' in original_email else 'example.com'
                    
                    # Генерируем детерминированный суффикс на основе оригинала
                    hash_value = hashlib.sha256(original_email.encode('utf-8')).hexdigest()
                    suffix = int(hash_value[:4], 16) % 1000
                    
                    # Формируем synthetic email
                    synthetic_email = f"{synthetic_surname_translit.lower()}{suffix}@{domain}"
                    
                    # Сохраняем в хранилище
                    if hasattr(self.email_generator, 'mapping_storage'):
                        if isinstance(self.email_generator.mapping_storage, dict):
                            self.email_generator.mapping_storage[original_email] = synthetic_email
                            if hasattr(self.email_generator, 'reverse_mapping'):
                                self.email_generator.reverse_mapping[synthetic_email] = original_email
                        else:
                            self.email_generator.mapping_storage.set(original_email, synthetic_email)
                    
                    return synthetic_email
        
        # Если связи нет, генерируем как обычно
        return self.email_generator.generate(original_email)
    
    def generate_phone(self, original_phone: str) -> str:
        """
        Генерирует синтетический телефон.
        
        Args:
            original_phone: Оригинальный телефон
            
        Returns:
            str: Синтетический телефон
        """
        return self.phone_generator.generate(original_phone)
    
    def reverse_name(self, synthetic_name: str) -> str:
        """Восстанавливает оригинальное ФИО."""
        return self.name_generator.reverse(synthetic_name)
    
    def reverse_email(self, synthetic_email: str) -> str:
        """Восстанавливает оригинальный email."""
        return self.email_generator.reverse(synthetic_email)
    
    def reverse_phone(self, synthetic_phone: str) -> str:
        """Восстанавливает оригинальный телефон."""
        return self.phone_generator.reverse(synthetic_phone)

