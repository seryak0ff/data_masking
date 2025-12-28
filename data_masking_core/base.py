"""Базовый абстрактный класс для маскирования данных."""

from abc import ABC, abstractmethod
from typing import Any


class DataMasker(ABC):
    """Абстрактный базовый класс для маскирования данных."""
    
    @abstractmethod
    def mask(self, data: Any) -> str:
        """
        Метод для маскирования данных.
        
        Args:
            data: Данные для маскирования
            
        Returns:
            str: Замаскированные данные
        """
        pass

    @abstractmethod
    def unmask(self, data: Any) -> str:
        """
        Метод для размаскирования данных.
        
        Args:
            data: Замаскированные данные
            
        Returns:
            str: Восстановленные данные
        """
        pass

    @abstractmethod
    def validate(self, data: Any) -> bool:
        """
        Метод для валидации данных перед маскированием.
        
        Args:
            data: Данные для проверки
            
        Returns:
            bool: True если данные валидны, False если нет
        """
        pass

