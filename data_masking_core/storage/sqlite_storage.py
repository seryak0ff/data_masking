"""SQLite хранилище маппингов."""

import sqlite3
from pathlib import Path
from typing import Optional

from .base import MappingStorage


class SQLiteMappingStorage(MappingStorage):
    """Хранилище маппингов в базе данных SQLite."""
    
    def __init__(self, db_path: str, table_name: str = "mappings"):
        """
        Инициализация SQLite хранилища.
        
        Args:
            db_path: Путь к файлу базы данных SQLite
            table_name: Имя таблицы для хранения маппингов
        """
        self.db_path = Path(db_path)
        self.table_name = table_name
        self._connection: Optional[sqlite3.Connection] = None
        self._init_db()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Получает соединение с базой данных."""
        if self._connection is None:
            # Создаем директорию, если её нет
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._connection = sqlite3.connect(str(self.db_path))
            self._connection.row_factory = sqlite3.Row
        return self._connection
    
    def _init_db(self) -> None:
        """Инициализирует базу данных и создает таблицу, если её нет."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(f"""
            CREATE TABLE IF NOT EXISTS {self.table_name} (
                original_key TEXT PRIMARY KEY,
                synthetic_value TEXT NOT NULL,
                UNIQUE(synthetic_value)
            )
        """)
        
        # Создаем индекс для быстрого поиска по значению
        cursor.execute(f"""
            CREATE INDEX IF NOT EXISTS idx_synthetic_value 
            ON {self.table_name}(synthetic_value)
        """)
        
        conn.commit()
    
    def get(self, key: str) -> Optional[str]:
        """Получает значение по ключу."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            f"SELECT synthetic_value FROM {self.table_name} WHERE original_key = ?",
            (key,)
        )
        row = cursor.fetchone()
        return row[0] if row else None
    
    def set(self, key: str, value: str) -> None:
        """Сохраняет пару ключ-значение."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Используем INSERT OR REPLACE для обновления существующих записей
        cursor.execute(
            f"""
            INSERT OR REPLACE INTO {self.table_name} (original_key, synthetic_value)
            VALUES (?, ?)
            """,
            (key, value)
        )
        conn.commit()
    
    def delete(self, key: str) -> None:
        """Удаляет пару ключ-значение."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            f"DELETE FROM {self.table_name} WHERE original_key = ?",
            (key,)
        )
        conn.commit()
    
    def contains(self, key: str) -> bool:
        """Проверяет наличие ключа в хранилище."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            f"SELECT 1 FROM {self.table_name} WHERE original_key = ? LIMIT 1",
            (key,)
        )
        return cursor.fetchone() is not None
    
    def clear(self) -> None:
        """Очищает все маппинги из хранилища."""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(f"DELETE FROM {self.table_name}")
        conn.commit()
    
    def close(self) -> None:
        """Закрывает хранилище и освобождает ресурсы."""
        if self._connection:
            self._connection.close()
            self._connection = None
    
    def get_reverse(self, value: str) -> Optional[str]:
        """
        Получает оригинальный ключ по значению (для обратного маппинга).
        
        Args:
            value: Значение для поиска
            
        Returns:
            Оригинальный ключ или None
        """
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            f"SELECT original_key FROM {self.table_name} WHERE synthetic_value = ?",
            (value,)
        )
        row = cursor.fetchone()
        return row[0] if row else None
    
    def __enter__(self):
        """Поддержка контекстного менеджера."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Поддержка контекстного менеджера."""
        self.close()

