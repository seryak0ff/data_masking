"""
Пример использования API Service для маскирования данных.
"""

import requests
import json


def example_api_masking():
    """Пример использования API для маскирования данных."""
    
    base_url = "http://localhost:8000"
    
    # Пример 1: Маскирование телефона
    print("1. Маскирование телефона")
    print("-" * 60)
    
    response = requests.post(
        f"{base_url}/api/v1/mask",
        json={
            "data": "+79123456789",
            "data_type": "phone",
            "strategy": "SYNTHETIC"
        }
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"Оригинал: {result['original_data']}")
        print(f"Замаскировано: {result['masked_data']}\n")
    else:
        print(f"Ошибка: {response.status_code} - {response.text}\n")
    
    # Пример 2: Маскирование email
    print("2. Маскирование email")
    print("-" * 60)
    
    response = requests.post(
        f"{base_url}/api/v1/mask",
        json={
            "data": "ivanov@company.com",
            "data_type": "email",
            "strategy": "SYNTHETIC"
        }
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"Оригинал: {result['original_data']}")
        print(f"Замаскировано: {result['masked_data']}\n")
    else:
        print(f"Ошибка: {response.status_code} - {response.text}\n")
    
    # Пример 3: Маскирование ФИО
    print("3. Маскирование ФИО")
    print("-" * 60)
    
    response = requests.post(
        f"{base_url}/api/v1/mask",
        json={
            "data": "Иванов Иван Иванович",
            "data_type": "name",
            "strategy": "SYNTHETIC"
        }
    )
    
    if response.status_code == 200:
        result = response.json()
        print(f"Оригинал: {result['original_data']}")
        print(f"Замаскировано: {result['masked_data']}\n")
    else:
        print(f"Ошибка: {response.status_code} - {response.text}\n")
    
    # Пример 4: Восстановление данных
    print("4. Восстановление данных")
    print("-" * 60)
    
    # Сначала маскируем
    mask_response = requests.post(
        f"{base_url}/api/v1/mask",
        json={
            "data": "Иванов Иван Иванович",
            "data_type": "name",
            "strategy": "SYNTHETIC"
        }
    )
    
    if mask_response.status_code == 200:
        masked_data = mask_response.json()['masked_data']
        
        # Затем восстанавливаем
        unmask_response = requests.post(
            f"{base_url}/api/v1/unmask",
            json={
                "masked_data": masked_data,
                "data_type": "name",
                "strategy": "SYNTHETIC"
            }
        )
        
        if unmask_response.status_code == 200:
            result = unmask_response.json()
            print(f"Замаскировано: {result['masked_data']}")
            print(f"Восстановлено: {result['original_data']}\n")
        else:
            print(f"Ошибка восстановления: {unmask_response.status_code} - {unmask_response.text}\n")


if __name__ == "__main__":
    print("=" * 60)
    print("ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ API SERVICE")
    print("=" * 60)
    print("\nУбедитесь, что API сервис запущен:")
    print("  python api_service/main.py")
    print("\n" + "=" * 60 + "\n")
    
    try:
        example_api_masking()
    except requests.exceptions.ConnectionError:
        print("Ошибка: Не удалось подключиться к API сервису.")
        print("Убедитесь, что сервис запущен на http://localhost:8000")

