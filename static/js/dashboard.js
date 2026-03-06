let activityChart;

function initChart() {
    const ctx = document.getElementById('activityChart').getContext('2d');
    
    Chart.defaults.color = '#8b949e';
    Chart.defaults.font.family = 'Inter';

    activityChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Camera Activity',
                    borderColor: '#58a6ff',
                    backgroundColor: 'rgba(88, 166, 255, 0.1)',
                    data: [],
                    fill: true,
                    tension: 0.4
                },
                {
                    label: 'Mic Activity',
                    borderColor: '#3fb950',
                    backgroundColor: 'rgba(63, 185, 80, 0.1)',
                    data: [],
                    fill: true,
                    tension: 0.4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: '#30363d' }
                },
                x: {
                    grid: { display: false }
                }
            },
            plugins: {
                legend: { position: 'top' }
            }
        }
    });
}

async function fetchData() {
    try {
        const res = await fetch('/api/data');
        const data = await res.json();
        updateDashboard(data);
    } catch (err) {
        console.error("Error fetching data:", err);
    }
}

function updateDashboard(data) {
    document.getElementById('stat-cam').textContent = data.stats.camera_accesses;
    document.getElementById('stat-mic').textContent = data.stats.microphone_accesses;
    document.getElementById('stat-sus').textContent = data.stats.suspicious_flags;

    const tbody = document.getElementById('logs-body');
    tbody.innerHTML = '';
    
    data.logs.slice(0, 15).forEach(log => {
        const tr = document.createElement('tr');
        
        const time = new Date(log.timestamp).toLocaleTimeString();
        let appClass = log.suspicious ? 'suspicious' : '';
        let appName = log.app_name + (log.suspicious ? ' (Suspicious)' : '');
        
        let devClass = log.device === 'Camera' ? 'device-cam' : 'device-mic';

        tr.innerHTML = `
            <td>${time}</td>
            <td class="${appClass}">${appName}</td>
            <td class="${devClass}">${log.device}</td>
            <td>${log.status}</td>
        `;
        tbody.appendChild(tr);
    });

    const now = new Date();
    const labels = [];
    const camData = [];
    const micData = [];
    
    for (let i = 10; i >= 0; i--) {
        const d = new Date(now.getTime() - i * 60000);
        labels.push(d.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}));
        
        const minuteStart = d.getTime();
        const minuteEnd = minuteStart + 60000;
        
        let cam = 0;
        let mic = 0;
        
        data.logs.forEach(l => {
            const time = new Date(l.timestamp).getTime();
            if (time >= minuteStart && time < minuteEnd && l.status === 'Started') {
                if(l.device === 'Camera') cam++;
                if(l.device === 'Microphone') mic++;
            }
        });
        
        camData.push(cam);
        micData.push(mic);
    }
    
    activityChart.data.labels = labels;
    activityChart.data.datasets[0].data = camData;
    activityChart.data.datasets[1].data = micData;
    activityChart.update();
}

initChart();
fetchData();
setInterval(fetchData, 5000);
