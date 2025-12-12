# Backend/scripts/create_test_data.py
import sys
import os

# Добавляем путь к app
sys.path.append('/app')

from app.database import SessionLocal, engine
from app import models
from sqlalchemy.sql import func

# Создаем таблицы если их нет
models.Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Очищаем старые данные (опционально)
db.query(models.NoteLink).delete()
db.query(models.note_tags).delete()
db.query(models.Note).delete()
db.query(models.Tag).delete()
db.commit()

print("🗑️  Старые данные очищены")

# Создаем теги
tags_data = [
    {"name": "программирование", "color": "#e74c3c"},
    {"name": "учеба", "color": "#3498db"},
    {"name": "идеи", "color": "#2ecc71"},
    {"name": "важно", "color": "#f39c12"},
    {"name": "помощь", "color": "#9b59b6"},
]

tags = {}
for tag_info in tags_data:
    tag = models.Tag(**tag_info)
    db.add(tag)
db.commit()

# Получаем ID созданных тегов
for tag in db.query(models.Tag).all():
    tags[tag.name] = tag

print(f"✅ Создано тегов: {len(tags)}")

# Функция для создания slug
def create_slug(title):
    import re
    slug = title.lower()
    slug = re.sub(r'[^\w\s-]', '', slug)
    slug = re.sub(r'[-\s]+', '-', slug)
    return slug.strip('-')

# Создаем заметки
notes_data = [
    {
        "title": "Добро пожаловать в Vyntra",
        "content": "Это ваша первая заметка в системе управления знаниями.\n\nИспользуйте [[двойные квадратные скобки]] для создания вики-ссылок между заметками.\n\nПример: [[Идеи для проектов]]",
        "tags": ["учеба", "важно"]
    },
    {
        "title": "Как работать с системой",
        "content": "## Основные возможности:\n1. Создание заметок в Markdown\n2. Вики-ссылки [[Добро пожаловать в Vyntra]]\n3. Теги и категории\n4. Визуализация графа связей\n\n## Советы:\n- Используйте теги для организации\n- Создавайте связи между связанными концепциями",
        "tags": ["учеба", "помощь"]
    },
    {
        "title": "Идеи для проектов",
        "content": "Список идей для будущих проектов:\n\n### Веб-приложения:\n- Система управления задачами\n- Персональный блог\n- Портфолио проектов\n\n### Инструменты:\n- Конвертер Markdown в PDF\n- Генератор документации\n\nСвязано с: [[Как работать с системой]]",
        "tags": ["идеи", "программирование"]
    },
    {
        "title": "План обучения Python",
        "content": "## Этапы изучения Python:\n1. Основы синтаксиса\n2. Функции и модули\n3. ООП в Python\n4. Работа с базами данных\n5. Веб-фреймворки (Django/FastAPI)\n\nРесурсы:\n- [[Идеи для проектов]] для практики\n- Официальная документация",
        "tags": ["программирование", "учеба"]
    },
    {
        "title": "Ежедневные привычки",
        "content": "Полезные привычки для разработчика:\n\n- Писать код каждый день\n- Читать документацию\n- Делать коммиты в Git\n- Планировать задачи\n- Делать перерывы\n\nСвязано: [[План обучения Python]]",
        "tags": ["важно"]
    }
]

created_notes = []
for note_info in notes_data:
    slug = create_slug(note_info["title"])
    
    note = models.Note(
        title=note_info["title"],
        content=note_info["content"],
        slug=slug
    )
    
    # Добавляем теги
    for tag_name in note_info["tags"]:
        if tag_name in tags:
            note.tags.append(tags[tag_name])
    
    db.add(note)
    db.commit()
    db.refresh(note)
    created_notes.append(note)
    
    print(f"📝 Создана заметка: {note.title}")

print(f"\n🎉 Всего создано заметок: {len(created_notes)}")

# Создаем вики-ссылки на основе контента
import re
for note in created_notes:
    if note.content:
        links = re.findall(r'\[\[([^\]]+)\]\]', note.content)
        for link_text in set(links):  # убираем дубли
            target_slug = create_slug(link_text)
            # Ищем заметку с таким slug
            target_note = db.query(models.Note).filter(models.Note.slug == target_slug).first()
            if target_note and target_note.id != note.id:
                # Создаем связь
                note_link = models.NoteLink(
                    source_note_id=note.id,
                    target_note_slug=target_slug,
                    link_text=link_text
                )
                db.add(note_link)

db.commit()
print("🔗 Вики-ссылки созданы")

db.close()
print("\n✅ Готово! Тестовые данные загружены.")