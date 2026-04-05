document.addEventListener('DOMContentLoaded', () => {
    let progressChart = null;
    let allocationChart = null;
    let localTasks = [];
    
    const todayStr = new Date().toISOString().split('T')[0];
    const defaultDeadlineEl = document.getElementById('inp-deadline');
    if(defaultDeadlineEl) {
        defaultDeadlineEl.value = new Date(new Date().setDate(new Date().getDate() + 3)).toISOString().split('T')[0];
    }

    const formAddTask = document.getElementById('add-task-form');
    const tasksListContainer = document.getElementById('tasks-list');
    
    const btnGenerate = document.getElementById('btn-generate');
    const btnLoadDemo = document.getElementById('btn-load-demo');
    const btnTrack = document.getElementById('btn-track');
    const statusMsg = document.getElementById('status-msg');
    
    const scheduleContainer = document.getElementById('schedule-container');
    const logsContainer = document.getElementById('logs-container');
    const taskSelect = document.getElementById('sim-task-select');

    function updateStats() {
        let totalEst = 0;
        let totalAct = 0;
        let totalDiff = 0;
        
        localTasks.forEach(t => {
            totalEst += t.estimated_hours;
            totalAct += t.actual_hours;
            totalDiff += t.base_difficulty;
        });
        
        const avgDiff = localTasks.length > 0 ? (totalDiff / localTasks.length).toFixed(1) : "0.0";
        
        document.getElementById('stat-total-est').textContent = totalEst.toFixed(1) + 'h';
        document.getElementById('stat-actual').textContent = totalAct.toFixed(1) + 'h';
        document.getElementById('stat-diff').textContent = avgDiff;
    }

    formAddTask.addEventListener('submit', (e) => {
        e.preventDefault();
        const subject = document.getElementById('inp-subject').value;
        const estHours = parseFloat(document.getElementById('inp-hours').value);
        const deadline = document.getElementById('inp-deadline').value;
        const diff = parseInt(document.getElementById('inp-diff').value);
        
        const newTask = {
            id: 'T' + Date.now(),
            subject: subject,
            estimated_hours: estHours,
            deadline: deadline,
            base_difficulty: diff,
            completed: false,
            actual_hours: 0
        };
        
        localTasks.push(newTask);
        renderTaskList();
        updateStats();
        updateChartsLocal();
        formAddTask.reset();
        document.getElementById('inp-deadline').value = new Date(new Date().setDate(new Date().getDate() + 3)).toISOString().split('T')[0];
    });

    function renderTaskList() {
        if (localTasks.length === 0) {
            tasksListContainer.innerHTML = '<p class="empty-text">No tasks added yet.</p>';
            taskSelect.innerHTML = '';
            return;
        }
        
        tasksListContainer.innerHTML = localTasks.map((t, idx) => `
            <div class="task-list-item">
                <div>
                    <strong>${t.subject}</strong> 
                    <span style="color:var(--text-muted); font-size:0.8rem; margin-left: 10px;">
                        ${t.estimated_hours}hrs • Due: ${t.deadline} • Diff: ${t.base_difficulty}
                    </span>
                </div>
                <button type="button" class="btn" style="padding:0.2rem 0.5rem; font-size:0.8rem;" onclick="removeTask(${idx})">Remove</button>
            </div>
        `).join('');
        
        taskSelect.innerHTML = localTasks.map(t => `<option value="${t.id}">${t.subject}</option>`).join('');
    }
    
    window.removeTask = function(idx) {
        localTasks.splice(idx, 1);
        renderTaskList();
        updateStats();
        updateChartsLocal();
    };

    btnLoadDemo.addEventListener('click', () => {
        const futureDate = (days) => {
            const d = new Date();
            d.setDate(d.getDate() + days);
            return d.toISOString().split('T')[0];
        };

        localTasks = [
            { id: "T1", subject: "Math Calculus", estimated_hours: 6.0, deadline: futureDate(5), base_difficulty: 8, completed: false, actual_hours: 0 },
            { id: "T2", subject: "Physics Mechanics", estimated_hours: 4.0, deadline: futureDate(3), base_difficulty: 7, completed: false, actual_hours: 0 },
            { id: "T3", subject: "History Essay", estimated_hours: 3.0, deadline: futureDate(2), base_difficulty: 4, completed: false, actual_hours: 0 }
        ];
        renderTaskList();
        updateStats();
        updateChartsLocal();
    });

    btnGenerate.addEventListener('click', async () => {
        if (localTasks.length === 0) return alert('Please add at least one task first.');
        
        statusMsg.textContent = "Setting constraints and running A* Planner...";
        scheduleContainer.innerHTML = '<p class="empty-text">Loading...</p>';
        
        const setupData = {
            tasks: localTasks,
            prefs: { 
                max_hours_per_day: parseFloat(document.getElementById('inp-max-hours').value || 6.0),
                chronotype: document.getElementById('inp-chronotype').value
            },
            current_date: todayStr
        };
        
        let res = await fetch('/api/setup', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(setupData)
        });
        
        if (!res.ok) return statusMsg.textContent = "Error setting up system constraints.";
        
        res = await fetch('/api/plan', { method: 'POST' });
        if (res.ok) {
            const data = await res.json();
            statusMsg.textContent = "Optimal plan strategically generated.";
            renderSchedule(data.schedule);
            renderLogs(data.logs);
            fetchServerStateData();
        } else {
            statusMsg.textContent = "Error generating heuristic plan.";
        }
    });

    btnTrack.addEventListener('click', async () => {
        const taskId = taskSelect.value;
        const actualHours = parseFloat(document.getElementById('sim-hours').value || 0);
        const completed = document.getElementById('sim-completed').checked;

        if (!taskId) return alert('Select a task to track.');

        statusMsg.textContent = "Injecting feedback into Adaptive Agent...";
        
        const res = await fetch('/api/track', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ task_id: taskId, actual_hours: actualHours, completed: completed })
        });

        if (res.ok) {
            const resultMsg = await res.json();
            statusMsg.textContent = "Replanning triggered...";
            
            await fetchServerStateData();
            btnGenerate.click();
        }
    });

    function renderSchedule(slots) {
        if (!slots || slots.length === 0) {
            scheduleContainer.innerHTML = '<p class="empty-text">All tasks completed or goal unreachable!</p>';
            return;
        }

        let html = '';
        slots.forEach((s, idx) => {
            const tsk = localTasks.find(t => t.id === s.task_id);
            const sub = tsk ? tsk.subject : s.task_id;
            html += `<div class="slot-item animate-in" style="animation-delay: ${idx * 0.08}s">
                <div class="slot-top">
                    <strong>${s.date}</strong>
                    <span style="font-weight:600; color:var(--text-main);">${s.hours}h</span>
                </div>
                <div class="slot-bottom">
                    <span>${sub}</span>
                    <span class="slot-badge">${s.session_window}</span>
                </div>
            </div>`;
        });
        scheduleContainer.innerHTML = html;
    }

    function renderLogs(logs) {
        if (!logs || logs.length === 0) {
            logsContainer.innerHTML = '<p class="empty-text">No logs.</p>';
            return;
        }
        logsContainer.innerHTML = logs.map((log, idx) => {
            let reasonStr = log.reasoning.replace(/\[(.*?)\]/, '<strong>[$1]</strong>');
            return `<div class="log-item animate-in" style="animation-delay: ${idx * 0.05}s">${reasonStr}</div>`;
        }).join('');
    }

    async function fetchServerStateData() {
        const res = await fetch('/api/state');
        if (!res.ok) return;
        const state = await res.json();
        localTasks = state.tasks;
        
        // Sync DOM elements that might have been dynamically mutated by the backend
        if (state.prefs && state.prefs.max_hours_per_day) {
            document.getElementById('inp-max-hours').value = state.prefs.max_hours_per_day;
        }
        
        renderTaskList();
        updateStats();
        updateChartsLocal();
    }

    const btnChaos = document.getElementById('btn-chaos');
    const chaosMsg = document.getElementById('chaos-msg');
    
    if (btnChaos) {
        btnChaos.addEventListener('click', async () => {
            chaosMsg.textContent = "Injecting Chaos...";
            const panel = document.querySelector('.adaptive-panel');
            panel.classList.add('shake-anim');
            setTimeout(() => panel.classList.remove('shake-anim'), 500);

            const res = await fetch('/api/chaos', { method: 'POST' });
            if (res.ok) {
                const data = await res.json();
                chaosMsg.textContent = data.message;
                await fetchServerStateData();
                setTimeout(() => btnGenerate.click(), 500);
            } else {
                chaosMsg.textContent = "Failed. No active tasks to perturb.";
            }
        });
    }

    function updateChartsLocal() {
        const labels = localTasks.map(t => t.subject);
        const estimated = localTasks.map(t => t.estimated_hours);
        const actual = localTasks.map(t => t.actual_hours);

        const ctx1 = document.getElementById('progressChart').getContext('2d');
        if (progressChart) progressChart.destroy();

        progressChart = new Chart(ctx1, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [
                    {
                        label: 'Estimated (Remaining/Total)',
                        data: estimated,
                        backgroundColor: '#E2DCD0',
                        borderColor: '#C2B8A3',
                        borderWidth: 1
                    },
                    {
                        label: 'Actual (Spent)',
                        data: actual,
                        backgroundColor: '#A88165',
                        borderColor: '#8C6A53',
                        borderWidth: 1
                    }
                ]
            },
            options: { responsive: true, maintainAspectRatio: false }
        });

        const ctx2 = document.getElementById('allocationChart').getContext('2d');
        if (allocationChart) allocationChart.destroy();
        
        allocationChart = new Chart(ctx2, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: estimated,
                    backgroundColor: ['#3D2C23', '#5E4436', '#8C6A53', '#A88165', '#C2B8A3', '#E2DCD0'],
                    borderWidth: 1
                }]
            },
            options: { responsive: true, maintainAspectRatio: false, cutout: '70%' }
        });
    }

    // Initialize with stats
    updateStats();
});
