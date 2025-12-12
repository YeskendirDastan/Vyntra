# Backend/app/main.py
import re
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, status, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import or_
import os

import models
import schemas
from database import get_db, engine
from utils import extract_wiki_links, generate_slug

# Создаем таблицы в БД
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Vyntra API",
    description="Система управления знаниями с вики-ссылками",
    version="1.0.0"
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене укажите конкретные домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем статические файлы (фронтенд)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Главная страница с фронтендом"""
    try:
        with open("static/index.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read(), status_code=200)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Vyntra API</h1><p>Фронтенд не найден. Проверьте папку static/</p>", status_code=200)

# ===== API для заметок =====
@app.post("/api/notes/", response_model=schemas.NoteResponse, status_code=status.HTTP_201_CREATED)
def create_note(note: schemas.NoteCreate, db: Session = Depends(get_db)):
    """Создать новую заметку"""
    # Генерируем slug из заголовка
    slug = generate_slug(note.title)
    
    # Проверяем, нет ли заметки с таким slug
    existing_note = db.query(models.Note).filter(models.Note.slug == slug).first()
    if existing_note:
        # Если существует, добавляем число
        counter = 1
        while True:
            new_slug = f"{slug}-{counter}"
            if not db.query(models.Note).filter(models.Note.slug == new_slug).first():
                slug = new_slug
                break
            counter += 1
    
    # Создаем заметку
    db_note = models.Note(
        title=note.title,
        content=note.content,
        slug=slug
    )
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    
    # Обрабатываем теги
    if note.tags:
        for tag_name in note.tags:
            tag = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
            if not tag:
                tag = models.Tag(name=tag_name)
                db.add(tag)
                db.commit()
                db.refresh(tag)
            db_note.tags.append(tag)
    
    # Извлекаем и создаем вики-ссылки
    if note.content:
        links = extract_wiki_links(note.content)
        for link_text in links:
            target_slug = generate_slug(link_text)
            # Создаем связь, даже если целевой заметки еще нет
            note_link = models.NoteLink(
                source_note_id=db_note.id,
                target_note_slug=target_slug,
                link_text=link_text
            )
            db.add(note_link)
    
    db.commit()
    db.refresh(db_note)
    return db_note

@app.get("/api/notes/", response_model=List[schemas.NoteResponse])
def read_notes(
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    tag: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Получить список заметок с фильтрацией"""
    query = db.query(models.Note)
    
    if search:
        query = query.filter(
            or_(
                models.Note.title.ilike(f"%{search}%"),
                models.Note.content.ilike(f"%{search}%")
            )
        )
    
    if tag:
        query = query.join(models.Note.tags).filter(models.Tag.name == tag)
    
    return query.order_by(models.Note.updated_at.desc()).offset(skip).limit(limit).all()

@app.get("/api/notes/{slug}", response_model=schemas.NoteDetailResponse)
def read_note(slug: str, db: Session = Depends(get_db)):
    """Получить заметку по slug"""
    note = db.query(models.Note).filter(models.Note.slug == slug).first()
    if note is None:
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    
    # Увеличиваем счетчик просмотров (если бы он был)
    return note

@app.put("/api/notes/{slug}", response_model=schemas.NoteResponse)
def update_note(slug: str, note_update: schemas.NoteUpdate, db: Session = Depends(get_db)):
    """Обновить заметку"""
    db_note = db.query(models.Note).filter(models.Note.slug == slug).first()
    if db_note is None:
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    
    # Обновляем поля
    update_data = note_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        if field == "title" and value != db_note.title:
            # Если меняется заголовок, обновляем slug
            setattr(db_note, field, value)
            db_note.slug = generate_slug(value)
        elif field != "slug":  # slug не обновляем напрямую
            setattr(db_note, field, value)
    
    # Обновляем теги
    if "tags" in update_data:
        db_note.tags.clear()
        if note_update.tags:
            for tag_name in note_update.tags:
                tag = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
                if not tag:
                    tag = models.Tag(name=tag_name)
                    db.add(tag)
                    db.commit()
                    db.refresh(tag)
                db_note.tags.append(tag)
    
    # Удаляем старые ссылки и создаем новые
    if "content" in update_data:
        # Удаляем старые ссылки
        db.query(models.NoteLink).filter(models.NoteLink.source_note_id == db_note.id).delete()
        
        # Создаем новые ссылки
        if db_note.content:
            links = extract_wiki_links(db_note.content)
            for link_text in links:
                target_slug = generate_slug(link_text)
                note_link = models.NoteLink(
                    source_note_id=db_note.id,
                    target_note_slug=target_slug,
                    link_text=link_text
                )
                db.add(note_link)
    
    db.commit()
    db.refresh(db_note)
    return db_note

@app.delete("/api/notes/{slug}")
def delete_note(slug: str, db: Session = Depends(get_db)):
    """Удалить заметку"""
    db_note = db.query(models.Note).filter(models.Note.slug == slug).first()
    if db_note is None:
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    
    db.delete(db_note)
    db.commit()
    return {"message": "Заметка удалена"}

# ===== API для графа связей =====
@app.get("/api/notes/{slug}/links", response_model=schemas.NoteLinksResponse)
def get_note_links(slug: str, db: Session = Depends(get_db)):
    """Получить связи заметки (для графа)"""
    note = db.query(models.Note).filter(models.Note.slug == slug).first()
    if note is None:
        raise HTTPException(status_code=404, detail="Заметка не найдена")
    
    # Исходящие ссылки (на какие заметки ссылается эта)
    outgoing = note.outgoing_links
    
    # Входящие ссылки (какие заметки ссылаются на эту)
    incoming = db.query(models.NoteLink).filter(
        models.NoteLink.target_note_slug == slug
    ).all()
    
    # Формируем ответ
    links_data = []
    nodes_data = [{"id": note.slug, "name": note.title, "type": "current"}]
    
    # Добавляем исходящие связи
    for link in outgoing:
        target_note = db.query(models.Note).filter(models.Note.slug == link.target_note_slug).first()
        if target_note:
            links_data.append({
                "source": note.slug,
                "target": target_note.slug,
                "type": "outgoing"
            })
            nodes_data.append({
                "id": target_note.slug,
                "name": target_note.title,
                "type": "linked"
            })
    
    # Добавляем входящие связи
    for link in incoming:
        source_note = db.query(models.Note).filter(models.Note.id == link.source_note_id).first()
        if source_note and source_note.slug != slug:  # Исключаем петли
            links_data.append({
                "source": source_note.slug,
                "target": note.slug,
                "type": "incoming"
            })
            nodes_data.append({
                "id": source_note.slug,
                "name": source_note.title,
                "type": "linked"
            })
    
    return {
        "note": schemas.NoteResponse.from_orm(note),
        "links": links_data,
        "nodes": nodes_data
    }

# ===== API для тегов =====
@app.get("/api/tags/", response_model=List[schemas.TagResponse])
def read_tags(db: Session = Depends(get_db)):
    """Получить все теги"""
    return db.query(models.Tag).all()

@app.get("/api/tags/{tag_name}/notes", response_model=List[schemas.NoteResponse])
def get_notes_by_tag(tag_name: str, db: Session = Depends(get_db)):
    """Получить заметки по тегу"""
    tag = db.query(models.Tag).filter(models.Tag.name == tag_name).first()
    if not tag:
        raise HTTPException(status_code=404, detail="Тег не найден")
    return tag.notes

# ===== API для поиска =====
@app.get("/api/search/")
def search_notes(
    q: str = Query(..., min_length=1, description="Поисковый запрос"),
    db: Session = Depends(get_db)
):
    """Полнотекстовый поиск по заметкам"""
    notes = db.query(models.Note).filter(
        or_(
            models.Note.title.ilike(f"%{q}%"),
            models.Note.content.ilike(f"%{q}%")
        )
    ).order_by(models.Note.updated_at.desc()).all()
    
    return {"query": q, "results": notes, "count": len(notes)}

# ===== Health check =====
@app.get("/health")
def health_check():
    """Проверка работоспособности API"""
    return {"status": "ok", "service": "Vyntra API"}