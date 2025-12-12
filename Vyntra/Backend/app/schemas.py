# Backend/app/schemas.py
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field

# ===== Базовые схемы =====
class TagBase(BaseModel):
    name: str
    color: Optional[str] = "#3498db"

class NoteBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    content: Optional[str] = ""

# ===== Схемы для запросов =====
class NoteCreate(NoteBase):
    tags: Optional[List[str]] = []

class NoteUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    content: Optional[str] = None
    tags: Optional[List[str]] = None

# ===== Схемы для ответов =====
class TagResponse(TagBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class NoteResponse(NoteBase):
    id: int
    slug: str
    created_at: datetime
    updated_at: datetime
    tags: List[TagResponse] = []
    
    class Config:
        from_attributes = True

class NoteDetailResponse(NoteResponse):
    outgoing_links: List[str] = []
    incoming_links: List[str] = []

class NoteLinkResponse(BaseModel):
    id: int
    source_note_id: int
    target_note_slug: str
    link_text: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class NoteLinksResponse(BaseModel):
    note: NoteResponse
    links: List[dict]
    nodes: List[dict]