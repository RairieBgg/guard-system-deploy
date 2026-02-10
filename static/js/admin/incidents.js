// Открыть форму создания инцидента
function showCreateForm() {
    document.getElementById('incidentModal').style.display = 'block';
}

// Закрыть модальное окно
function closeModal() {
    document.getElementById('incidentModal').style.display = 'none';
}

// Сохранить новый инцидент
async function saveIncident(e) {
    e.preventDefault();
    const formData = new FormData(document.getElementById('incidentForm'));

    try {
        const res = await fetch('/admin/api/incident', {
            method: 'POST',
            body: formData
        });

        const data = await res.json();

        if (data.success) {
            alert(data.message);
            location.reload(); // Перезагрузка для обновления списка
        } else {
            alert('Ошибка: ' + data.message);
        }
    } catch (err) {
        console.error('Ошибка:', err);
        alert('Не удалось отправить данные');
    }
}

// Закрыть или открыть инцидент
async function closeIncident(incidentId) {
    if (!confirm('Изменить статус инцидента?')) return;

    try {
        const res = await fetch(`/admin/api/incident/${incidentId}/toggle`, {
            method: 'POST'
        });

        const data = await res.json();

        if (data.success) {
            alert(data.message);
            location.reload();
        } else {
            alert(data.message);
        }
    } catch (err) {
        console.error('Ошибка:', err);
        alert('Ошибка сети');
    }
}

// Фильтрация инцидентов по типу и статусу
function filterIncidents() {
    const typeFilter = document.getElementById('typeFilter').value;
    const statusFilter = document.getElementById('statusFilter').value;
    const searchQuery = document.getElementById('searchInput').value.toLowerCase();

    document.querySelectorAll('.incident-card').forEach(card => {
        const type = card.getAttribute('data-type');
        const status = card.getAttribute('data-status');
        const text = card.textContent.toLowerCase();

        const matchesType = !typeFilter || type === typeFilter;
        const matchesStatus = !statusFilter || status === statusFilter;
        const matchesSearch = !searchQuery || text.includes(searchQuery);

        if (matchesType && matchesStatus && matchesSearch) {
            card.style.display = 'block';
        } else {
            card.style.display = 'none';
        }
    });
}

// Поиск в реальном времени
document.getElementById('searchInput').addEventListener('input', filterIncidents);

// При загрузке страницы устанавливаем сегодняшнюю дату по умолчанию (если есть поле с датой)
document.addEventListener('DOMContentLoaded', () => {
    const today = new Date().toISOString().split('T')[0];
    const dateInputs = document.querySelectorAll('input[type="date"]');
    dateInputs.forEach(input => {
        if (!input.value) input.value = today;
    });
});