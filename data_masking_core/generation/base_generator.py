"""Базовый класс для генерации синтетических данных."""

import hashlib
from abc import ABC, abstractmethod
from typing import Dict, Optional


class BaseGenerator(ABC):
    """Базовый класс для детерминированной генерации синтетических данных."""
    
    def __init__(self, mapping_storage: Optional[Dict[str, str]] = None):
        """
        Инициализация генератора.
        
        Args:
            mapping_storage: Хранилище маппингов оригинал -> синтетический
                           Если None, используется in-memory словарь
        """
        self.mapping_storage = mapping_storage if mapping_storage is not None else {}
        self.reverse_mapping = {}  # синтетический -> оригинальный
    
    def _generate_deterministic_index(self, value: str, options_count: int) -> int:
        """
        Генерирует детерминированный индекс из списка опций на основе хеша значения.
        
        Args:
            value: Оригинальное значение
            options_count: Количество доступных опций
            
        Returns:
            int: Индекс в диапазоне [0, options_count)
        """
        hash_value = hashlib.sha256(value.encode('utf-8')).hexdigest()
        return int(hash_value[:8], 16) % options_count
    
    def _get_or_create_mapping(self, original: str) -> str:
        """
        Получает существующий маппинг или создаёт новый.
        
        Args:
            original: Оригинальное значение
            
        Returns:
            str: Синтетическое значение
        """
        if original in self.mapping_storage:
            return self.mapping_storage[original]
        
        synthetic = self._generate_synthetic(original)
        self.mapping_storage[original] = synthetic
        self.reverse_mapping[synthetic] = original
        return synthetic
    
    @abstractmethod
    def _generate_synthetic(self, original: str) -> str:
        """
        Генерирует синтетическое значение на основе оригинального.
        
        Args:
            original: Оригинальное значение
            
        Returns:
            str: Синтетическое значение
        """
        pass
    
    def generate(self, original: str) -> str:
        """
        Генерирует синтетическое значение (детерминированно).
        
        Args:
            original: Оригинальное значение
            
        Returns:
            str: Синтетическое значение
        """
        return self._get_or_create_mapping(original)
    
    def reverse(self, synthetic: str) -> str:
        """
        Восстанавливает оригинальное значение из синтетического.
        
        Args:
            synthetic: Синтетическое значение
            
        Returns:
            str: Оригинальное значение или сообщение об ошибке
        """
        if synthetic in self.reverse_mapping:
            return self.reverse_mapping[synthetic]
        return "Восстановление невозможно: маппинг не найден"

