// static/js/admin/passes.js

function showIssueForm() {
    console.log("Модальное окно должно открыться");
    document.getElementById('modalTitle').textContent = 'Выдать пропуск';
    document.getElementById('formAction').value = 'issue';
    document.getElementById('passForm').reset();
    updateFormFields();
    document.getElementById('passModal').style.display = 'block';
}

function closeModal() {
    document.getElementById('passModal').style.display = 'none';
}

function updateFormFields() {
    const type = document.getElementById('pass_type').value;
    document.getElementById('employeeField').style.display = type === 'permanent' ? 'block' : 'none';
    document.getElementById('guestFields').style.display = type === 'guest' ? 'block' : 'none';
}

async function savePass(e) {
    e.preventDefault();
    const formData = new FormData();

    formData.append('pass_number', document.getElementById('pass_number').value);
    formData.append('pass_type', document.getElementById('pass_type').value);
    formData.append('issue_date', document.getElementById('issue_date').value);
    formData.append('expiry_date', document.getElementById('expiry_date').value);
    formData.append('access_level', document.getElementById('access_level').value);
    formData.append('nfc_uid', document.getElementById('nfc_uid').value);

    const passType = document.getElementById('pass_type').value;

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
}

async function togglePass(passId) {
    if (!confirm('Заблокировать или разблокировать пропуск?')) return;
    const res = await fetch(`/admin/api/pass/${passId}/toggle`, { method: 'POST' });
    const data = await res.json();
    if (data.success) {
        alert(data.message);
        location.reload();
    } else {
        alert(data.message);
    }
}

async function deletePass(passId) {
    if (!confirm('Удалить пропуск? Это действие нельзя отменить.')) return;
    const res = await fetch(`/admin/api/pass/${passId}`, { method: 'DELETE' });
    const data = await res.json();
    if (data.success) {
        alert(data.message);
        location.reload();
    } else {
        alert(data.message);
    }
}

// Установка сегодняшней даты по умолчанию
document.addEventListener('DOMContentLoaded', () => {
    const today = new Date().toISOString().split('T')[0];
    const issueDate = document.getElementById('issue_date');
    const expiryDate = document.getElementById('expiry_date');

    if (issueDate && !issueDate.value) issueDate.value = today;
    if (expiryDate && !expiryDate.value) expiryDate.value = today;
});