// Backend/app/static/app.js - МИНИМАЛЬНЫЙ И РАБОЧИЙ

// ======================
// 1. СОСТОЯНИЕ ПРИЛОЖЕНИЯ
// ======================
let notes = [];          // Все заметки
let currentNote = null;  // Текущая выбранная заметка

// ======================
// 2. ОСНОВНЫЕ ФУНКЦИИ
// ======================

// 2.1 Обновление списка заметок
function updateNotesList() {
	const list = document.getElementById('notesList');
	if (!list) return;

	list.innerHTML = '';

	notes.forEach(note => {
		const item = document.createElement('div');
		item.className = 'note-item';
		if (currentNote && currentNote.id === note.id) {
			item.classList.add('active');
		}

		item.innerHTML = `
            <div class="note-title">${note.title || 'Без названия'}</div>
            <div class="note-excerpt">${(note.content || '').substring(0, 50)}...</div>
        `;

		item.addEventListener('click', () => selectNote(note));
		list.appendChild(item);
	});
}

// 2.2 Выбор заметки
function selectNote(note) {
	currentNote = note;

	// Заполняем поля редактора
	const titleInput = document.getElementById('noteTitle');
	const editor = document.getElementById('noteEditor');

	if (titleInput) titleInput.value = note.title || '';
	if (editor) editor.value = note.content || '';

	// Обновляем список (подсветка активной)
	updateNotesList();
}

// 2.3 Создание новой заметки
async function createNewNote() {
	const titleInput = document.getElementById('newNoteTitle');
	const title = titleInput ? titleInput.value.trim() : '';

	if (!title) {
		alert('Введите название заметки');
		return;
	}

	try {
		// Отправляем запрос к API
		const response = await fetch('/api/notes/', {
			method: 'POST',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({
				title: title,
				content: '',
				tags: []
			})
		});

		if (response.ok) {
			const newNote = await response.json();

			// Добавляем в начало списка
			notes.unshift(newNote);

			// Обновляем интерфейс
			updateNotesList();

			// Выбираем новую заметку
			selectNote(newNote);

			// Закрываем модальное окно
			hideCreateNoteModal();

			alert('✅ Заметка создана!');
		} else {
			alert('❌ Ошибка сервера');
		}
	} catch (error) {
		alert('🌐 Сетевая ошибка');
	}
}

// 2.4 Сохранение заметки
async function saveCurrentNote() {
	if (!currentNote) {
		alert('Выберите заметку для сохранения');
		return;
	}

	const titleInput = document.getElementById('noteTitle');
	const editor = document.getElementById('noteEditor');

	if (!titleInput || !editor) return;

	try {
		const response = await fetch(`/api/notes/${currentNote.slug}`, {
			method: 'PUT',
			headers: {
				'Content-Type': 'application/json'
			},
			body: JSON.stringify({
				title: titleInput.value,
				content: editor.value,
				tags: currentNote.tags || []
			})
		});

		if (response.ok) {
			const updatedNote = await response.json();

			// Обновляем в массиве
			const index = notes.findIndex(n => n.id === currentNote.id);
			if (index !== -1) {
				notes[index] = updatedNote;
				currentNote = updatedNote;
			}

			alert('💾 Заметка сохранена!');
		} else {
			alert('❌ Ошибка сохранения');
		}
	} catch (error) {
		alert('🌐 Сетевая ошибка');
	}
}

// 2.5 Удаление заметки
async function deleteCurrentNote() {
	if (!currentNote) {
		alert('Выберите заметку для удаления');
		return;
	}

	if (!confirm(`Удалить заметку "${currentNote.title}"?`)) {
		return;
	}

	try {
		const response = await fetch(`/api/notes/${currentNote.slug}`, {
			method: 'DELETE'
		});

		if (response.ok) {
			// Удаляем из массива
			notes = notes.filter(n => n.id !== currentNote.id);
			currentNote = null;

			// Очищаем редактор
			const titleInput = document.getElementById('noteTitle');
			const editor = document.getElementById('noteEditor');
			if (titleInput) titleInput.value = '';
			if (editor) editor.value = '';

			// Обновляем список
			updateNotesList();

			alert('🗑️ Заметка удалена!');
		} else {
			alert('❌ Ошибка удаления');
		}
	} catch (error) {
		alert('🌐 Сетевая ошибка');
	}
}

// ======================
// 3. РАБОТА С МОДАЛЬНЫМИ ОКНАМИ
// ======================

// 3.1 Показать модальное окно создания
function showCreateNoteModal() {
	const modal = document.getElementById('createNoteModal');
	const titleInput = document.getElementById('newNoteTitle');

	if (modal) modal.classList.add('show');
	if (titleInput) {
		titleInput.value = '';
		titleInput.focus();
	}
}

// 3.2 Скрыть модальное окно
function hideCreateNoteModal() {
	const modal = document.getElementById('createNoteModal');
	if (modal) modal.classList.remove('show');
}

// ======================
// 4. ИНИЦИАЛИЗАЦИЯ
// ======================

// 4.1 Загрузка заметок с сервера
async function loadNotesFromServer() {
	try {
		const response = await fetch('/api/notes/');
		if (response.ok) {
			notes = await response.json();
			updateNotesList();

			// Если есть заметки, выбираем первую
			if (notes.length > 0) {
				selectNote(notes[0]);
			}
		}
	} catch (error) {
		console.log('Не удалось загрузить заметки, используем демо-данные');
		// Демо-данные
		notes = [
			{
				id: 1,
				title: "Добро пожаловать в Vyntra",
				content: "Создавайте заметки, используйте [[вики-ссылки]]",
				slug: "welcome",
				tags: []
			}
		];
		updateNotesList();
		if (notes.length > 0) selectNote(notes[0]);
	}
}

// 4.2 Настройка всех обработчиков событий
function setupAllEventListeners() {
	// Кнопка "Новая заметка"
	const newNoteBtn = document.getElementById('newNoteBtn');
	if (newNoteBtn) {
		newNoteBtn.addEventListener('click', showCreateNoteModal);
	}

	// Кнопки в модальном окне
	const createBtn = document.getElementById('createBtn');
	const closeBtn = document.getElementById('closeModalBtn');
	const cancelBtn = document.getElementById('cancelBtn');

	if (createBtn) createBtn.addEventListener('click', createNewNote);
	if (closeBtn) closeBtn.addEventListener('click', hideCreateNoteModal);
	if (cancelBtn) cancelBtn.addEventListener('click', hideCreateNoteModal);

	// Кнопки редактора
	const saveBtn = document.getElementById('saveBtn');
	const deleteBtn = document.getElementById('deleteBtn');

	if (saveBtn) saveBtn.addEventListener('click', saveCurrentNote);
	if (deleteBtn) deleteBtn.addEventListener('click', deleteCurrentNote);

	// Закрытие модального окна по клику вне его
	const modal = document.getElementById('createNoteModal');
	if (modal) {
		modal.addEventListener('click', (event) => {
			if (event.target === modal) {
				hideCreateNoteModal();
			}
		});
	}
}

// 4.3 Запуск приложения
document.addEventListener('DOMContentLoaded', () => {
	console.log('Vyntra запускается...');

	// 1. Настраиваем обработчики
	setupAllEventListeners();

	// 2. Загружаем заметки
	loadNotesFromServer();

	console.log('Vyntra готов к работе!');
});