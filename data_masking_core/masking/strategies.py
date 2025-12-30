"""Стратегии маскирования данных."""

from enum import Enum


class PhoneMaskingStrategy(Enum):
    """Стратегии маскирования телефонных номеров."""
    FIRST_LAST = "first_last"  # Первые и последние цифры
    FIRST_THREE = "first_three"  # Первые три цифры
    LAST_THREE = "last_three"  # Последние три цифры
    ALTERNATING = "alternating"  # Чередование видимых и скрытых цифр
    SYNTHETIC = "synthetic"  # Генерация синтетического номера
    CUSTOM = "custom"  # Пользовательская маска


class EmailMaskingStrategy(Enum):
    """Стратегии маскирования email адресов."""
    REVERSIBLE = "reversible"  # Обратимое шифрование
    DOMAIN_VISIBLE = "domain_visible"  # Видимый домен
    USERNAME_VISIBLE = "username_visible"  # Видимое имя пользователя
    SYNTHETIC = "synthetic"  # Генерация синтетического email
    FPE = "fpe"  # Format-Preserving Encryption
    CUSTOM = "custom"  # Пользовательская маска


class NameMaskingStrategy(Enum):
    """Стратегии маскирования ФИО."""
    REVERSIBLE = "reversible"  # Обратимое шифрование
    INITIALS_ONLY = "initials_only"  # Только инициалы
    PSEUDONYM = "pseudonym"  # Детерминированный псевдоним
    SYNTHETIC = "synthetic"  # Генерация правдоподобного ФИО
    CUSTOM = "custom"  # Пользовательская маска

