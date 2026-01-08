import requests


data = requests.post(
    "http://127.0.0.1:8000/api/v1/advertisement",
    json={
        "title": "Продам ноутбук",
        "description": "MacBook Pro 2020",
        "price": 150000,
        "author": "Иван Иванов"
    }
)
print(data.status_code)
print(data.json())

data = requests.get("http://127.0.0.1:8000/api/v1/advertisement/1")
print(data.status_code)
print(data.json())

data = requests.patch(
    "http://127.0.0.1:8000/api/v1/advertisement/1",
    json={"price": 140000, "title": "Ноутбук Apple"}
)
print(data.status_code)
print(data.json())

data = requests.get(
    "http://127.0.0.1:8000/api/v1/advertisement/",
    params={"title": "ноутбук", "min_price": 100000}
)
print(data.status_code)
print(data.json())

data = requests.delete("http://127.0.0.1:8000/api/v1/advertisement/1")
print(data.status_code)
print(data.json())