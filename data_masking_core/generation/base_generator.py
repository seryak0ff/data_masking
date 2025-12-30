"""Базовый класс для генерации синтетических данных."""

import hashlib
from abc import ABC, abstractmethod
from typing import Dict, Optional, Union

from ..storage.base import MappingStorage
from ..storage.json_storage import JSONMappingStorage


class BaseGenerator(ABC):
    """Базовый класс для детерминированной генерации синтетических данных."""
    
    def __init__(self, mapping_storage: Optional[Union[MappingStorage, Dict[str, str]]] = None):
        """
        Инициализация генератора.
        
        Args:
            mapping_storage: Хранилище маппингов оригинал -> синтетический.
                           Может быть:
                           - MappingStorage (постоянное хранилище)
                           - Dict[str, str] (in-memory словарь для обратной совместимости)
                           - None (создается in-memory словарь)
        """
        if mapping_storage is None:
            # Используем in-memory словарь по умолчанию
            self.mapping_storage = {}
            self._is_dict_storage = True
        elif isinstance(mapping_storage, dict):
            # Обратная совместимость с dict
            self.mapping_storage = mapping_storage
            self._is_dict_storage = True
        elif isinstance(mapping_storage, MappingStorage):
            # Используем постоянное хранилище
            self.mapping_storage = mapping_storage
            self._is_dict_storage = False
        else:
            raise TypeError(
                f"mapping_storage должен быть MappingStorage или Dict, "
                f"получен {type(mapping_storage)}"
            )
        
        # Для dict хранилища создаем обратный маппинг
        if self._is_dict_storage:
            self.reverse_mapping = {v: k for k, v in self.mapping_storage.items()}
        else:
            self.reverse_mapping = None
    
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
        if self._is_dict_storage:
            # Работа с dict хранилищем
            if original in self.mapping_storage:
                return self.mapping_storage[original]
            
            synthetic = self._generate_synthetic(original)
            self.mapping_storage[original] = synthetic
            self.reverse_mapping[synthetic] = original
            return synthetic
        else:
            # Работа с постоянным хранилищем
            existing = self.mapping_storage.get(original)
            if existing is not None:
                return existing
            
            synthetic = self._generate_synthetic(original)
            self.mapping_storage.set(original, synthetic)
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
        if self._is_dict_storage:
            # Работа с dict хранилищем
            if synthetic in self.reverse_mapping:
                return self.reverse_mapping[synthetic]
        else:
            # Работа с постоянным хранилищем
            if hasattr(self.mapping_storage, 'get_reverse'):
                original = self.mapping_storage.get_reverse(synthetic)
                if original is not None:
                    return original
        
        return "Восстановление невозможно: маппинг не найден"

