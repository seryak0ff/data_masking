"""Тесты для координированной генерации."""

import pytest
from data_masking_core.generation import CoordinatedGenerator


class TestCoordinatedGeneration:
    """Тесты координированной генерации."""
    
    def test_basic_coordination(self):
        """Тест базовой координации ФИО и email."""
        generator = CoordinatedGenerator()
        
        name = "Иванов Иван Иванович"
        email = "ivanov@company.com"
        
        # Генерируем ФИО (создаёт маппинг фамилии)
        synthetic_name = generator.generate_name(name)
        
        # Генерируем email с учётом ФИО
        synthetic_email = generator.generate_email(email, original_name=name)
        
        # Проверяем что фамилия в email соответствует синтетической фамилии
        synthetic_surname = synthetic_name.split()[0].lower()
        synthetic_surname_translit = generator._transliterate_surname(synthetic_surname)
        
        # Email должен содержать транслитерированную фамилию
        assert synthetic_surname_translit in synthetic_email.lower()
    
    def test_email_without_surname(self):
        """Тест email без фамилии в username."""
        generator = CoordinatedGenerator()
        
        name = "Иванов Иван Иванович"
        email = "admin@company.com"  # Нет фамилии в email
        
        synthetic_name = generator.generate_name(name)
        synthetic_email = generator.generate_email(email, original_name=name)
        
        # Email должен быть сгенерирован независимо
        assert "@" in synthetic_email
        assert "." in synthetic_email
    
    def test_deterministic_coordination(self):
        """Тест детерминированности координированной генерации."""
        generator = CoordinatedGenerator()
        
        name = "Петров Петр Петрович"
        email = "petrov@example.com"
        
        # Первая генерация
        synthetic_name1 = generator.generate_name(name)
        synthetic_email1 = generator.generate_email(email, original_name=name)
        
        # Вторая генерация
        synthetic_name2 = generator.generate_name(name)
        synthetic_email2 = generator.generate_email(email, original_name=name)
        
        # Результаты должны совпадать
        assert synthetic_name1 == synthetic_name2
        assert synthetic_email1 == synthetic_email2
    
    def test_phone_generation(self):
        """Тест генерации телефона."""
        generator = CoordinatedGenerator()
        
        phone = "+79123456789"
        synthetic_phone = generator.generate_phone(phone)
        
        assert synthetic_phone.startswith("+7")
        assert len(synthetic_phone) == len(phone)
        assert synthetic_phone != phone
    
    def test_reversibility(self):
        """Тест обратимости всех типов данных."""
        generator = CoordinatedGenerator()
        
        name = "Сидоров Дмитрий Олегович"
        email = "sidorov@company.com"
        phone = "+79345678901"
        
        # Генерируем
        synthetic_name = generator.generate_name(name)
        synthetic_email = generator.generate_email(email, original_name=name)
        synthetic_phone = generator.generate_phone(phone)
        
        # Восстанавливаем
        reversed_name = generator.reverse_name(synthetic_name)
        reversed_email = generator.reverse_email(synthetic_email)
        reversed_phone = generator.reverse_phone(synthetic_phone)
        
        # Проверяем
        assert reversed_name == name
        assert reversed_email == email
        assert reversed_phone == phone
    
    def test_female_surname_coordination(self):
        """Тест координации с женской фамилией."""
        generator = CoordinatedGenerator()
        
        name = "Петрова Анна Сергеевна"
        email = "petrova@company.com"
        
        synthetic_name = generator.generate_name(name)
        synthetic_email = generator.generate_email(email, original_name=name)
        
        # Получаем синтетическую фамилию
        synthetic_surname = synthetic_name.split()[0]
        
        # Убираем женское окончание для транслитерации
        if synthetic_surname.endswith('а'):
            synthetic_surname_male = synthetic_surname[:-1]
        else:
            synthetic_surname_male = synthetic_surname
        
        synthetic_surname_translit = generator._transliterate_surname(synthetic_surname_male)
        
        # Email должен содержать транслитерированную фамилию
        assert synthetic_surname_translit.lower() in synthetic_email.lower()
    
    def test_transliteration(self):
        """Тест транслитерации фамилий."""
        generator = CoordinatedGenerator()
        
        test_cases = [
            ("Иванов", "ivanov"),
            ("Петров", "petrov"),
            ("Сидоров", "sidorov"),
            ("Козлов", "kozlov"),
        ]
        
        for cyrillic, expected_latin in test_cases:
            result = generator._transliterate_surname(cyrillic)
            assert result == expected_latin
    
    def test_multiple_employees(self):
        """Тест обработки нескольких сотрудников."""
        generator = CoordinatedGenerator()
        
        employees = [
            ("Иванов Иван Иванович", "ivanov@company.com", "+79123456789"),
            ("Петрова Анна Сергеевна", "petrova@company.com", "+79234567890"),
            ("Сидоров Дмитрий Олегович", "sidorov@company.com", "+79345678901"),
        ]
        
        results = []
        for name, email, phone in employees:
            synthetic_name = generator.generate_name(name)
            synthetic_email = generator.generate_email(email, original_name=name)
            synthetic_phone = generator.generate_phone(phone)
            
            results.append((synthetic_name, synthetic_email, synthetic_phone))
        
        # Проверяем что все результаты уникальны
        synthetic_names = [r[0] for r in results]
        synthetic_emails = [r[1] for r in results]
        synthetic_phones = [r[2] for r in results]
        
        assert len(set(synthetic_names)) == len(employees)
        assert len(set(synthetic_emails)) == len(employees)
        assert len(set(synthetic_phones)) == len(employees)
    
    def test_surname_mapping_persistence(self):
        """Тест сохранения маппинга фамилий."""
        generator = CoordinatedGenerator()
        
        # Генерируем первое ФИО
        name1 = "Иванов Иван Иванович"
        email1 = "ivanov@company.com"
        
        synthetic_name1 = generator.generate_name(name1)
        synthetic_email1 = generator.generate_email(email1, original_name=name1)
        
        # Проверяем что маппинг фамилии создан
        assert "иванов" in generator.surname_mapping
        
        # Проверяем что email содержит транслитерированную синтетическую фамилию
        synthetic_surname = generator.surname_mapping["иванов"]
        synthetic_surname_translit = generator._transliterate_surname(synthetic_surname)
        
        # Email должен содержать синтетическую фамилию
        assert synthetic_surname_translit.lower() in synthetic_email1.lower()
        
        # Генерируем второй email с той же фамилией
        email2 = "i.ivanov@company.com"
        synthetic_email2 = generator.generate_email(email2, original_name=name1)
        
        # Оба email должны содержать одну и ту же синтетическую фамилию
        assert synthetic_surname_translit.lower() in synthetic_email2.lower()

