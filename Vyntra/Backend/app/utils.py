# Backend/app/utils.py
import re
import unicodedata
from typing import List

def extract_wiki_links(text: str) -> List[str]:
    """Извлекает вики-ссылки формата [[Название]] из текста"""
    if not text:
        return []
    
    # Регулярное выражение для поиска [[...]]
    pattern = r'\[\[([^\[\]]+?)\]\]'
    matches = re.findall(pattern, text)
    
    # Убираем дубликаты
    return list(set(matches))

def generate_slug(text: str) -> str:
    """Генерирует slug из текста"""
    if not text:
        return ""
    
    # Приводим к нижнему регистру
    text = text.lower()
    
    # Нормализуем Unicode (преобразуем символы с диакритиками)
    text = unicodedata.normalize('NFKD', text)
    text = ''.join([c for c in text if not unicodedata.combining(c)])
    
    # Заменяем не-буквенно-цифровые символы на дефисы
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[-\s]+', '-', text)
    
    # Убираем дефисы в начале и конце
    text = text.strip('-')
    
    # Если после обработки строка пустая, возвращаем 'note'
    return text if text else 'note'