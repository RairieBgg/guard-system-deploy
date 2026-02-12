document.getElementById('reportForm').onsubmit = async (e) => {
    e.preventDefault();
    const start = document.getElementById('start_date').value;
    const end = document.getElementById('end_date').value;
    const type = document.getElementById('type').value;

    document.getElementById('loading').style.display = 'block';
    document.getElementById('reportTable').style.display = 'none';
    document.getElementById('noData').style.display = 'none';

    try {
        const url = `/admin/api/report?start_date=${encodeURIComponent(start)}&end_date=${encodeURIComponent(end)}&type=${encodeURIComponent(type)}`;
        const res = await fetch(url);

        if (!res.ok) throw new Error('Ошибка сети');

        const data = await res.json();
        const tableBody = document.getElementById('tableBody');
        tableBody.innerHTML = '';

        if (data.report && data.report.length > 0) {
            data.report.forEach(row => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${row.id}</td>
                    <td>${new Date(row.entry_time).toLocaleString()}</td>
                    <td>${row.direction === 'in' ? 'Вход' : 'Выход'}</td>
                `;
                tableBody.appendChild(tr);
            });
            document.getElementById('reportTable').style.display = 'table';
        } else {
            document.getElementById('noData').style.display = 'block';
        }
    } catch (err) {
        alert('Ошибка загрузки данных');
        console.error(err);
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
};

// Установить сегодняшнюю дату по умолчанию
const today = new Date().toISOString().split('T')[0];
document.getElementById('start_date').value = today;
document.getElementById('end_date').value = today;