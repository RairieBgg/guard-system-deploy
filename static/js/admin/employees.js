function showAddForm() {
    document.getElementById('modalTitle').textContent = 'Добавить сотрудника';
    document.getElementById('formAction').value = 'add';
    document.getElementById('employeeForm').reset();
    document.getElementById('employeeId').value = '';
    document.getElementById('id_employee').value = '(авто)';
    document.getElementById('id_employee').setAttribute('readonly', true);
    document.getElementById('employeeModal').style.display = 'block';
}

function editEmployee(id) {
    fetch(`/admin/api/employee/${id}`)
        .then(res => res.json())
        .then(emp => {
            document.getElementById('modalTitle').textContent = 'Редактировать сотрудника';
            document.getElementById('formAction').value = 'edit';
            document.getElementById('employeeId').value = id;
            document.getElementById('id_employee').value = emp.id_employee;
            document.getElementById('id_employee').setAttribute('readonly', true);
            document.getElementById('fio').value = emp.fio;
            document.getElementById('position').value = emp.position;
            document.getElementById('department').value = emp.department;
            document.getElementById('phone').value = emp.phone || '';
            document.getElementById('email').value = emp.email || '';
            document.getElementById('hire_date').value = emp.hire_date.split('T')[0];
            document.getElementById('photo_path').value = emp.photo_path || '';
            document.getElementById('employeeModal').style.display = 'block';
        })
        .catch(err => {
            console.error('Ошибка:', err);
            alert('Не удалось загрузить данные сотрудника');
        });
}

function closeModal() {
    document.getElementById('employeeModal').style.display = 'none';
}

async function saveEmployee(e) {
    e.preventDefault();
    const action = document.getElementById('formAction').value;
    const formData = new FormData();

    formData.append('fio', document.getElementById('fio').value);
    formData.append('position', document.getElementById('position').value);
    formData.append('department', document.getElementById('department').value);
    formData.append('phone', document.getElementById('phone').value);
    formData.append('email', document.getElementById('email').value);
    formData.append('hire_date', document.getElementById('hire_date').value);
    formData.append('photo_path', document.getElementById('photo_path').value);

    const method = 'POST';
    const url = action === 'add'
        ? '/admin/api/employee'
        : `/admin/api/employee/${document.getElementById('employeeId').value}`;

    try {
        const res = await fetch(url, { method, body: formData });
        const data = await res.json();

        if (data.success) {
            alert(data.message);
            location.reload();
        } else {
            alert('Ошибка: ' + data.message);
        }
    } catch (err) {
        console.error('Ошибка:', err);
        alert('Сетевая ошибка');
    }
}