# 2. Запустить проект
docker-compose up -d

# 3. Проверить работоспособность
curl http://localhost:8001/health

Документация API: http://localhost:8001/docs

База данных: localhost:5433 (user: vyntra_user, db: vyntra_db)

# Проверка health-check
curl http://localhost:8001/health

# Создание тестовой заметки
curl -X POST "http://localhost:8001/api/notes/" \
  -H "Content-Type: application/json" \
  -d '{"title":"Тест","content":"Текст с [[вики-ссылкой]]","tags":["тест"]}'

# Поиск заметок
curl "http://localhost:8001/api/notes/?search=текст"