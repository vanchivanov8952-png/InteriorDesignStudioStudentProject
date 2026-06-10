class WorkflowMonitor {
    constructor(projectId, updateInterval = 5000) {
        this.projectId = projectId;
        this.updateInterval = updateInterval;
        this.intervalId = null;
    }

    start() {
        this.intervalId = setInterval(() => {
            this.fetchStatus();
        }, this.updateInterval);
    }

    stop() {
        if (this.intervalId) {
            clearInterval(this.intervalId);
            this.intervalId = null;
        }
    }

    async fetchStatus() {
        try {
            const response = await fetch(`/api/project-tasks/${this.projectId}/`);
            const data = await response.json();
            this.updateUI(data);
        } catch (error) {
            console.error('Ошибка при получении статуса:', error);
        }
    }

    updateUI(data) {
        // Обновляем статус проекта
        const statusElement = document.getElementById('project-status');
        if (statusElement) {
            statusElement.textContent = data.project_status;
        }

        // Обновляем прогресс
        const completedTasks = data.tasks.filter(t => t.status === 'COMPLETED').length;
        const totalTasks = data.tasks.length;
        const progress = totalTasks > 0 ? (completedTasks / totalTasks * 100) : 0;

        const progressBar = document.getElementById('progress-bar');
        if (progressBar) {
            progressBar.style.width = `${progress}%`;
            progressBar.textContent = `${Math.round(progress)}%`;
        }

        // Обновляем таблицу задач
        this.updateTasksTable(data.tasks);
    }

    updateTasksTable(tasks) {
        const tableBody = document.getElementById('tasks-table-body');
        if (!tableBody) return;

        tableBody.innerHTML = '';
        tasks.forEach((task, index) => {
            const row = tableBody.insertRow();
            row.className = task.status === 'COMPLETED' ? 'table-success' : '';

            row.insertCell(0).textContent = index + 1;
            row.insertCell(1).textContent = task.name;
            row.insertCell(2).textContent = task.description;

            const statusCell = row.insertCell(3);
            const statusBadge = this.createStatusBadge(task.status);
            statusCell.appendChild(statusBadge);

            row.insertCell(4).textContent = task.assigned_to || '-';
            row.insertCell(5).textContent = task.completed_at || '-';
        });
    }

    createStatusBadge(status) {
        const badge = document.createElement('span');
        badge.className = 'badge';

        switch(status) {
            case 'COMPLETED':
                badge.classList.add('bg-success');
                badge.textContent = 'Выполнена';
                break;
            case 'IN_PROGRESS':
                badge.classList.add('bg-warning');
                badge.textContent = 'В процессе';
                break;
            case 'REJECTED':
                badge.classList.add('bg-danger');
                badge.textContent = 'Отклонена';
                break;
            default:
                badge.classList.add('bg-secondary');
                badge.textContent = status;
        }

        return badge;
    }
}

// Автоматический запуск мониторинга на странице результатов
document.addEventListener('DOMContentLoaded', () => {
    const projectIdElement = document.getElementById('project-id');
    if (projectIdElement) {
        const projectId = projectIdElement.value;
        const monitor = new WorkflowMonitor(projectId, 3000); // Обновление каждые 3 секунды
        monitor.start();
    }
});