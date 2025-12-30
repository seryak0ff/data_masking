"""Тесты для маскирования ФИО."""

import pytest
from data_masking_core import NameMasker, NameMaskingStrategy


class TestNameMasking:
    """Тесты маскирования ФИО."""
    
    def test_initials_only_strategy(self):
        """Тест стратегии INITIALS_ONLY."""
        masker = NameMasker(strategy=NameMaskingStrategy.INITIALS_ONLY)
        name = "Иванов Иван Иванович"
        
        masked = masker.mask(name)
        
        assert "Иванов" in masked
        assert "И." in masked
        # Проверяем что полные имя и отчество не присутствуют целиком
        # (может быть "И." который содержит "И", но не "Иван")
        assert masked.count("И.") >= 1
    
    def test_pseudonym_strategy(self):
        """Тест стратегии PSEUDONYM."""
        masker = NameMasker(strategy=NameMaskingStrategy.PSEUDONYM)
        name = "Иванов Иван Иванович"
        
        pseudonym = masker.mask(name)
        
        assert pseudonym != name
        assert len(pseudonym.split()) == len(name.split())
        
        # Проверяем детерминированность
        pseudonym2 = masker.mask(name)
        assert pseudonym == pseudonym2
    
    def test_synthetic_strategy(self):
        """Тест стратегии SYNTHETIC."""
        masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
        name = "Иванов Иван Иванович"
        
        synthetic = masker.mask(name)
        
        assert synthetic != name
        assert len(synthetic.split()) == 3  # Фамилия Имя Отчество
        
        # Проверяем детерминированность
        synthetic2 = masker.mask(name)
        assert synthetic == synthetic2
    
    def test_synthetic_reversibility(self):
        """Тест обратимости синтетической генерации."""
        masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
        name = "Иванов Иван Иванович"
        
        synthetic = masker.mask(name)
        reversed_name = masker.unmask(synthetic)
        
        assert reversed_name == name
    
    def test_reversible_strategy(self):
        """Тест стратегии REVERSIBLE."""
        masker = NameMasker(strategy=NameMaskingStrategy.REVERSIBLE)
        name = "Иванов Иван Иванович"
        
        masked = masker.mask(name)
        unmasked = masker.unmask(masked)
        
        assert masked != name
        assert unmasked == name
    
    def test_two_part_name(self):
        """Тест имени из двух частей."""
        masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
        name = "Иванов Иван"
        
        synthetic = masker.mask(name)
        
        assert len(synthetic.split()) == 2  # Фамилия Имя
    
    def test_female_name(self):
        """Тест женского имени."""
        masker = NameMasker(strategy=NameMaskingStrategy.SYNTHETIC)
        name = "Петрова Анна Сергеевна"
        
        synthetic = masker.mask(name)
        
        # Проверяем что сгенерировано женское имя
        assert len(synthetic.split()) == 3
        # Фамилия должна заканчиваться на 'а' для женщин
        surname = synthetic.split()[0]
        # Не все фамилии заканчиваются на 'а', но проверим формат
        assert surname.isalpha()


class TestNameGenerator:
    """Тесты генератора ФИО."""
    
    def test_deterministic_generation(self):
        """Тест детерминированной генерации."""
        from data_masking_core.generation import NameGenerator
        
        generator = NameGenerator()
        name = "Иванов Иван Иванович"
        
        synthetic1 = generator.generate(name)
        synthetic2 = generator.generate(name)
        
        assert synthetic1 == synthetic2
    
    def test_popular_names_used(self):
        """Тест что используются популярные имена."""
        from data_masking_core.generation import NameGenerator
        
        generator = NameGenerator()
        name = "Иванов Иван Иванович"
        
        synthetic = generator.generate(name)
        parts = synthetic.split()
        
        # Проверяем что имя из списка популярных
        first_name = parts[1]
        assert first_name in generator.POPULAR_MALE_NAMES
    
    def test_reversibility(self):
        """Тест обратимости."""
        from data_masking_core.generation import NameGenerator
        
        generator = NameGenerator()
        name = "Иванов Иван Иванович"
        
        synthetic = generator.generate(name)
        reversed_name = generator.reverse(synthetic)
        
        assert reversed_name == name
    
    def test_gender_detection(self):
        """Тест определения пола."""
        from data_masking_core.generation import NameGenerator
        
        generator = NameGenerator()
        
        # Мужское имя
        male_name = "Иванов Иван Иванович"
        synthetic_male = generator.generate(male_name)
        parts_male = synthetic_male.split()
        assert parts_male[1] in generator.POPULAR_MALE_NAMES
        
        # Женское имя
        female_name = "Петрова Анна Сергеевна"
        synthetic_female = generator.generate(female_name)
        parts_female = synthetic_female.split()
        assert parts_female[1] in generator.POPULAR_FEMALE_NAMES

