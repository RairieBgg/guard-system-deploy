document.addEventListener('DOMContentLoaded', () => {
    console.log("✅ admin/passes.js: DOM загружен");

    const modal = document.getElementById('passModal');
    const form = document.getElementById('passForm');

    // Установка сегодняшней даты по умолчанию
    const today = new Date().toISOString().split('T')[0];
    const issueDate = document.getElementById('issue_date');
    const expiryDate = document.getElementById('expiry_date');
    if (issueDate && !issueDate.value) issueDate.value = today;
    if (expiryDate && !expiryDate.value) expiryDate.value = today;

    // Показ модального окна
    window.showIssueForm = () => {
        document.getElementById('modalTitle').textContent = 'Выдать пропуск';
        document.getElementById('formAction').value = 'issue';
        form.reset();
        document.getElementById('issue_date').value = today;
        document.getElementById('expiry_date').value = today;
        updateFormFields();
        modal.classList.remove('hidden');
        document.body.style.overflow = 'hidden';
    };

    // Закрытие модального окна
    window.closeModal = () => {
        modal.classList.add('hidden');
        document.body.style.overflow = '';
    };

    // Переключение полей в зависимости от типа пропуска
    window.updateFormFields = () => {
        const type = document.getElementById('pass_type').value;
        document.getElementById('employeeField').style.display = type === 'permanent' ? 'block' : 'none';
        document.getElementById('guestFields').classList.toggle('hidden', type !== 'guest');
    };

    // Валидация поля
    function validateField(field) {
        if (!field) return false;
        const errorDiv = field.closest('.form-group')?.querySelector('.error-message');
        if (!errorDiv) return false;

        if (!field.checkValidity()) {
            field.classList.add('invalid');
            if (field.validity.valueMissing) {
                errorDiv.textContent = 'Обязательное поле';
            } else if (field.validity.tooShort) {
                errorDiv.textContent = 'Слишком коротко';
            } else {
                errorDiv.textContent = '';
            }
            return false;
        } else {
            field.classList.remove('invalid');
            errorDiv.textContent = '';
            return true;
        }
    }

    // Обработчики ввода
    form.querySelectorAll('input, select, textarea').forEach(field => {
        field.addEventListener('blur', () => validateField(field));
        field.addEventListener('input', () => {
            field.classList.remove('invalid');
            const errorDiv = field.closest('.form-group')?.querySelector('.error-message');
            if (errorDiv) errorDiv.textContent = '';
        });
    });

    // Отправка формы
    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        let valid = true;
        const fields = [
            document.getElementById('pass_number'),
            document.getElementById('issue_date'),
            document.getElementById('expiry_date'),
            document.getElementById('access_level')
        ];

        const passType = document.getElementById('pass_type').value;
        if (passType === 'permanent') {
            fields.push(document.getElementById('employee_id'));
        } else if (passType === 'guest') {
            fields.push(
                document.getElementById('visitor_fio'),
                document.getElementById('document_number'),
                document.getElementById('purpose')
            );
        }

        fields.forEach(f => { if (!validateField(f)) valid = false; });
        if (!valid) return;

        const formData = new FormData();
        formData.append('pass_number', document.getElementById('pass_number').value);
        formData.append('pass_type', passType);
        formData.append('issue_date', document.getElementById('issue_date').value);
        formData.append('expiry_date', document.getElementById('expiry_date').value);
        formData.append('access_level', document.getElementById('access_level').value);
        formData.append('nfc_uid', document.getElementById('nfc_uid').value);

        if (passType === 'permanent') {
            formData.append('employee_id', document.getElementById('employee_id').value);
        } else if (passType === 'guest') {
            formData.append('visitor_fio', document.getElementById('visitor_fio').value);
            formData.append('document_number', document.getElementById('document_number').value);
            formData.append('visitor_phone', document.getElementById('visitor_phone').value);
            formData.append('visitor_email', document.getElementById('visitor_email').value);
            formData.append('purpose', document.getElementById('purpose').value);
        }

        try {
            const res = await fetch('/admin/api/pass', {
                method: 'POST',
                body: formData
            });

            const data = await res.json();

            if (data.success) {
                alert(data.message);
                location.reload();
            } else {
                alert('Ошибка: ' + data.message);
            }
        } catch (err) {
            console.error('Ошибка:', err);
            alert('Не удалось отправить данные');
        }
    });

    // Блокировка/разблокировка
    window.togglePass = async (passId) => {
        if (!confirm('Заблокировать или разблокировать пропуск?')) return;
        try {
            const res = await fetch(`/admin/api/pass/${passId}/toggle`, { method: 'POST' });
            const data = await res.json();
            if (data.success) {
                alert(data.message);
                location.reload();
            } else {
                alert(data.message);
            }
        } catch (err) {
            alert('Ошибка сети');
        }
    };


     // Удаление — с проверкой статуса и правильным fetch
window.deletePass = async (passId) => {
    if (!confirm('Удалить пропуск? Это действие нельзя отменить.')) return;

    try {
        // Сначала проверяем статус
        const statusRes = await fetch(`/admin/api/pass/${passId}/status`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        if (!statusRes.ok) {
            const errorData = await statusRes.json().catch(() => ({}));
            alert(`Ошибка проверки статуса: ${errorData.message || 'Неизвестная ошибка'}`);
            return;
        }

        const { status } = await statusRes.json();

        if (status) {
            alert('❌ Нельзя удалить активный пропуск. Сначала заблокируйте его.');
            return;
        }

        // Если статус false (заблокирован) — удаляем
        const deleteRes = await fetch(`/admin/api/pass/${passId}`, {
            method: 'DELETE',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        const deleteData = await deleteRes.json().catch(() => ({
            success: false,
            message: 'Ошибка парсинга ответа'
        }));

        if (deleteRes.ok && deleteData.success) {
            alert(deleteData.message);
            document.getElementById(`pass-row-${passId}`).remove();
        } else {
            alert(`Ошибка удаления: ${deleteData.message || 'неизвестная ошибка'}`);
        }
    } catch (err) {
        console.error('Ошибка сети:', err);
        alert('Не удалось удалить пропуск. Проверьте подключение к серверу.');
    }
};
});