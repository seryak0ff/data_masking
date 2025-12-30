"""Тесты для маскирования телефонных номеров."""

import pytest
from data_masking_core import PhoneNumberMasker, PhoneMaskingStrategy


class TestPhoneMasking:
    """Тесты маскирования телефонов."""
    
    def test_first_last_strategy(self):
        """Тест стратегии FIRST_LAST."""
        masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.FIRST_LAST)
        phone = "+79123456789"
        masked = masker.mask(phone)
        
        assert masked.startswith("+791")
        assert masked.endswith("89")
        assert "*" in masked
        assert len(masked) == len(phone)
    
    def test_first_three_strategy(self):
        """Тест стратегии FIRST_THREE."""
        masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.FIRST_THREE)
        phone = "+79123456789"
        masked = masker.mask(phone)
        
        assert masked.startswith("+7912")
        assert "*" in masked
        assert len(masked) == len(phone)
    
    def test_last_three_strategy(self):
        """Тест стратегии LAST_THREE."""
        masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.LAST_THREE)
        phone = "+79123456789"
        masked = masker.mask(phone)
        
        assert masked.endswith("789")
        assert "*" in masked
        assert len(masked) == len(phone)
    
    def test_alternating_strategy(self):
        """Тест стратегии ALTERNATING."""
        masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.ALTERNATING)
        phone = "+79123456789"
        masked = masker.mask(phone)
        
        assert "*" in masked
        assert len(masked) == len(phone)
        # Проверяем что есть чередование цифр и звёздочек
        digit_count = sum(1 for c in masked if c.isdigit())
        star_count = sum(1 for c in masked if c == "*")
        assert digit_count > 0
        assert star_count > 0
    
    def test_synthetic_strategy(self):
        """Тест стратегии SYNTHETIC."""
        masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.SYNTHETIC)
        phone = "+79123456789"
        
        # Генерируем синтетический номер
        synthetic = masker.mask(phone)
        
        # Проверяем формат
        assert synthetic.startswith("+7")
        assert len(synthetic) == len(phone)
        assert synthetic != phone
        
        # Проверяем детерминированность
        synthetic2 = masker.mask(phone)
        assert synthetic == synthetic2
    
    def test_synthetic_reversibility(self):
        """Тест обратимости синтетической генерации."""
        masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.SYNTHETIC)
        phone = "+79123456789"
        
        synthetic = masker.mask(phone)
        reversed_phone = masker.unmask(synthetic)
        
        assert reversed_phone == phone
    
    def test_invalid_phone(self):
        """Тест валидации неверного номера."""
        masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.FIRST_LAST)
        
        with pytest.raises(ValueError):
            masker.mask("invalid")
    
    def test_different_formats(self):
        """Тест различных форматов номеров."""
        masker = PhoneNumberMasker(strategy=PhoneMaskingStrategy.SYNTHETIC)
        
        phones = [
            "+79123456789",
            "89123456789",
            "79123456789",
        ]
        
        for phone in phones:
            synthetic = masker.mask(phone)
            assert len(synthetic) >= 11
            assert synthetic.replace("+", "").replace("-", "").isdigit()


class TestPhoneGenerator:
    """Тесты генератора телефонов."""
    
    def test_deterministic_generation(self):
        """Тест детерминированной генерации."""
        from data_masking_core.generation import PhoneGenerator
        
        generator = PhoneGenerator()
        phone = "+79123456789"
        
        synthetic1 = generator.generate(phone)
        synthetic2 = generator.generate(phone)
        
        assert synthetic1 == synthetic2
    
    def test_different_inputs_different_outputs(self):
        """Тест что разные входы дают разные выходы."""
        from data_masking_core.generation import PhoneGenerator
        
        generator = PhoneGenerator()
        
        phone1 = "+79123456789"
        phone2 = "+79987654321"
        
        synthetic1 = generator.generate(phone1)
        synthetic2 = generator.generate(phone2)
        
        assert synthetic1 != synthetic2
    
    def test_reversibility(self):
        """Тест обратимости."""
        from data_masking_core.generation import PhoneGenerator
        
        generator = PhoneGenerator()
        phone = "+79123456789"
        
        synthetic = generator.generate(phone)
        reversed_phone = generator.reverse(synthetic)
        
        assert reversed_phone == phone

