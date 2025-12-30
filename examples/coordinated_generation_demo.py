"""
Демонстрация координированной генерации данных.

Показывает, как обеспечить консистентность между ФИО и email.
"""

from data_masking_core.generation import CoordinatedGenerator


def main():
    print("\n" + "="*60)
    print("КООРДИНИРОВАННАЯ ГЕНЕРАЦИЯ ДАННЫХ")
    print("="*60)
    
    # Создаем координированный генератор
    generator = CoordinatedGenerator()
    
    # Тестовые данные
    test_data = [
        ("Сидоров Дмитрий Олегович", "sidorov@company.com", "+79345678901"),
        ("Иванов Иван Иванович", "ivanov@example.com", "+79161234567"),
        ("Петрова Анна Сергеевна", "petrova@test.ru", "+79261234568"),
        ("Козлов Максим Петрович", "m.kozlov@company.com", "+79361234569"),
    ]
    
    print("\n--- Обработка данных с консистентностью ---\n")
    
    results = []
    for name, email, phone in test_data:
        # Сначала генерируем ФИО (это создаст маппинг фамилии)
        synthetic_name = generator.generate_name(name)
        
        # Затем генерируем email с учетом ФИО
        synthetic_email = generator.generate_email(email, original_name=name)
        
        # Генерируем телефон
        synthetic_phone = generator.generate_phone(phone)
        
        results.append((synthetic_name, synthetic_email, synthetic_phone))
        
        print(f"Оригинал:")
        print(f"  ФИО:     {name}")
        print(f"  Email:   {email}")
        print(f"  Телефон: {phone}")
        print(f"\nСинтетический:")
        print(f"  ФИО:     {synthetic_name}")
        print(f"  Email:   {synthetic_email}")
        print(f"  Телефон: {synthetic_phone}")
        print()
    
    print("\n--- Проверка обратимости ---\n")
    
    for i, (synthetic_name, synthetic_email, synthetic_phone) in enumerate(results):
        original_name, original_email, original_phone = test_data[i]
        
        reversed_name = generator.reverse_name(synthetic_name)
        reversed_email = generator.reverse_email(synthetic_email)
        reversed_phone = generator.reverse_phone(synthetic_phone)
        
        print(f"Запись {i+1}:")
        print(f"  ФИО:     {reversed_name == original_name} ({reversed_name})")
        print(f"  Email:   {reversed_email == original_email} ({reversed_email})")
        print(f"  Телефон: {reversed_phone == original_phone} ({reversed_phone})")
        print()
    
    print("\n--- Демонстрация консистентности ---\n")
    print("Обратите внимание:")
    print("- Если в email была фамилия (sidorov, ivanov, petrova, kozlov),")
    print("  то синтетический email содержит синтетическую фамилию")
    print("- Это обеспечивает консистентность данных")
    print()
    
    # Дополнительный пример
    print("\n--- Дополнительный пример ---\n")
    
    name1 = "Смирнов Петр Александрович"
    email1 = "p.smirnov@company.com"
    email2 = "admin@company.com"  # Без фамилии в email
    
    synthetic_name1 = generator.generate_name(name1)
    synthetic_email1 = generator.generate_email(email1, original_name=name1)
    synthetic_email2 = generator.generate_email(email2, original_name=name1)
    
    print(f"Оригинал: {name1}")
    print(f"Синтетический: {synthetic_name1}")
    print()
    print(f"Email с фамилией: {email1} -> {synthetic_email1}")
    print(f"Email без фамилии: {email2} -> {synthetic_email2}")
    print()
    print("Видно, что email с фамилией использует синтетическую фамилию,")
    print("а email без фамилии генерируется независимо.")


if __name__ == "__main__":
    main()

