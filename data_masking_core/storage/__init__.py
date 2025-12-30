"""Модуль для постоянного хранилища маппингов."""

from .base import MappingStorage
from .json_storage import JSONMappingStorage
from .sqlite_storage import SQLiteMappingStorage

__all__ = [
    "MappingStorage",
    "JSONMappingStorage",
    "SQLiteMappingStorage",
]

