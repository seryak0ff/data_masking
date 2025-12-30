"""Тестовый скрипт для проверки API."""

import requests
import json
import time

# Ждём запуска сервера
time.sleep(3)

BASE_URL = "http://localhost:8000"

def test_health():
    """Тест health check."""
    print("\n=== Тест Health Check ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200

def test_mask_phone():
    """Тест маскирования телефона."""
    print("\n=== Тест маскирования телефона ===")
    data = {
        "data": "+79123456789",
        "data_type": "phone",
        "strategy": "first_last"
    }
    response = requests.post(f"{BASE_URL}/api/v1/mask", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    return response.status_code == 200

def test_mask_email():
    """Тест маскирования email."""
    print("\n=== Тест маскирования email ===")
    data = {
        "data": "user@example.com",
        "data_type": "email",
        "strategy": "domain_visible"
    }
    response = requests.post(f"{BASE_URL}/api/v1/mask", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    return response.status_code == 200

def test_mask_name():
    """Тест маскирования ФИО."""
    print("\n=== Тест маскирования ФИО ===")
    data = {
        "data": "Иванов Иван Иванович",
        "data_type": "name",
        "strategy": "synthetic"
    }
    response = requests.post(f"{BASE_URL}/api/v1/mask", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    return response.status_code == 200

def test_generate_synthetic():
    """Тест генерации синтетических данных."""
    print("\n=== Тест генерации синтетических данных ===")
    data = {
        "name": "Иванов Иван Иванович",
        "email": "ivanov@company.com",
        "phone": "+79123456789"
    }
    response = requests.post(f"{BASE_URL}/api/v1/generate/synthetic", json=data)
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    return response.status_code == 200

def main():
    """Запуск всех тестов."""
    print("="*60)
    print("ТЕСТИРОВАНИЕ API СЕРВИСА")
    print("="*60)
    
    tests = [
        ("Health Check", test_health),
        ("Маскирование телефона", test_mask_phone),
        ("Маскирование email", test_mask_email),
        ("Маскирование ФИО", test_mask_name),
        ("Генерация синтетических данных", test_generate_synthetic),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"Ошибка в тесте {name}: {e}")
            results.append((name, False))
    
    print("\n" + "="*60)
    print("РЕЗУЛЬТАТЫ ТЕСТИРОВАНИЯ")
    print("="*60)
    
    for name, result in results:
        status = "[OK] PASSED" if result else "[FAIL] FAILED"
        print(f"{name}: {status}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\nВсего: {passed}/{total} тестов пройдено")

if __name__ == "__main__":
    main()

