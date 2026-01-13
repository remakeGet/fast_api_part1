import requests
import json

BASE_URL = "http://localhost:8000"

def test_search():
    # Создаем тестовые данные
    test_data = [
        {"title": "Phone", "description": "Android phone", "price": 30000, "author": "John"},
        {"title": "Phone", "description": "iPhone", "price": 80000, "author": "Anna"},
        {"title": "Laptop", "description": "Gaming laptop", "price": 100000, "author": "John"},
    ]
    
    for data in test_data:
        response = requests.post(f"{BASE_URL}/advertisement", json=data)
        print(f"Created: {response.json()}")
    
    # Тестируем поиск по описанию
    response = requests.get(f"{BASE_URL}/advertisement", params={"description": "Android"})
    print(f"\nSearch by description 'Android': {len(response.json()['results'])} results")
    
    # Тестируем AND логику
    response = requests.get(f"{BASE_URL}/advertisement", params={"title": "Phone", "author": "John"})
    print(f"Search Phone AND John: {len(response.json()['results'])} results")
    
    # Тестируем пагинацию
    response = requests.get(f"{BASE_URL}/advertisement", params={"limit": 2})
    print(f"Pagination limit=2: {len(response.json()['results'])} results")
    
    # Тестируем валидацию цены
    response = requests.get(f"{BASE_URL}/advertisement", params={"min_price": 50000, "max_price": 20000})
    print(f"\nPrice validation test: Status {response.status_code}")
    print(f"Response: {response.json()}")

if __name__ == "__main__":
    test_search()