"""Маскирование ФИО."""

import base64
from typing import Optional

from cryptography.fernet import Fernet

from ..base import DataMasker
from .strategies import NameMaskingStrategy
from ..generation.name_generator import NameGenerator


class NameMasker(DataMasker):
    """Класс для маскирования ФИО."""
    
    def __init__(self,
                 strategy: NameMaskingStrategy = NameMaskingStrategy.SYNTHETIC,
                 key: Optional[bytes] = None,
                 mapping_storage: Optional[dict] = None):
        """
        Инициализация маскировщика ФИО.
        
        Args:
            strategy: Стратегия маскирования
            key: Ключ для шифрования (для REVERSIBLE стратегии)
            mapping_storage: Хранилище маппингов (для SYNTHETIC стратегии)
        """
        self.strategy = strategy
        
        # Инициализация шифрования для обратимой стратегии
        if strategy == NameMaskingStrategy.REVERSIBLE:
            if key is None:
                key = Fernet.generate_key()
            self.fernet = Fernet(key)
            self.key = key
        
        # Инициализация генератора для синтетических данных
        if strategy == NameMaskingStrategy.SYNTHETIC:
            self.generator = NameGenerator(mapping_storage=mapping_storage)
        elif strategy == NameMaskingStrategy.PSEUDONYM:
            self.generator = NameGenerator(mapping_storage=mapping_storage)

    def validate(self, name: str) -> bool:
        """
        Проверяет, соответствует ли ФИО ожидаемому формату.
        
        Args:
            name (str): ФИО для проверки
            
        Returns:
            bool: True если ФИО валидное, False если нет
        """
        if not name:
            return False
        
        parts = name.strip().split()
        return len(parts) >= 1 and all(len(part) > 0 for part in parts)

    def _mask_reversible(self, name: str) -> str:
        """
        Маскирует ФИО с возможностью восстановления.
        Использует Fernet (симметричное шифрование) для обратимости.
        
        Args:
            name (str): ФИО для маскирования
            
        Returns:
            str: Зашифрованное ФИО в формате base64
        """
        encrypted = self.fernet.encrypt(name.encode())
        return base64.urlsafe_b64encode(encrypted).decode()

    def _unmask_reversible(self, masked_name: str) -> str:
        """
        Восстанавливает оригинальное ФИО из зашифрованного.
        
        Args:
            masked_name (str): Зашифрованное ФИО
            
        Returns:
            str: Оригинальное ФИО
        """
        encrypted = base64.urlsafe_b64decode(masked_name.encode())
        return self.fernet.decrypt(encrypted).decode()

    def _mask_initials_only(self, name: str) -> str:
        """
        Маскирует ФИО, оставляя только инициалы.
        
        Args:
            name (str): ФИО для маскирования
            
        Returns:
            str: ФИО с инициалами
        """
        parts = name.strip().split()
        if len(parts) >= 3:
            return f"{parts[0]} {parts[1][0]}. {parts[2][0]}."
        elif len(parts) == 2:
            return f"{parts[0]} {parts[1][0]}."
        else:
            return parts[0]

    def _unmask_initials_only(self, masked_name: str) -> str:
        """
        Восстанавливает оригинальное ФИО из маскированного.
        Для этой стратегии восстановление невозможно.
        
        Args:
            masked_name (str): Маскированное ФИО
            
        Returns:
            str: Сообщение о невозможности восстановления
        """
        return "Восстановление невозможно для стратегии INITIALS_ONLY"

    def _mask_pseudonym(self, name: str) -> str:
        """
        Генерирует детерминированный псевдоним.
        
        Args:
            name (str): ФИО для маскирования
            
        Returns:
            str: Псевдоним
        """
        return self.generator.generate(name)

    def _unmask_pseudonym(self, masked_name: str) -> str:
        """
        Восстанавливает оригинальное ФИО из псевдонима.
        
        Args:
            masked_name (str): Псевдоним
            
        Returns:
            str: Оригинальное ФИО
        """
        return self.generator.reverse(masked_name)

    def _mask_synthetic(self, name: str) -> str:
        """
        Генерирует правдоподобное синтетическое ФИО.
        
        Args:
            name (str): ФИО для маскирования
            
        Returns:
            str: Синтетическое ФИО
        """
        return self.generator.generate(name)

    def _unmask_synthetic(self, masked_name: str) -> str:
        """
        Восстанавливает оригинальное ФИО из синтетического.
        
        Args:
            masked_name (str): Синтетическое ФИО
            
        Returns:
            str: Оригинальное ФИО
        """
        return self.generator.reverse(masked_name)

    def mask(self, name: str) -> str:
        """
        Маскирует ФИО согласно выбранной стратегии.
        
        Args:
            name (str): ФИО для маскирования
            
        Returns:
            str: Замаскированное ФИО
            
        Raises:
            ValueError: Если ФИО не соответствует ожидаемому формату
        """
        if not self.validate(name):
            raise ValueError(f"Неверный формат ФИО: {name}")

        if self.strategy == NameMaskingStrategy.REVERSIBLE:
            return self._mask_reversible(name)
        elif self.strategy == NameMaskingStrategy.INITIALS_ONLY:
            return self._mask_initials_only(name)
        elif self.strategy == NameMaskingStrategy.PSEUDONYM:
            return self._mask_pseudonym(name)
        elif self.strategy == NameMaskingStrategy.SYNTHETIC:
            return self._mask_synthetic(name)
        else:
            raise ValueError(f"Неизвестная стратегия маскирования: {self.strategy}")

    def unmask(self, masked_name: str) -> str:
        """
        Восстанавливает оригинальное ФИО из замаскированного.
        
        Args:
            masked_name (str): Замаскированное ФИО
            
        Returns:
            str: Оригинальное ФИО или сообщение о невозможности восстановления
        """
        if self.strategy == NameMaskingStrategy.REVERSIBLE:
            return self._unmask_reversible(masked_name)
        elif self.strategy == NameMaskingStrategy.INITIALS_ONLY:
            return self._unmask_initials_only(masked_name)
        elif self.strategy == NameMaskingStrategy.PSEUDONYM:
            return self._unmask_pseudonym(masked_name)
        elif self.strategy == NameMaskingStrategy.SYNTHETIC:
            return self._unmask_synthetic(masked_name)
        else:
            raise ValueError(f"Неизвестная стратегия маскирования: {self.strategy}")

