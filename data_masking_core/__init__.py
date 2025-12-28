"""
Data Masking Core Library

Профессиональная библиотека для обезличивания персональных данных
с поддержкой генерации правдоподобных синтетических данных и обратимости.
"""

__version__ = "0.1.0"

from .base import DataMasker
from .masking.strategies import (
    PhoneMaskingStrategy,
    EmailMaskingStrategy,
    NameMaskingStrategy,
)
from .masking.phone import PhoneNumberMasker
from .masking.email import EmailMasker
from .masking.name import NameMasker

__all__ = [
    "DataMasker",
    "PhoneMaskingStrategy",
    "EmailMaskingStrategy",
    "NameMaskingStrategy",
    "PhoneNumberMasker",
    "EmailMasker",
    "NameMasker",
]

