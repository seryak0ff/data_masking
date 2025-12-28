"""Маскирование email адресов."""

import re
import base64
from typing import Optional

from cryptography.fernet import Fernet

from ..base import DataMasker
from .strategies import EmailMaskingStrategy
from ..generation.email_generator import EmailGenerator


class EmailMasker(DataMasker):
    """Класс для маскирования email адресов."""
    
    def __init__(self, 
                 strategy: EmailMaskingStrategy = EmailMaskingStrategy.REVERSIBLE,
                 mask_char: str = '*',
                 key: Optional[bytes] = None):
        """
        Инициализация маскировщика email адресов.
        
        Args:
            strategy: Стратегия маскирования
            mask_char: Символ для маскирования
            key: Ключ для шифрования (для REVERSIBLE стратегии)
        """
        self.strategy = strategy
        self.mask_char = mask_char
        self.email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        # Инициализация шифрования для обратимой стратегии
        if strategy == EmailMaskingStrategy.REVERSIBLE:
            if key is None:
                key = Fernet.generate_key()
            self.fernet = Fernet(key)
            self.key = key
        
        # Инициализация генератора для синтетических данных
        if strategy == EmailMaskingStrategy.SYNTHETIC:
            self.generator = EmailGenerator()

    def validate(self, email: str) -> bool:
        """
        Проверяет, соответствует ли email ожидаемому формату.
        
        Args:
            email (str): Email для проверки
            
        Returns:
            bool: True если email валидный, False если нет
        """
        if not email:
            return False
        return bool(re.match(self.email_pattern, email))

    def _mask_reversible(self, email: str) -> str:
        """
        Маскирует email с возможностью восстановления.
        Использует Fernet (симметричное шифрование) для обратимости.
        
        Args:
            email (str): Email для маскирования
            
        Returns:
            str: Зашифрованный email в формате base64
        """
        encrypted = self.fernet.encrypt(email.encode())
        return base64.urlsafe_b64encode(encrypted).decode()

    def _unmask_reversible(self, masked_email: str) -> str:
        """
        Восстанавливает оригинальный email из зашифрованного.
        
        Args:
            masked_email (str): Зашифрованный email
            
        Returns:
            str: Оригинальный email
        """
        encrypted = base64.urlsafe_b64decode(masked_email.encode())
        return self.fernet.decrypt(encrypted).decode()

    def _mask_domain_visible(self, email: str) -> str:
        """
        Маскирует email, оставляя видимым только домен.
        
        Args:
            email (str): Email для маскирования
            
        Returns:
            str: Маскированный email
        """
        username, domain = email.split('@')
        masked_username = self.mask_char * len(username)
        return f"{masked_username}@{domain}"

    def _unmask_domain_visible(self, masked_email: str) -> str:
        """
        Восстанавливает оригинальный email из маскированного.
        Для этой стратегии восстановление невозможно.
        
        Args:
            masked_email (str): Маскированный email
            
        Returns:
            str: Сообщение о невозможности восстановления
        """
        return "Восстановление невозможно для стратегии DOMAIN_VISIBLE"

    def _mask_username_visible(self, email: str) -> str:
        """
        Маскирует email, оставляя видимым только имя пользователя.
        
        Args:
            email (str): Email для маскирования
            
        Returns:
            str: Маскированный email
        """
        username, domain = email.split('@')
        masked_domain = self.mask_char * len(domain)
        return f"{username}@{masked_domain}"

    def _unmask_username_visible(self, masked_email: str) -> str:
        """
        Восстанавливает оригинальный email из маскированного.
        Для этой стратегии восстановление невозможно.
        
        Args:
            masked_email (str): Маскированный email
            
        Returns:
            str: Сообщение о невозможности восстановления
        """
        return "Восстановление невозможно для стратегии USERNAME_VISIBLE"

    def _mask_synthetic(self, email: str) -> str:
        """Генерирует синтетический email."""
        return self.generator.generate(email)

    def mask(self, email: str) -> str:
        """
        Маскирует email согласно выбранной стратегии.
        
        Args:
            email (str): Email для маскирования
            
        Returns:
            str: Маскированный email
            
        Raises:
            ValueError: Если email не соответствует ожидаемому формату
        """
        if not self.validate(email):
            raise ValueError(f"Неверный формат email: {email}")

        if self.strategy == EmailMaskingStrategy.REVERSIBLE:
            return self._mask_reversible(email)
        elif self.strategy == EmailMaskingStrategy.DOMAIN_VISIBLE:
            return self._mask_domain_visible(email)
        elif self.strategy == EmailMaskingStrategy.USERNAME_VISIBLE:
            return self._mask_username_visible(email)
        elif self.strategy == EmailMaskingStrategy.SYNTHETIC:
            return self._mask_synthetic(email)
        else:
            raise ValueError(f"Неизвестная стратегия маскирования: {self.strategy}")

    def unmask(self, masked_email: str) -> str:
        """
        Восстанавливает оригинальный email из маскированного.
        
        Args:
            masked_email (str): Маскированный email
            
        Returns:
            str: Оригинальный email или сообщение о невозможности восстановления
        """
        if self.strategy == EmailMaskingStrategy.REVERSIBLE:
            return self._unmask_reversible(masked_email)
        elif self.strategy == EmailMaskingStrategy.SYNTHETIC:
            return self.generator.reverse(masked_email)
        elif self.strategy == EmailMaskingStrategy.DOMAIN_VISIBLE:
            return self._unmask_domain_visible(masked_email)
        elif self.strategy == EmailMaskingStrategy.USERNAME_VISIBLE:
            return self._unmask_username_visible(masked_email)
        else:
            raise ValueError(f"Неизвестная стратегия маскирования: {self.strategy}")

