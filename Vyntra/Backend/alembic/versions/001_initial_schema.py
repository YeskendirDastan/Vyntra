# backend/alembic/versions/001_initial_schema.py
"""Initial schema with notes, tags, and links

Revision ID: 001
Revises: 
Create Date: 2024-01-15 10:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic
revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Таблица заметок (без user_id)
    op.create_table('notes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('title', sa.String(length=500), nullable=False),
        sa.Column('content', sa.Text(), nullable=True),
        sa.Column('slug', sa.String(length=600), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('slug')
    )
    
    # Индексы для заметок
    op.create_index(op.f('ix_notes_created_at'), 'notes', ['created_at'], unique=False)
    op.create_index(op.f('ix_notes_slug'), 'notes', ['slug'], unique=True)
    op.create_index(op.f('ix_notes_title'), 'notes', ['title'], unique=False)
    op.create_index(op.f('ix_notes_updated_at'), 'notes', ['updated_at'], unique=False)
    
    # Таблица тегов
    op.create_table('tags',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('color', sa.String(length=7), server_default='#3498db', nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('name')
    )
    
    # Таблица связей многие-ко-многим: заметки-теги
    op.create_table('note_tags',
        sa.Column('note_id', sa.Integer(), nullable=False),
        sa.Column('tag_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['note_id'], ['notes.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['tag_id'], ['tags.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('note_id', 'tag_id')
    )
    
    # САМАЯ ВАЖНАЯ ТАБЛИЦА: вики-ссылки между заметками
    op.create_table('note_links',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('source_note_id', sa.Integer(), nullable=False),
        sa.Column('target_note_slug', sa.String(length=600), nullable=False),
        sa.Column('link_text', sa.String(length=255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=True),
        sa.ForeignKeyConstraint(['source_note_id'], ['notes.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('source_note_id', 'target_note_slug', name='uq_note_link')
    )
    
    # Индексы для связей
    op.create_index(op.f('ix_note_links_source_note_id'), 'note_links', ['source_note_id'], unique=False)
    op.create_index(op.f('ix_note_links_target_note_slug'), 'note_links', ['target_note_slug'], unique=False)

def downgrade():
    op.drop_index(op.f('ix_note_links_target_note_slug'), table_name='note_links')
    op.drop_index(op.f('ix_note_links_source_note_id'), table_name='note_links')
    op.drop_table('note_links')
    op.drop_table('note_tags')
    op.drop_table('tags')
    op.drop_index(op.f('ix_notes_updated_at'), table_name='notes')
    op.drop_index(op.f('ix_notes_title'), table_name='notes')
    op.drop_index(op.f('ix_notes_slug'), table_name='notes')
    op.drop_index(op.f('ix_notes_created_at'), table_name='notes')
    op.drop_table('notes')