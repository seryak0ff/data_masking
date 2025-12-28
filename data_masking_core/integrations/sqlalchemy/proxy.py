"""
Прокси-слой для автоматического маскирования данных при работе с SQLAlchemy.
"""

from typing import Dict, Optional, Any
from sqlalchemy import event, Engine
from sqlalchemy.orm import Session

from ...masking.phone import PhoneNumberMasker
from ...masking.email import EmailMasker
from ...masking.name import NameMasker
from ...masking.strategies import (
    PhoneMaskingStrategy,
    EmailMaskingStrategy,
    NameMaskingStrategy,
)
from cryptography.fernet import Fernet


class DataMaskingProxy:
    """
    Прокси-слой для автоматического маскирования/размаскирования данных
    при работе с SQLAlchemy.
    """
    
    def __init__(self, engine: Engine, masking_config: Dict[str, Dict[str, Dict[str, Any]]]):
        """
        Инициализация прокси.
        
        Args:
            engine: SQLAlchemy engine
            masking_config: Конфигурация маскирования
                {
                    'table_name': {
                        'column_name': {
                            'strategy': 'SYNTHETIC',
                            'data_type': 'phone',  # phone, email, name
                            'key': None  # для REVERSIBLE стратегии
                        }
                    }
                }
        """
        self.engine = engine
        self.masking_config = masking_config
        self.maskers = {}
        
        # Инициализация маскировщиков для каждой таблицы и столбца
        self._initialize_maskers()
        
        # Регистрация событий SQLAlchemy
        self._register_events()
    
    def _initialize_maskers(self):
        """Инициализирует маскировщики для всех настроенных таблиц и столбцов."""
        for table_name, columns in self.masking_config.items():
            self.maskers[table_name] = {}
            for column_name, config in columns.items():
                data_type = config.get('data_type', 'phone')
                strategy_name = config.get('strategy', 'SYNTHETIC')
                key = config.get('key')
                
                if data_type == 'phone':
                    strategy = PhoneMaskingStrategy[strategy_name.upper()]
                    masker = PhoneNumberMasker(strategy=strategy)
                elif data_type == 'email':
                    strategy = EmailMaskingStrategy[strategy_name.upper()]
                    masker = EmailMasker(strategy=strategy, key=key)
                elif data_type == 'name':
                    strategy = NameMaskingStrategy[strategy_name.upper()]
                    masker = NameMasker(strategy=strategy, key=key)
                else:
                    raise ValueError(f"Неизвестный тип данных: {data_type}")
                
                self.maskers[table_name][column_name] = masker
    
    def _register_events(self):
        """Регистрирует события SQLAlchemy для автоматического маскирования."""
        
        @event.listens_for(Session, "before_flush")
        def before_flush(session, flush_context, instances):
            """Маскирует данные перед записью в БД."""
            for instance in session.new:
                self._mask_instance(instance)
        
        @event.listens_for(Session, "after_load")
        def after_load(target, context):
            """Размаскирует данные после чтения из БД."""
            self._unmask_instance(target)
    
    def _mask_instance(self, instance: Any):
        """Маскирует поля объекта перед записью в БД."""
        table_name = instance.__tablename__
        
        if table_name not in self.masking_config:
            return
        
        for column_name, masker in self.maskers[table_name].items():
            if hasattr(instance, column_name):
                original_value = getattr(instance, column_name)
                if original_value:
                    try:
                        masked_value = masker.mask(str(original_value))
                        setattr(instance, column_name, masked_value)
                    except (ValueError, AttributeError) as e:
                        # Логируем ошибку, но не прерываем выполнение
                        print(f"Ошибка маскирования {table_name}.{column_name}: {e}")
    
    def _unmask_instance(self, instance: Any):
        """Размаскирует поля объекта после чтения из БД."""
        table_name = instance.__tablename__
        
        if table_name not in self.masking_config:
            return
        
        for column_name, masker in self.maskers[table_name].items():
            if hasattr(instance, column_name):
                masked_value = getattr(instance, column_name)
                if masked_value:
                    try:
                        original_value = masker.unmask(str(masked_value))
                        # Проверяем, что восстановление возможно
                        if not original_value.startswith("Восстановление невозможно"):
                            setattr(instance, column_name, original_value)
                    except (ValueError, AttributeError) as e:
                        # Логируем ошибку, но не прерываем выполнение
                        print(f"Ошибка размаскирования {table_name}.{column_name}: {e}")

