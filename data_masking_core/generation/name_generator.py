"""Генератор синтетических ФИО."""

import hashlib
from typing import Dict, Optional

from faker import Faker

from .base_generator import BaseGenerator


class NameGenerator(BaseGenerator):
    """Генератор правдоподобных ФИО с использованием Faker."""
    
    # Популярные современные русские имена (мужские)
    POPULAR_MALE_NAMES = [
        "Александр", "Дмитрий", "Максим", "Сергей", "Андрей",
        "Алексей", "Артём", "Илья", "Кирилл", "Михаил",
        "Никита", "Матвей", "Роман", "Егор", "Иван",
        "Денис", "Евгений", "Тимофей", "Владислав", "Павел",
        "Николай", "Олег", "Виктор", "Антон", "Константин",
        "Даниил", "Артур", "Семён", "Владимир", "Станислав",
    ]
    
    # Популярные современные русские имена (женские)
    POPULAR_FEMALE_NAMES = [
        "Анна", "Мария", "Елена", "Наталья", "Ольга",
        "Татьяна", "Ирина", "Екатерина", "Светлана", "Юлия",
        "Анастасия", "Дарья", "Евгения", "Ксения", "Алина",
        "Полина", "Виктория", "София", "Александра", "Валерия",
        "Марина", "Вера", "Надежда", "Любовь", "Людмила",
        "Варвара", "Кристина", "Диана", "Маргарита", "Вероника",
    ]
    
    def __init__(self, mapping_storage: Optional[Dict[str, str]] = None, locale: str = 'ru_RU'):
        """
        Инициализация генератора ФИО.
        
        Args:
            mapping_storage: Хранилище маппингов
            locale: Локаль для Faker (по умолчанию ru_RU)
        """
        super().__init__(mapping_storage)
        self.locale = locale
        # Faker будет создаваться с детерминированным seed для каждого значения
    
    def _parse_name(self, full_name: str) -> tuple:
        """
        Парсит ФИО на компоненты.
        
        Args:
            full_name: Полное ФИО
            
        Returns:
            tuple: (фамилия, имя, отчество)
        """
        parts = full_name.strip().split()
        if len(parts) >= 3:
            return parts[0], parts[1], parts[2]
        elif len(parts) == 2:
            return parts[0], parts[1], ""
        else:
            return parts[0], "", ""
    
    def _detect_gender(self, name: str, patronymic: str) -> str:
        """
        Определяет пол по имени и отчеству.
        
        Args:
            name: Имя
            patronymic: Отчество
            
        Returns:
            str: 'male' или 'female'
        """
        # Простая эвристика: проверяем окончание отчества
        if patronymic:
            if patronymic.endswith('ич') or patronymic.endswith('ович') or patronymic.endswith('евич'):
                return 'male'
            elif patronymic.endswith('на') or patronymic.endswith('овна') or patronymic.endswith('евна'):
                return 'female'
        
        # Если отчества нет, используем Faker для определения пола по имени
        if name:
            # Создаем временный Faker для проверки
            fake_male = Faker(self.locale)
            fake_female = Faker(self.locale)
            Faker.seed(42)  # Фиксированный seed для проверки
            
            # Проверяем, является ли имя мужским или женским
            # Это простая эвристика - в реальности можно использовать более сложную логику
            # По умолчанию считаем мужским
            return 'male'
        
        # По умолчанию мужской
        return 'male'
    
    def _get_faker_with_seed(self, seed_value: str) -> Faker:
        """
        Создает экземпляр Faker с детерминированным seed на основе значения.
        
        Args:
            seed_value: Значение для генерации seed
            
        Returns:
            Faker: Экземпляр Faker с установленным seed
        """
        # Генерируем детерминированный seed из значения
        hash_value = hashlib.sha256(seed_value.encode('utf-8')).hexdigest()
        seed = int(hash_value[:8], 16)
        
        fake = Faker(self.locale)
        Faker.seed(seed)
        return fake
    
    def _generate_synthetic(self, original: str) -> str:
        """
        Генерирует синтетическое ФИО на основе оригинального.
        Использует Faker для фамилий и отчеств, но популярные имена из списка.
        
        Args:
            original: Оригинальное ФИО
            
        Returns:
            str: Синтетическое ФИО
        """
        surname, name, patronymic = self._parse_name(original)
        gender = self._detect_gender(name, patronymic)
        
        # Создаем Faker с детерминированным seed на основе оригинального ФИО
        fake = self._get_faker_with_seed(original)
        
        # Генерируем фамилию с использованием Faker
        if gender == 'male':
            synthetic_surname = fake.last_name_male()
        else:
            synthetic_surname = fake.last_name_female()
        
        # Генерируем синтетическое ФИО с учетом пола
        if gender == 'male':
            # Выбираем популярное мужское имя из списка
            name_index = self._generate_deterministic_index(
                name if name else original, len(self.POPULAR_MALE_NAMES)
            )
            synthetic_name = self.POPULAR_MALE_NAMES[name_index]
            
            if patronymic:
                # Генерируем отчество с использованием Faker
                synthetic_patronymic = fake.middle_name_male()
            else:
                synthetic_patronymic = ""
        else:
            # Выбираем популярное женское имя из списка
            name_index = self._generate_deterministic_index(
                name if name else original, len(self.POPULAR_FEMALE_NAMES)
            )
            synthetic_name = self.POPULAR_FEMALE_NAMES[name_index]
            
            if patronymic:
                # Генерируем отчество с использованием Faker
                synthetic_patronymic = fake.middle_name_female()
            else:
                synthetic_patronymic = ""
        
        # Собираем синтетическое ФИО
        if synthetic_patronymic:
            return f"{synthetic_surname} {synthetic_name} {synthetic_patronymic}"
        elif synthetic_name:
            return f"{synthetic_surname} {synthetic_name}"
        else:
            return synthetic_surname

