FROM python:3.12-slim

WORKDIR /app

# 1. Сначала только зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 2. Потом весь код
COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]