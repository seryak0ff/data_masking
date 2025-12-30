"""Базовый абстрактный класс для хранилища маппингов."""

from abc import ABC, abstractmethod
from typing import Optional


class MappingStorage(ABC):
    """Абстрактный базовый класс для хранилища маппингов."""
    
    @abstractmethod
    def get(self, key: str) -> Optional[str]:
        """
        Получает значение по ключу.
        
        Args:
            key: Ключ для поиска
            
        Returns:
            Значение или None, если ключ не найден
        """
        pass
    
    @abstractmethod
    def set(self, key: str, value: str) -> None:
        """
        Сохраняет пару ключ-значение.
        
        Args:
            key: Ключ
            value: Значение
        """
        pass
    
    @abstractmethod
    def delete(self, key: str) -> None:
        """
        Удаляет пару ключ-значение.
        
        Args:
            key: Ключ для удаления
        """
        pass
    
    @abstractmethod
    def contains(self, key: str) -> bool:
        """
        Проверяет наличие ключа в хранилище.
        
        Args:
            key: Ключ для проверки
            
        Returns:
            True если ключ существует, False иначе
        """
        pass
    
    @abstractmethod
    def clear(self) -> None:
        """Очищает все маппинги из хранилища."""
        pass
    
    @abstractmethod
    def close(self) -> None:
        """Закрывает хранилище и освобождает ресурсы."""
        pass

