# Этап сборки
FROM python:3.11-slim AS builder

WORKDIR /app

# Установка зависимостей системы
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Установка зависимостей
COPY library/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Этап выполнения
FROM python:3.11-slim

# Создание не-root пользователя
RUN groupadd -r django && useradd -r -g django django

WORKDIR /app

# Копирование зависимостей из этапа сборки
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Копирование кода проекта
COPY library/ .

# Переключаем на не-root пользователя
USER django

# Команда запуска
CMD ["gunicorn", "library.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]