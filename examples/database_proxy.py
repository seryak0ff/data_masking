"""
Пример использования Database Proxy для автоматического маскирования данных.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from data_masking_core.integrations.sqlalchemy import DataMaskingProxy
from data_masking_core.masking.strategies import (
    PhoneMaskingStrategy,
    EmailMaskingStrategy,
    NameMaskingStrategy,
)

Base = declarative_base()


class User(Base):
    """Модель пользователя."""
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    full_name = Column(String)
    phone = Column(String)
    email = Column(String)


def example_database_proxy():
    """Пример использования Database Proxy."""
    
    # Создаём in-memory SQLite БД для примера
    engine = create_engine('sqlite:///:memory:', echo=True)
    Base.metadata.create_all(engine)
    
    # Конфигурация маскирования
    masking_config = {
        'users': {
            'full_name': {
                'strategy': 'SYNTHETIC',
                'data_type': 'name'
            },
            'phone': {
                'strategy': 'SYNTHETIC',
                'data_type': 'phone'
            },
            'email': {
                'strategy': 'SYNTHETIC',
                'data_type': 'email'
            }
        }
    }
    
    # Создаём прокси
    proxy = DataMaskingProxy(engine, masking_config)
    
    # Создаём сессию
    Session = sessionmaker(bind=engine)
    session = Session()
    
    # Создаём пользователя с оригинальными данными
    user = User(
        full_name="Иванов Иван Иванович",
        phone="+79123456789",
        email="ivanov@company.com"
    )
    
    print("Исходные данные:")
    print(f"  ФИО: {user.full_name}")
    print(f"  Телефон: {user.phone}")
    print(f"  Email: {user.email}\n")
    
    # Добавляем в сессию - данные автоматически маскируются
    session.add(user)
    session.commit()
    
    print("Данные после записи в БД (автоматически замаскированы):")
    print(f"  ФИО: {user.full_name}")
    print(f"  Телефон: {user.phone}")
    print(f"  Email: {user.email}\n")
    
    # Читаем из БД - данные автоматически размаскируются (если возможно)
    session.refresh(user)
    
    print("Данные после чтения из БД (автоматически размаскированы):")
    print(f"  ФИО: {user.full_name}")
    print(f"  Телефон: {user.phone}")
    print(f"  Email: {user.email}\n")
    
    session.close()


if __name__ == "__main__":
    example_database_proxy()

