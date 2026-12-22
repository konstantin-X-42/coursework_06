# 06-К Используем официальный облегченный образ Python 3.12 (стабильный и совместимый со всеми библиотеками)
FROM python:3.12-slim

# 06-К Запрещаем создание .pyc файлов и включаем прямой вывод логов без буферизации
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 06-К Устанавливаем рабочую директорию внутри контейнера
WORKDIR /app

# 06-К Устанавливаем системные пакеты для сборки зависимостей PostgreSQL и Poetry
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    libpq-dev \
    && pip install --no-cache-dir poetry \
    && rm -rf /var/lib/apt/lists/*

# 06-К Копируем файлы зависимостей Poetry и устанавливаем пакеты глобально в контейнер (без создания venv)
COPY pyproject.toml poetry.lock* ./
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root

# 06-К Копируем исходный код проекта в контейнер
COPY . .

# 06-К Создаем непривилегированного пользователя для безопасного запуска сервисов
RUN adduser --disabled-password --gecos "" appuser \
    && mkdir -p /app/staticfiles \
    && chown -R appuser:appuser /app

# 06-К Переключаемся на безопасного пользователя
USER appuser

# 06-К Открываем порт 8000 для взаимодействия с Gunicorn
EXPOSE 8000
