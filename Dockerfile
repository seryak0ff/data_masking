# Multi-stage build для оптимизации размера образа

# Стадия 1: Сборка
FROM python:3.11-slim as builder

WORKDIR /app

# Копируем файлы для установки пакета
COPY setup.py pyproject.toml README.md ./
COPY data_masking_core ./data_masking_core
COPY requirements.txt ./

# Устанавливаем зависимости
RUN pip install --no-cache-dir --user -r requirements.txt
RUN pip install --no-cache-dir --user -e .

# Стадия 2: Финальный образ
FROM python:3.11-slim

WORKDIR /app

# Копируем установленные пакеты из builder
COPY --from=builder /root/.local /root/.local
COPY --from=builder /app /app

# Копируем API сервис
COPY api_service ./api_service

# Добавляем .local/bin в PATH
ENV PATH=/root/.local/bin:$PATH

# Открываем порт
EXPOSE 8000

# Запускаем приложение
CMD ["python", "-m", "uvicorn", "api_service.main:app", "--host", "0.0.0.0", "--port", "8000"]

