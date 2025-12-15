from abc import ABC, abstractmethod
import re
from typing import Any, Literal, Tuple
from enum import Enum
import base64
from cryptography.fernet import Fernet


class DataMasker(ABC):
    """Абстрактный базовый класс для маскирования данных."""
    
    @abstractmethod
    def mask(self, data: Any) -> str:
        """Метод для маскирования данных."""
        pass

    @abstractmethod
    def unmask(self, data: Any) -> str:
        """Метод для размаскирования данных."""
        pass

    @abstractmethod
    def validate(self, data: Any) -> bool:
        """Метод для валидации данных перед маскированием."""
        pass


class PhoneMaskingStrategy(Enum):
    """Стратегии маскирования телефонных номеров."""
    FIRST_LAST = "first_last"  # Первые и последние цифры
    FIRST_THREE = "first_three"  # Первые три цифры
    LAST_THREE = "last_three"  # Последние три цифры
    ALTERNATING = "alternating"  # Чередование видимых и скрытых цифр
    CUSTOM = "custom"  # Пользовательская маска


class PhoneNumberMasker(DataMasker):
    """Класс для маскирования телефонных номеров."""
    
    def __init__(self, 
                 strategy: PhoneMaskingStrategy = PhoneMaskingStrategy.FIRST_LAST,
                 mask_char: str = '*',
                 visible_chars: int = 2):
        """
        Инициализация маскировщика телефонных номеров.
        
        Args:
            strategy: Стратегия маскирования
            mask_char: Символ для маскирования
            visible_chars: Количество видимых символов (для некоторых стратегий)
        """
        self.strategy = strategy
        self.mask_char = mask_char
        self.visible_chars = visible_chars
        # Паттерн для российских мобильных номеров: +7XXXXXXXXXX или 8XXXXXXXXXX
        self.phone_pattern = r'^\+?[78]\d{10}$'

    def validate(self, phone: str) -> bool:
        """
        Проверяет, соответствует ли номер телефона ожидаемому формату.
        
        Args:
            phone (str): Номер телефона для проверки
            
        Returns:
            bool: True если номер валидный, False если нет
        """
        if not phone:
            return False
        
        # Убираем все не цифровые символы кроме +
        cleaned_phone = ''.join(c for c in phone if c.isdigit() or c == '+')
        return bool(re.match(self.phone_pattern, cleaned_phone))

    def _mask_first_last(self, number: str) -> str:
        """Маскирует номер, оставляя первые и последние цифры."""
        return f"{number[:self.visible_chars]}{self.mask_char * (len(number) - 2 * self.visible_chars)}{number[-self.visible_chars:]}"

    def _mask_first_three(self, number: str) -> str:
        """Маскирует номер, оставляя первые три цифры."""
        return f"{number[:3]}{self.mask_char * (len(number) - 3)}"

    def _mask_last_three(self, number: str) -> str:
        """Маскирует номер, оставляя последние три цифры."""
        return f"{self.mask_char * (len(number) - 3)}{number[-3:]}"

    def _mask_alternating(self, number: str) -> str:
        """Маскирует номер, чередуя видимые и скрытые цифры."""
        result = []
        for i, char in enumerate(number):
            if i % 2 == 0:
                result.append(char)
            else:
                result.append(self.mask_char)
        return ''.join(result)

    def mask(self, phone: str) -> str:
        """
        Маскирует номер телефона согласно выбранной стратегии.
        
        Args:
            phone (str): Номер телефона для маскирования
            
        Returns:
            str: Маскированный номер телефона
            
        Raises:
            ValueError: Если номер телефона не соответствует ожидаемому формату
        """
        if not self.validate(phone):
            raise ValueError(f"Неверный формат номера телефона: {phone}")

        # Очищаем номер от всех символов кроме цифр и +
        cleaned_phone = ''.join(c for c in phone if c.isdigit() or c == '+')
        
        # Определяем, начинается ли номер с +7
        prefix = cleaned_phone[:2] if cleaned_phone.startswith('+') else cleaned_phone[0]
        
        # Получаем основную часть номера (10 цифр)
        main_number = cleaned_phone[-10:]
        
        # Применяем выбранную стратегию маскирования
        if self.strategy == PhoneMaskingStrategy.FIRST_LAST:
            masked_number = self._mask_first_last(main_number)
        elif self.strategy == PhoneMaskingStrategy.FIRST_THREE:
            masked_number = self._mask_first_three(main_number)
        elif self.strategy == PhoneMaskingStrategy.LAST_THREE:
            masked_number = self._mask_last_three(main_number)
        elif self.strategy == PhoneMaskingStrategy.ALTERNATING:
            masked_number = self._mask_alternating(main_number)
        else:
            raise ValueError(f"Неизвестная стратегия маскирования: {self.strategy}")
        
        # Собираем номер обратно с префиксом
        return f"{prefix}{masked_number}"

    def unmask(self, masked_phone: str) -> str:
        """
        Восстанавливает оригинальный номер телефона.
        Для телефонных номеров восстановление невозможно.
        
        Args:
            masked_phone (str): Замаскированный номер телефона
            
        Returns:
            str: Сообщение о невозможности восстановления
        """
        return "Восстановление невозможно для телефонных номеров"


def mask_employee_phone(employee: dict, 
                       strategy: PhoneMaskingStrategy = PhoneMaskingStrategy.FIRST_LAST,
                       mask_char: str = '*',
                       visible_chars: int = 2) -> dict:
    """
    Маскирует телефонный номер сотрудника в словаре.
    
    Args:
        employee (dict): Словарь с данными сотрудника
        strategy (PhoneMaskingStrategy): Стратегия маскирования
        mask_char (str): Символ для маскирования
        visible_chars (int): Количество видимых символов (для некоторых стратегий)
        
    Returns:
        dict: Словарь с замаскированным номером телефона
    """
    phone_masker = PhoneNumberMasker(strategy=strategy, mask_char=mask_char, visible_chars=visible_chars)
    masked_employee = employee.copy()
    
    if 'phone' in masked_employee:
        try:
            masked_employee['phone'] = phone_masker.mask(masked_employee['phone'])
        except ValueError as e:
            print(f"Ошибка маскирования телефона: {e}")
    
    return masked_employee


class EmailMaskingStrategy(Enum):
    """Стратегии маскирования email адресов."""
    REVERSIBLE = "reversible"  # Обратимое шифрование
    DOMAIN_VISIBLE = "domain_visible"  # Видимый домен
    USERNAME_VISIBLE = "username_visible"  # Видимое имя пользователя
    CUSTOM = "custom"  # Пользовательская маска


class EmailMasker(DataMasker):
    """Класс для маскирования email адресов."""
    
    def __init__(self, 
                 strategy: EmailMaskingStrategy = EmailMaskingStrategy.REVERSIBLE,
                 mask_char: str = '*',
                 key: bytes = None):
        """
        Инициализация маскировщика email адресов.
        
        Args:
            strategy: Стратегия маскирования
            mask_char: Символ для маскирования
            key: Ключ для шифрования (для REVERSIBLE стратегии)
        """
        self.strategy = strategy
        self.mask_char = mask_char
        self.email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        # Инициализация шифрования для обратимой стратегии
        if strategy == EmailMaskingStrategy.REVERSIBLE:
            if key is None:
                key = Fernet.generate_key()
            self.fernet = Fernet(key)

    def validate(self, email: str) -> bool:
        """
        Проверяет, соответствует ли email ожидаемому формату.
        
        Args:
            email (str): Email для проверки
            
        Returns:
            bool: True если email валидный, False если нет
        """
        if not email:
            return False
        return bool(re.match(self.email_pattern, email))

    def _mask_reversible(self, email: str) -> str:
        """
        Маскирует email с возможностью восстановления.
        Использует Fernet (симметричное шифрование) для обратимости.
        
        Args:
            email (str): Email для маскирования
            
        Returns:
            str: Зашифрованный email в формате base64
        """
        encrypted = self.fernet.encrypt(email.encode())
        return base64.urlsafe_b64encode(encrypted).decode()

    def _unmask_reversible(self, masked_email: str) -> str:
        """
        Восстанавливает оригинальный email из зашифрованного.
        
        Args:
            masked_email (str): Зашифрованный email
            
        Returns:
            str: Оригинальный email
        """
        encrypted = base64.urlsafe_b64decode(masked_email.encode())
        return self.fernet.decrypt(encrypted).decode()

    def _mask_domain_visible(self, email: str) -> str:
        """
        Маскирует email, оставляя видимым только домен.
        
        Args:
            email (str): Email для маскирования
            
        Returns:
            str: Маскированный email
        """
        username, domain = email.split('@')
        masked_username = self.mask_char * len(username)
        return f"{masked_username}@{domain}"

    def _unmask_domain_visible(self, masked_email: str) -> str:
        """
        Восстанавливает оригинальный email из маскированного.
        Для этой стратегии восстановление невозможно.
        
        Args:
            masked_email (str): Маскированный email
            
        Returns:
            str: Сообщение о невозможности восстановления
        """
        return "Восстановление невозможно для стратегии DOMAIN_VISIBLE"

    def _mask_username_visible(self, email: str) -> str:
        """
        Маскирует email, оставляя видимым только имя пользователя.
        
        Args:
            email (str): Email для маскирования
            
        Returns:
            str: Маскированный email
        """
        username, domain = email.split('@')
        masked_domain = self.mask_char * len(domain)
        return f"{username}@{masked_domain}"

    def _unmask_username_visible(self, masked_email: str) -> str:
        """
        Восстанавливает оригинальный email из маскированного.
        Для этой стратегии восстановление невозможно.
        
        Args:
            masked_email (str): Маскированный email
            
        Returns:
            str: Сообщение о невозможности восстановления
        """
        return "Восстановление невозможно для стратегии USERNAME_VISIBLE"

    def mask(self, email: str) -> str:
        """
        Маскирует email согласно выбранной стратегии.
        
        Args:
            email (str): Email для маскирования
            
        Returns:
            str: Маскированный email
            
        Raises:
            ValueError: Если email не соответствует ожидаемому формату
        """
        if not self.validate(email):
            raise ValueError(f"Неверный формат email: {email}")

        if self.strategy == EmailMaskingStrategy.REVERSIBLE:
            return self._mask_reversible(email)
        elif self.strategy == EmailMaskingStrategy.DOMAIN_VISIBLE:
            return self._mask_domain_visible(email)
        elif self.strategy == EmailMaskingStrategy.USERNAME_VISIBLE:
            return self._mask_username_visible(email)
        else:
            raise ValueError(f"Неизвестная стратегия маскирования: {self.strategy}")

    def unmask(self, masked_email: str) -> str:
        """
        Восстанавливает оригинальный email из маскированного.
        
        Args:
            masked_email (str): Маскированный email
            
        Returns:
            str: Оригинальный email или сообщение о невозможности восстановления
        """
        if self.strategy == EmailMaskingStrategy.REVERSIBLE:
            return self._unmask_reversible(masked_email)
        elif self.strategy == EmailMaskingStrategy.DOMAIN_VISIBLE:
            return self._unmask_domain_visible(masked_email)
        elif self.strategy == EmailMaskingStrategy.USERNAME_VISIBLE:
            return self._unmask_username_visible(masked_email)
        else:
            raise ValueError(f"Неизвестная стратегия маскирования: {self.strategy}")


def mask_employee_email(employee: dict, 
                       strategy: EmailMaskingStrategy = EmailMaskingStrategy.REVERSIBLE,
                       mask_char: str = '*',
                       key: bytes = None) -> dict:
    """
    Маскирует email сотрудника в словаре.
    
    Args:
        employee (dict): Словарь с данными сотрудника
        strategy (EmailMaskingStrategy): Стратегия маскирования
        mask_char (str): Символ для маскирования
        key (bytes): Ключ для шифрования (для REVERSIBLE стратегии)
        
    Returns:
        dict: Словарь с замаскированным email
    """
    email_masker = EmailMasker(strategy=strategy, mask_char=mask_char, key=key)
    masked_employee = employee.copy()
    
    if 'email' in masked_employee:
        try:
            masked_employee['email'] = email_masker.mask(masked_employee['email'])
        except ValueError as e:
            print(f"Ошибка маскирования email: {e}")
    
    return masked_employee 