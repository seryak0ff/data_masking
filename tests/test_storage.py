"""Тесты для хранилищ маппингов."""

import pytest
import tempfile
import os
from pathlib import Path

from data_masking_core import JSONMappingStorage, SQLiteMappingStorage


class TestJSONStorage:
    """Тесты JSON хранилища."""
    
    def test_set_and_get(self):
        """Тест сохранения и получения значения."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            storage_path = f.name
        
        try:
            storage = JSONMappingStorage(storage_path)
            storage.set("key1", "value1")
            
            assert storage.get("key1") == "value1"
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_persistence(self):
        """Тест сохранения данных между сессиями."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            storage_path = f.name
        
        try:
            # Первая сессия
            storage1 = JSONMappingStorage(storage_path)
            storage1.set("key1", "value1")
            storage1.set("key2", "value2")
            storage1.close()
            
            # Вторая сессия
            storage2 = JSONMappingStorage(storage_path)
            assert storage2.get("key1") == "value1"
            assert storage2.get("key2") == "value2"
            storage2.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_delete(self):
        """Тест удаления значения."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            storage_path = f.name
        
        try:
            storage = JSONMappingStorage(storage_path)
            storage.set("key1", "value1")
            storage.delete("key1")
            
            assert storage.get("key1") is None
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_contains(self):
        """Тест проверки наличия ключа."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            storage_path = f.name
        
        try:
            storage = JSONMappingStorage(storage_path)
            storage.set("key1", "value1")
            
            assert storage.contains("key1")
            assert not storage.contains("key2")
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_clear(self):
        """Тест очистки хранилища."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            storage_path = f.name
        
        try:
            storage = JSONMappingStorage(storage_path)
            storage.set("key1", "value1")
            storage.set("key2", "value2")
            storage.clear()
            
            assert storage.get("key1") is None
            assert storage.get("key2") is None
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_reverse_mapping(self):
        """Тест обратного маппинга."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            storage_path = f.name
        
        try:
            storage = JSONMappingStorage(storage_path)
            storage.set("original", "synthetic")
            
            assert storage.get_reverse("synthetic") == "original"
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)


class TestSQLiteStorage:
    """Тесты SQLite хранилища."""
    
    def test_set_and_get(self):
        """Тест сохранения и получения значения."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            storage_path = f.name
        
        try:
            storage = SQLiteMappingStorage(storage_path)
            storage.set("key1", "value1")
            
            assert storage.get("key1") == "value1"
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_persistence(self):
        """Тест сохранения данных между сессиями."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            storage_path = f.name
        
        try:
            # Первая сессия
            storage1 = SQLiteMappingStorage(storage_path)
            storage1.set("key1", "value1")
            storage1.set("key2", "value2")
            storage1.close()
            
            # Вторая сессия
            storage2 = SQLiteMappingStorage(storage_path)
            assert storage2.get("key1") == "value1"
            assert storage2.get("key2") == "value2"
            storage2.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_delete(self):
        """Тест удаления значения."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            storage_path = f.name
        
        try:
            storage = SQLiteMappingStorage(storage_path)
            storage.set("key1", "value1")
            storage.delete("key1")
            
            assert storage.get("key1") is None
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_contains(self):
        """Тест проверки наличия ключа."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            storage_path = f.name
        
        try:
            storage = SQLiteMappingStorage(storage_path)
            storage.set("key1", "value1")
            
            assert storage.contains("key1")
            assert not storage.contains("key2")
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_clear(self):
        """Тест очистки хранилища."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            storage_path = f.name
        
        try:
            storage = SQLiteMappingStorage(storage_path)
            storage.set("key1", "value1")
            storage.set("key2", "value2")
            storage.clear()
            
            assert storage.get("key1") is None
            assert storage.get("key2") is None
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_reverse_mapping(self):
        """Тест обратного маппинга."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            storage_path = f.name
        
        try:
            storage = SQLiteMappingStorage(storage_path)
            storage.set("original", "synthetic")
            
            assert storage.get_reverse("synthetic") == "original"
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_context_manager(self):
        """Тест использования как контекстного менеджера."""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            storage_path = f.name
        
        try:
            with SQLiteMappingStorage(storage_path) as storage:
                storage.set("key1", "value1")
                assert storage.get("key1") == "value1"
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)


class TestStorageWithGenerators:
    """Тесты интеграции хранилищ с генераторами."""
    
    def test_generator_with_json_storage(self):
        """Тест генератора с JSON хранилищем."""
        from data_masking_core.generation import NameGenerator
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            storage_path = f.name
        
        try:
            storage = JSONMappingStorage(storage_path)
            generator = NameGenerator(mapping_storage=storage)
            
            name = "Иванов Иван Иванович"
            synthetic = generator.generate(name)
            
            # Проверяем что маппинг сохранён
            assert storage.get(name) == synthetic
            
            # Проверяем обратимость
            reversed_name = generator.reverse(synthetic)
            assert reversed_name == name
            
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)
    
    def test_generator_with_sqlite_storage(self):
        """Тест генератора с SQLite хранилищем."""
        from data_masking_core.generation import EmailGenerator
        
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.db') as f:
            storage_path = f.name
        
        try:
            storage = SQLiteMappingStorage(storage_path)
            generator = EmailGenerator(mapping_storage=storage)
            
            email = "test@example.com"
            synthetic = generator.generate(email)
            
            # Проверяем что маппинг сохранён
            assert storage.get(email) == synthetic
            
            # Проверяем обратимость
            reversed_email = generator.reverse(synthetic)
            assert reversed_email == email
            
            storage.close()
        finally:
            if os.path.exists(storage_path):
                os.remove(storage_path)

