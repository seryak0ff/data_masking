"""Модуль генерации синтетических данных."""

from .base_generator import BaseGenerator
from .name_generator import NameGenerator
from .email_generator import EmailGenerator
from .phone_generator import PhoneGenerator
from .coordinated_generator import CoordinatedGenerator

__all__ = [
    "BaseGenerator",
    "NameGenerator",
    "EmailGenerator",
    "PhoneGenerator",
    "CoordinatedGenerator",
]

from .base_generator import BaseGenerator
from .name_generator import NameGenerator
from .phone_generator import PhoneGenerator
from .email_generator import EmailGenerator

__all__ = [
    "BaseGenerator",
    "NameGenerator",
    "PhoneGenerator",
    "EmailGenerator",
]

