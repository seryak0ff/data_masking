"""Генератор синтетических email адресов."""

from typing import Dict, Optional

from .base_generator import BaseGenerator


class EmailGenerator(BaseGenerator):
    """Генератор правдоподобных email адресов."""
    
    # Популярные домены
    DOMAINS = [
        "gmail.com", "yandex.ru", "mail.ru", "rambler.ru",
        "outlook.com", "hotmail.com", "yahoo.com", "zebra.ru",
        "company.com", "example.com", "test.ru", "mail.com",
    ]
    
    # Популярные имена пользователей (базовые)
    USERNAME_PREFIXES = [
        "user", "test", "admin", "info", "support", "contact",
        "sales", "help", "service", "mail", "web", "dev",
    ]
    
    def __init__(self, mapping_storage: Optional[Dict[str, str]] = None):
        """
        Инициализация генератора email.
        
        Args:
            mapping_storage: Хранилище маппингов
        """
        super().__init__(mapping_storage)
    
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
    
    def _generate_synthetic(self, original: str) -> str:
        """
        Генерирует синтетический email.
        
        Args:
            original: Оригинальный email
            
        Returns:
            str: Синтетический email
        """
        original_username = self._extract_username(original)
        original_domain = self._extract_domain(original)
        
        # Генерируем домен на основе оригинального
        domain_index = self._generate_deterministic_index(
            original_domain, len(self.DOMAINS)
        )
        synthetic_domain = self.DOMAINS[domain_index]
        
        # Генерируем имя пользователя на основе оригинального
        username_index = self._generate_deterministic_index(
            original_username, len(self.USERNAME_PREFIXES)
        )
        username_prefix = self.USERNAME_PREFIXES[username_index]
        
        # Добавляем числовой суффикс для уникальности
        numeric_suffix = self._generate_deterministic_index(
            original_username, 10000
        )
        
        synthetic_username = f"{username_prefix}{numeric_suffix}"
        
        return f"{synthetic_username}@{synthetic_domain}"

