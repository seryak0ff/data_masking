# Docker Deployment Guide

Руководство по развёртыванию Data Masking API в Docker.

## Быстрый старт

### Запуск с docker-compose (рекомендуется)

```bash
# Сборка и запуск
docker-compose up -d

# Проверка статуса
docker-compose ps

# Просмотр логов
docker-compose logs -f api

# Остановка
docker-compose down
```

API будет доступен по адресу: http://localhost:8000

Swagger документация: http://localhost:8000/docs

### Запуск с Docker

```bash
# Сборка образа
docker build -t data-masking-api .

# Запуск контейнера
docker run -d \
  --name data-masking-api \
  -p 8000:8000 \
  data-masking-api

# Проверка логов
docker logs -f data-masking-api

# Остановка
docker stop data-masking-api
docker rm data-masking-api
```

## API Endpoints

### Health Check

```bash
curl http://localhost:8000/health
```

### Маскирование телефона

```bash
curl -X POST "http://localhost:8000/api/v1/mask" \
  -H "Content-Type: application/json" \
  -d '{
    "data": "+79123456789",
    "data_type": "phone",
    "strategy": "first_last"
  }'
```

### Маскирование email

```bash
curl -X POST "http://localhost:8000/api/v1/mask" \
  -H "Content-Type: application/json" \
  -d '{
    "data": "user@example.com",
    "data_type": "email",
    "strategy": "domain_visible"
  }'
```

### Маскирование ФИО

```bash
curl -X POST "http://localhost:8000/api/v1/mask" \
  -H "Content-Type: application/json" \
  -d '{
    "data": "Иванов Иван Иванович",
    "data_type": "name",
    "strategy": "synthetic"
  }'
```

### Генерация синтетических данных с консистентностью

```bash
curl -X POST "http://localhost:8000/api/v1/generate/synthetic" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Иванов Иван Иванович",
    "email": "ivanov@company.com",
    "phone": "+79123456789"
  }'
```

## Конфигурация

### Переменные окружения

Вы можете настроить следующие переменные окружения в `docker-compose.yml`:

```yaml
environment:
  - PYTHONUNBUFFERED=1
  - LOG_LEVEL=info
  - API_PREFIX=/api/v1
```

### Volumes

Для сохранения маппингов между перезапусками контейнера:

```yaml
volumes:
  - ./storage:/app/storage
```

## Production Deployment

### Рекомендации для production:

1. **Используйте reverse proxy (nginx)**

```yaml
services:
  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - api
```

2. **Настройте HTTPS**

3. **Используйте secrets для ключей шифрования**

```yaml
secrets:
  encryption_key:
    file: ./secrets/encryption_key.txt
```

4. **Настройте мониторинг**

```yaml
services:
  prometheus:
    image: prom/prometheus
    # ...
  
  grafana:
    image: grafana/grafana
    # ...
```

5. **Ограничьте ресурсы**

```yaml
services:
  api:
    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 512M
        reservations:
          cpus: '0.5'
          memory: 256M
```

## Troubleshooting

### Проверка здоровья контейнера

```bash
docker inspect --format='{{json .State.Health}}' data-masking-api
```

### Проверка логов

```bash
docker-compose logs -f api
```

### Перезапуск сервиса

```bash
docker-compose restart api
```

### Полная пересборка

```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## Масштабирование

Для запуска нескольких экземпляров API:

```bash
docker-compose up -d --scale api=3
```

Не забудьте настроить load balancer (nginx) для распределения нагрузки.

