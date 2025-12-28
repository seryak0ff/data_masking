"""Генератор синтетических ФИО."""

from typing import Dict, Optional

from .base_generator import BaseGenerator


class NameGenerator(BaseGenerator):
    """Генератор правдоподобных ФИО."""
    
    # Популярные русские фамилии
    SURNAMES = [
        "Иванов", "Петров", "Сидоров", "Смирнов", "Козлов",
        "Попов", "Соколов", "Лебедев", "Новиков", "Морозов",
        "Петров", "Волков", "Алексеев", "Лебедев", "Семенов",
        "Егоров", "Павлов", "Козлов", "Степанов", "Николаев",
        "Орлов", "Андреев", "Макаров", "Никитин", "Захаров",
    ]
    
    # Популярные русские имена (мужские)
    MALE_NAMES = [
        "Александр", "Дмитрий", "Максим", "Сергей", "Андрей",
        "Алексей", "Артем", "Илья", "Кирилл", "Михаил",
        "Никита", "Матвей", "Роман", "Егор", "Арсений",
        "Иван", "Денис", "Евгений", "Тимофей", "Владислав",
    ]
    
    # Популярные русские имена (женские)
    FEMALE_NAMES = [
        "Анна", "Мария", "Елена", "Наталья", "Ольга",
        "Татьяна", "Ирина", "Екатерина", "Светлана", "Юлия",
        "Анастасия", "Дарья", "Евгения", "Ксения", "Алина",
        "Полина", "Виктория", "София", "Александра", "Валерия",
    ]
    
    # Популярные русские отчества (мужские)
    MALE_PATRONYMICS = [
        "Александрович", "Дмитриевич", "Максимович", "Сергеевич", "Андреевич",
        "Алексеевич", "Артемович", "Ильич", "Кириллович", "Михайлович",
        "Никитич", "Матвеевич", "Романович", "Егорович", "Арсеньевич",
        "Иванович", "Денисович", "Евгеньевич", "Тимофеевич", "Владиславович",
    ]
    
    # Популярные русские отчества (женские)
    FEMALE_PATRONYMICS = [
        "Александровна", "Дмитриевна", "Максимовна", "Сергеевна", "Андреевна",
        "Алексеевна", "Артемовна", "Ильинична", "Кирилловна", "Михайловна",
        "Никитична", "Матвеевна", "Романовна", "Егоровна", "Арсеньевна",
        "Ивановна", "Денисовна", "Евгеньевна", "Тимофеевна", "Владиславовна",
    ]
    
    def __init__(self, mapping_storage: Optional[Dict[str, str]] = None):
        """
        Инициализация генератора ФИО.
        
        Args:
            mapping_storage: Хранилище маппингов
        """
        super().__init__(mapping_storage)
    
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
        
        # Если отчества нет, проверяем имя
        if name in self.MALE_NAMES:
            return 'male'
        elif name in self.FEMALE_NAMES:
            return 'female'
        
        # По умолчанию мужской
        return 'male'
    
    def _generate_synthetic(self, original: str) -> str:
        """
        Генерирует синтетическое ФИО на основе оригинального.
        
        Args:
            original: Оригинальное ФИО
            
        Returns:
            str: Синтетическое ФИО
        """
        surname, name, patronymic = self._parse_name(original)
        gender = self._detect_gender(name, patronymic)
        
        # Генерируем фамилию
        surname_index = self._generate_deterministic_index(
            surname, len(self.SURNAMES)
        )
        synthetic_surname = self.SURNAMES[surname_index]
        
        # Генерируем имя в зависимости от пола
        if gender == 'male':
            name_index = self._generate_deterministic_index(
                name, len(self.MALE_NAMES)
            )
            synthetic_name = self.MALE_NAMES[name_index]
            
            # Генерируем отчество
            if patronymic:
                patronymic_index = self._generate_deterministic_index(
                    patronymic, len(self.MALE_PATRONYMICS)
                )
                synthetic_patronymic = self.MALE_PATRONYMICS[patronymic_index]
            else:
                synthetic_patronymic = ""
        else:
            name_index = self._generate_deterministic_index(
                name, len(self.FEMALE_NAMES)
            )
            synthetic_name = self.FEMALE_NAMES[name_index]
            
            # Генерируем отчество
            if patronymic:
                patronymic_index = self._generate_deterministic_index(
                    patronymic, len(self.FEMALE_PATRONYMICS)
                )
                synthetic_patronymic = self.FEMALE_PATRONYMICS[patronymic_index]
            else:
                synthetic_patronymic = ""
        
        # Собираем синтетическое ФИО
        if synthetic_patronymic:
            return f"{synthetic_surname} {synthetic_name} {synthetic_patronymic}"
        elif synthetic_name:
            return f"{synthetic_surname} {synthetic_name}"
        else:
            return synthetic_surname

