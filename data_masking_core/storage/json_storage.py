"""JSON хранилище маппингов."""

import json
import os
from pathlib import Path
from typing import Optional

from .base import MappingStorage


class JSONMappingStorage(MappingStorage):
    """Хранилище маппингов в формате JSON."""
    
    def __init__(self, file_path: str):
        """
        Инициализация JSON хранилища.
        
        Args:
            file_path: Путь к JSON файлу для хранения маппингов
        """
        self.file_path = Path(file_path)
        self._data: dict = {}
        self._reverse_data: dict = {}
        self._load()
    
    def _load(self) -> None:
        """Загружает данные из JSON файла."""
        if self.file_path.exists():
            try:
                with open(self.file_path, 'r', encoding='utf-8') as f:
                    self._data = json.load(f)
                # Восстанавливаем обратный маппинг
                self._reverse_data = {v: k for k, v in self._data.items()}
            except (json.JSONDecodeError, IOError):
                self._data = {}
                self._reverse_data = {}
        else:
            # Создаем директорию, если её нет
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            self._data = {}
            self._reverse_data = {}
    
    def _save(self) -> None:
        """Сохраняет данные в JSON файл."""
        # Создаем директорию, если её нет
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self._data, f, ensure_ascii=False, indent=2)
    
    def get(self, key: str) -> Optional[str]:
        """Получает значение по ключу."""
        return self._data.get(key)
    
    def set(self, key: str, value: str) -> None:
        """Сохраняет пару ключ-значение."""
        # Удаляем старое обратное маппинг, если оно существует
        if key in self._data:
            old_value = self._data[key]
            if old_value in self._reverse_data:
                del self._reverse_data[old_value]
        
        self._data[key] = value
        self._reverse_data[value] = key
        self._save()
    
    def delete(self, key: str) -> None:
        """Удаляет пару ключ-значение."""
        if key in self._data:
            value = self._data[key]
            del self._data[key]
            if value in self._reverse_data:
                del self._reverse_data[value]
            self._save()
    
    def contains(self, key: str) -> bool:
        """Проверяет наличие ключа в хранилище."""
        return key in self._data
    
    def clear(self) -> None:
        """Очищает все маппинги из хранилища."""
        self._data.clear()
        self._reverse_data.clear()
        self._save()
    
    def close(self) -> None:
        """Закрывает хранилище и сохраняет данные."""
        self._save()
    
    def get_reverse(self, value: str) -> Optional[str]:
        """
        Получает оригинальный ключ по значению (для обратного маппинга).
        
        Args:
            value: Значение для поиска
            
        Returns:
            Оригинальный ключ или None
        """
        return self._reverse_data.get(value)

