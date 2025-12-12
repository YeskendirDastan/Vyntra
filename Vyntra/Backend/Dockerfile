# Backend/Dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем всё
COPY . .

# ИЗМЕНИТЕ ЭТУ СТРОКУ:
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
# ↑↑↑ ВМЕСТО "app.main:app" пишем "main:app" ↑↑↑