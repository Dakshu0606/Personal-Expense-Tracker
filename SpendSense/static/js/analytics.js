// Analytics and chart functionality

let monthlyChart = null;
let categoryChart = null;

function initializeCharts() {
    initializeMonthlyChart();
    initializeCategoryChart();
}

function initializeMonthlyChart() {
    const ctx = document.getElementById('monthlyChart');
    if (!ctx) return;

    const currentYear = new Date().getFullYear();
    
    // Destroy existing chart if it exists
    if (monthlyChart) {
        monthlyChart.destroy();
    }

    monthlyChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                    'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
            datasets: [{
                label: 'Monthly Expenses',
                data: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                borderColor: 'rgb(13, 110, 253)',
                backgroundColor: 'rgba(13, 110, 253, 0.1)',
                borderWidth: 2,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: `Expenses for ${currentYear}`,
                    color: '#fff'
                },
                legend: {
                    labels: {
                        color: '#fff'
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        color: '#fff',
                        callback: function(value) {
                            return '$' + value.toFixed(2);
                        }
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    }
                },
                x: {
                    ticks: {
                        color: '#fff'
                    },
                    grid: {
                        color: 'rgba(255, 255, 255, 0.1)'
                    }
                }
            }
        }
    });

    // Load initial data
    updateMonthlyChart(currentYear);
}

function initializeCategoryChart() {
    const ctx = document.getElementById('categoryChart');
    if (!ctx) return;

    // Destroy existing chart if it exists
    if (categoryChart) {
        categoryChart.destroy();
    }

    categoryChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: [],
            datasets: [{
                data: [],
                backgroundColor: [
                    '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0',
                    '#9966FF', '#FF9F40', '#FF6384', '#C9CBCF',
                    '#4BC0C0', '#36A2EB'
                ],
                borderWidth: 2,
                borderColor: '#000'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                title: {
                    display: false
                },
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#fff',
                        usePointStyle: true,
                        padding: 15
                    }
                }
            }
        }
    });

    // Load initial data
    const currentYear = new Date().getFullYear();
    const currentMonth = new Date().getMonth() + 1;
    updateCategoryChart(currentYear, currentMonth);
}

async function updateMonthlyChart(year) {
    if (!monthlyChart) return;

    try {
        showChartLoading('monthlyChart');
        
        const response = await fetch(`/api/chart-data?type=monthly&year=${year}`);
        const data = await response.json();

        if (data.error) {
            console.error('Error fetching monthly data:', data.error);
            return;
        }

        monthlyChart.data.labels = data.labels;
        monthlyChart.data.datasets[0].data = data.data;
        monthlyChart.options.plugins.title.text = `Expenses for ${year}`;
        monthlyChart.update();

        hideChartLoading('monthlyChart');
    } catch (error) {
        console.error('Error updating monthly chart:', error);
        hideChartLoading('monthlyChart');
        showChartError('monthlyChart', 'Failed to load monthly data');
    }
}

async function updateCategoryChart(year, month) {
    if (!categoryChart) return;

    try {
        showChartLoading('categoryChart');
        
        const response = await fetch(`/api/chart-data?type=category&year=${year}&month=${month}`);
        const data = await response.json();

        if (data.error) {
            console.error('Error fetching category data:', data.error);
            return;
        }

        if (data.labels.length === 0) {
            // Show empty state
            categoryChart.data.labels = ['No expenses'];
            categoryChart.data.datasets[0].data = [1];
            categoryChart.data.datasets[0].backgroundColor = ['#6c757d'];
        } else {
            categoryChart.data.labels = data.labels;
            categoryChart.data.datasets[0].data = data.data;
            categoryChart.data.datasets[0].backgroundColor = [
                '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0',
                '#9966FF', '#FF9F40', '#FF6384', '#C9CBCF',
                '#4BC0C0', '#36A2EB'
            ].slice(0, data.labels.length);
        }

        categoryChart.update();
        hideChartLoading('categoryChart');
    } catch (error) {
        console.error('Error updating category chart:', error);
        hideChartLoading('categoryChart');
        showChartError('categoryChart', 'Failed to load category data');
    }
}

function showChartLoading(chartId) {
    const canvas = document.getElementById(chartId);
    const container = canvas.parentElement;
    
    // Create loading overlay if it doesn't exist
    let overlay = container.querySelector('.chart-loading');
    if (!overlay) {
        overlay = document.createElement('div');
        overlay.className = 'chart-loading d-flex justify-content-center align-items-center position-absolute w-100 h-100';
        overlay.style.backgroundColor = 'rgba(0, 0, 0, 0.7)';
        overlay.style.top = '0';
        overlay.style.left = '0';
        overlay.innerHTML = '<div class="text-white"><i class="fas fa-spinner fa-spin fa-2x"></i><br><small>Loading...</small></div>';
        container.style.position = 'relative';
        container.appendChild(overlay);
    }
    
    overlay.style.display = 'flex';
}

function hideChartLoading(chartId) {
    const canvas = document.getElementById(chartId);
    const container = canvas.parentElement;
    const overlay = container.querySelector('.chart-loading');
    
    if (overlay) {
        overlay.style.display = 'none';
    }
}

function showChartError(chartId, message) {
    const canvas = document.getElementById(chartId);
    const container = canvas.parentElement;
    
    // Remove existing error overlay
    const existingError = container.querySelector('.chart-error');
    if (existingError) {
        existingError.remove();
    }
    
    // Create error overlay
    const errorOverlay = document.createElement('div');
    errorOverlay.className = 'chart-error d-flex justify-content-center align-items-center position-absolute w-100 h-100';
    errorOverlay.style.backgroundColor = 'rgba(220, 53, 69, 0.1)';
    errorOverlay.style.top = '0';
    errorOverlay.style.left = '0';
    errorOverlay.innerHTML = `
        <div class="text-center text-danger">
            <i class="fas fa-exclamation-triangle fa-2x"></i><br>
            <small>${message}</small>
        </div>
    `;
    
    container.style.position = 'relative';
    container.appendChild(errorOverlay);
    
    // Auto-remove error after 3 seconds
    setTimeout(() => {
        errorOverlay.remove();
    }, 3000);
}

// Export chart data functionality
function exportChartData(chartType) {
    const data = chartType === 'monthly' ? monthlyChart.data : categoryChart.data;
    const csvContent = generateCSV(data, chartType);
    downloadCSV(csvContent, `${chartType}_expenses_${new Date().getFullYear()}.csv`);
}

function generateCSV(data, chartType) {
    let csv = '';
    
    if (chartType === 'monthly') {
        csv = 'Month,Amount\n';
        data.labels.forEach((label, index) => {
            csv += `${label},${data.datasets[0].data[index]}\n`;
        });
    } else {
        csv = 'Category,Amount\n';
        data.labels.forEach((label, index) => {
            csv += `${label},${data.datasets[0].data[index]}\n`;
        });
    }
    
    return csv;
}

function downloadCSV(content, filename) {
    const blob = new Blob([content], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.click();
    window.URL.revokeObjectURL(url);
}

// Refresh charts functionality
function refreshCharts() {
    const currentYear = document.getElementById('yearSelect').value;
    const currentMonth = document.getElementById('monthSelect').value;
    
    updateMonthlyChart(currentYear);
    updateCategoryChart(currentYear, currentMonth);
}

// Auto-refresh charts every 30 seconds if data might have changed
setInterval(() => {
    if (document.visibilityState === 'visible') {
        refreshCharts();
    }
}, 30000);
