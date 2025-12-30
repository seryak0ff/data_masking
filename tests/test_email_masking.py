"""Тесты для маскирования email адресов."""

import pytest
from cryptography.fernet import Fernet
from data_masking_core import EmailMasker, EmailMaskingStrategy


class TestEmailMasking:
    """Тесты маскирования email."""
    
    def test_reversible_strategy(self):
        """Тест стратегии REVERSIBLE."""
        key = Fernet.generate_key()
        masker = EmailMasker(strategy=EmailMaskingStrategy.REVERSIBLE, key=key)
        email = "test@example.com"
        
        masked = masker.mask(email)
        unmasked = masker.unmask(masked)
        
        assert masked != email
        assert unmasked == email
    
    def test_domain_visible_strategy(self):
        """Тест стратегии DOMAIN_VISIBLE."""
        masker = EmailMasker(strategy=EmailMaskingStrategy.DOMAIN_VISIBLE)
        email = "test@example.com"
        
        masked = masker.mask(email)
        
        assert "@example.com" in masked
        assert "*" in masked
        assert "test" not in masked
    
    def test_username_visible_strategy(self):
        """Тест стратегии USERNAME_VISIBLE."""
        masker = EmailMasker(strategy=EmailMaskingStrategy.USERNAME_VISIBLE)
        email = "test@example.com"
        
        masked = masker.mask(email)
        
        assert masked.startswith("test@")
        assert "*" in masked
        assert "example.com" not in masked
    
    def test_synthetic_strategy(self):
        """Тест стратегии SYNTHETIC."""
        masker = EmailMasker(strategy=EmailMaskingStrategy.SYNTHETIC)
        email = "test@example.com"
        
        synthetic = masker.mask(email)
        
        # Проверяем формат email
        assert "@" in synthetic
        assert "." in synthetic
        assert synthetic != email
        
        # Проверяем детерминированность
        synthetic2 = masker.mask(email)
        assert synthetic == synthetic2
    
    def test_synthetic_reversibility(self):
        """Тест обратимости синтетической генерации."""
        masker = EmailMasker(strategy=EmailMaskingStrategy.SYNTHETIC)
        email = "test@example.com"
        
        synthetic = masker.mask(email)
        reversed_email = masker.unmask(synthetic)
        
        assert reversed_email == email
    
    def test_fpe_strategy(self):
        """Тест стратегии FPE."""
        masker = EmailMasker(strategy=EmailMaskingStrategy.FPE)
        email = "test@example.com"
        
        encrypted = masker.mask(email)
        decrypted = masker.unmask(encrypted)
        
        # Проверяем что формат сохранён
        assert "@" in encrypted
        assert "." in encrypted
        assert len(encrypted) == len(email)
        
        # Проверяем обратимость
        assert decrypted == email
    
    def test_invalid_email(self):
        """Тест валидации неверного email."""
        masker = EmailMasker(strategy=EmailMaskingStrategy.DOMAIN_VISIBLE)
        
        with pytest.raises(ValueError):
            masker.mask("invalid-email")
    
    def test_different_keys_different_results(self):
        """Тест что разные ключи дают разные результаты."""
        key1 = Fernet.generate_key()
        key2 = Fernet.generate_key()
        
        masker1 = EmailMasker(strategy=EmailMaskingStrategy.REVERSIBLE, key=key1)
        masker2 = EmailMasker(strategy=EmailMaskingStrategy.REVERSIBLE, key=key2)
        
        email = "test@example.com"
        
        masked1 = masker1.mask(email)
        masked2 = masker2.mask(email)
        
        assert masked1 != masked2


class TestEmailGenerator:
    """Тесты генератора email."""
    
    def test_deterministic_generation(self):
        """Тест детерминированной генерации."""
        from data_masking_core.generation import EmailGenerator
        
        generator = EmailGenerator()
        email = "test@example.com"
        
        synthetic1 = generator.generate(email)
        synthetic2 = generator.generate(email)
        
        assert synthetic1 == synthetic2
    
    def test_latin_characters_only(self):
        """Тест что генерируются только латинские символы."""
        from data_masking_core.generation import EmailGenerator
        
        generator = EmailGenerator()
        email = "тест@пример.рф"
        
        synthetic = generator.generate(email)
        
        # Проверяем что все символы ASCII
        username = synthetic.split('@')[0]
        assert all(ord(c) < 128 for c in username if c.isalnum())
    
    def test_reversibility(self):
        """Тест обратимости."""
        from data_masking_core.generation import EmailGenerator
        
        generator = EmailGenerator()
        email = "test@example.com"
        
        synthetic = generator.generate(email)
        reversed_email = generator.reverse(synthetic)
        
        assert reversed_email == email
    
    def test_valid_email_format(self):
        """Тест что генерируется валидный формат email."""
        from data_masking_core.generation import EmailGenerator
        import re
        
        generator = EmailGenerator()
        email = "test@example.com"
        
        synthetic = generator.generate(email)
        
        # Простая проверка формата email
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        assert re.match(email_pattern, synthetic)

