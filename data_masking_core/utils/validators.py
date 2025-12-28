"""Валидаторы для различных типов данных."""

import re


def validate_phone(phone: str) -> bool:
    """
    Проверяет корректность номера телефона.
    
    Args:
        phone: Номер телефона для проверки
        
    Returns:
        bool: True если номер валидный
    """
    if not phone:
        return False
    
    cleaned = ''.join(c for c in phone if c.isdigit() or c == '+')
    pattern = r'^\+?[78]\d{10}$'
    return bool(re.match(pattern, cleaned))


def validate_email(email: str) -> bool:
    """
    Проверяет корректность email адреса.
    
    Args:
        email: Email для проверки
        
    Returns:
        bool: True если email валидный
    """
    if not email:
        return False
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_name(name: str) -> bool:
    """
    Проверяет корректность ФИО.
    
    Args:
        name: ФИО для проверки
        
    Returns:
        bool: True если ФИО валидное
    """
    if not name:
        return False
    
    parts = name.strip().split()
    return len(parts) >= 1 and all(len(part) > 0 for part in parts)

