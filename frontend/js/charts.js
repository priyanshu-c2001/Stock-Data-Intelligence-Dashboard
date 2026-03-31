/**
 * Chart rendering module — Chart.js configurations for stock data.
 */
const StockCharts = {
    mainChart: null,
    compareChart: null,

    /** Color palette */
    colors: {
        blue: '#3b82f6',
        blueAlpha: 'rgba(59, 130, 246, 0.12)',
        cyan: '#06b6d4',
        cyanAlpha: 'rgba(6, 182, 212, 0.12)',
        green: '#10b981',
        greenAlpha: 'rgba(16, 185, 129, 0.12)',
        red: '#ef4444',
        redAlpha: 'rgba(239, 68, 68, 0.12)',
        amber: '#f59e0b',
        amberAlpha: 'rgba(245, 158, 11, 0.12)',
        purple: '#8b5cf6',
        purpleAlpha: 'rgba(139, 92, 246, 0.15)',
        grid: 'rgba(148, 163, 184, 0.06)',
        gridBorder: 'rgba(148, 163, 184, 0.1)',
        textMuted: '#475569',
        textSecondary: '#94a3b8',
    },

    /** Base chart options */
    getBaseOptions() {
        return {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            plugins: {
                legend: {
                    display: true,
                    position: 'top',
                    align: 'end',
                    labels: {
                        color: this.colors.textSecondary,
                        font: { family: "'Inter', sans-serif", size: 11, weight: '600' },
                        boxWidth: 12,
                        boxHeight: 3,
                        borderRadius: 2,
                        padding: 16,
                        usePointStyle: false,
                    },
                },
                tooltip: {
                    backgroundColor: 'rgba(15, 23, 42, 0.95)',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    titleFont: { family: "'Inter', sans-serif", size: 12, weight: '700' },
                    bodyFont: { family: "'JetBrains Mono', monospace", size: 11 },
                    padding: 12,
                    borderColor: 'rgba(148, 163, 184, 0.1)',
                    borderWidth: 1,
                    cornerRadius: 8,
                    displayColors: true,
                    boxWidth: 8,
                    boxHeight: 8,
                    boxPadding: 4,
                    callbacks: {
                        label: function(ctx) {
                            let label = ctx.dataset.label || '';
                            if (ctx.parsed.y !== null) {
                                if (label.includes('Volume')) {
                                    label += `: ${(ctx.parsed.y / 1e6).toFixed(2)}M`;
                                } else if (label.includes('Return')) {
                                    label += `: ${(ctx.parsed.y * 100).toFixed(2)}%`;
                                } else {
                                    label += `: ₹${ctx.parsed.y.toFixed(2)}`;
                                }
                            }
                            return label;
                        }
                    }
                },
            },
            scales: {
                x: {
                    type: 'time',
                    time: { unit: 'day', displayFormats: { day: 'MMM dd' } },
                    grid: { color: this.colors.grid, drawBorder: false },
                    ticks: {
                        color: this.colors.textMuted,
                        font: { family: "'JetBrains Mono', monospace", size: 10 },
                        maxRotation: 0,
                        maxTicksLimit: 12,
                    },
                    border: { display: false },
                },
                y: {
                    grid: { color: this.colors.grid, drawBorder: false },
                    ticks: {
                        color: this.colors.textMuted,
                        font: { family: "'JetBrains Mono', monospace", size: 10 },
                        callback: function(value) {
                            return '₹' + value.toLocaleString('en-IN');
                        },
                    },
                    border: { display: false },
                },
            },
        };
    },

    /** Create gradient fill */
    createGradient(ctx, color, alphaColor) {
        const gradient = ctx.createLinearGradient(0, 0, 0, 350);
        gradient.addColorStop(0, alphaColor);
        gradient.addColorStop(1, 'rgba(0, 0, 0, 0)');
        return gradient;
    },

    /**
     * Render the main stock chart.
     * @param {Array} data - Stock data array
     * @param {string} view - 'price' | 'volume' | 'returns'
     * @param {Array|null} predictions - Optional prediction data
     */
    renderMainChart(data, view = 'price', predictions = null) {
        const canvas = document.getElementById('main-chart');
        const ctx = canvas.getContext('2d');

        // Destroy previous chart
        if (this.mainChart) {
            this.mainChart.destroy();
        }

        const labels = data.map(d => d.date);
        const options = this.getBaseOptions();
        let datasets = [];

        if (view === 'price') {
            datasets = [
                {
                    label: 'Close Price',
                    data: data.map(d => d.close),
                    borderColor: this.colors.blue,
                    backgroundColor: this.createGradient(ctx, this.colors.blue, this.colors.blueAlpha),
                    borderWidth: 2,
                    fill: true,
                    tension: 0.3,
                    pointRadius: 0,
                    pointHoverRadius: 5,
                    pointHoverBackgroundColor: this.colors.blue,
                    pointHoverBorderColor: '#fff',
                    pointHoverBorderWidth: 2,
                },
                {
                    label: '7-Day MA',
                    data: data.map(d => d.ma_7),
                    borderColor: this.colors.amber,
                    borderWidth: 1.5,
                    borderDash: [6, 3],
                    fill: false,
                    tension: 0.3,
                    pointRadius: 0,
                    pointHoverRadius: 4,
                },
            ];

            // Add prediction line if available
            if (predictions && predictions.length > 0) {
                // Connect prediction to last historical point
                const lastClose = data[data.length - 1].close;
                const lastDate = data[data.length - 1].date;
                const predData = [
                    { x: lastDate, y: lastClose },
                    ...predictions.map(p => ({ x: p.date, y: p.predicted_close })),
                ];

                datasets.push({
                    label: 'AI Prediction',
                    data: predData,
                    borderColor: this.colors.purple,
                    backgroundColor: this.createGradient(ctx, this.colors.purple, this.colors.purpleAlpha),
                    borderWidth: 2,
                    borderDash: [4, 4],
                    fill: true,
                    tension: 0.3,
                    pointRadius: 0,
                    pointHoverRadius: 4,
                    pointHoverBackgroundColor: this.colors.purple,
                });

                // Extend labels to include prediction dates
                predictions.forEach(p => {
                    if (!labels.includes(p.date)) labels.push(p.date);
                });
            }

        } else if (view === 'volume') {
            datasets = [{
                label: 'Volume',
                data: data.map(d => d.volume),
                backgroundColor: data.map(d =>
                    d.daily_return >= 0 ? 'rgba(16, 185, 129, 0.6)' : 'rgba(239, 68, 68, 0.6)'
                ),
                borderColor: data.map(d =>
                    d.daily_return >= 0 ? this.colors.green : this.colors.red
                ),
                borderWidth: 1,
                borderRadius: 3,
                type: 'bar',
            }];
            options.scales.y.ticks.callback = function(value) {
                return (value / 1e6).toFixed(1) + 'M';
            };

        } else if (view === 'returns') {
            datasets = [{
                label: 'Daily Return',
                data: data.map(d => d.daily_return),
                backgroundColor: data.map(d =>
                    d.daily_return >= 0 ? 'rgba(16, 185, 129, 0.6)' : 'rgba(239, 68, 68, 0.6)'
                ),
                borderColor: data.map(d =>
                    d.daily_return >= 0 ? this.colors.green : this.colors.red
                ),
                borderWidth: 1,
                borderRadius: 2,
                type: 'bar',
            }];
            options.scales.y.ticks.callback = function(value) {
                return (value * 100).toFixed(1) + '%';
            };
        }

        this.mainChart = new Chart(ctx, {
            type: 'line',
            data: { labels, datasets },
            options: {
                ...options,
                animation: {
                    duration: 800,
                    easing: 'easeInOutQuart',
                },
            },
        });
    },

    /**
     * Render comparison chart for two stocks.
     */
    renderCompareChart(data1, data2, symbol1, symbol2) {
        const canvas = document.getElementById('compare-chart');
        const ctx = canvas.getContext('2d');

        if (this.compareChart) {
            this.compareChart.destroy();
        }

        // Normalize prices to percentage change from first day
        const normalize = (data) => {
            const base = data[0]?.close || 1;
            return data.map(d => ((d.close - base) / base) * 100);
        };

        const labels = data1.map(d => d.date);
        const norm1 = normalize(data1);
        const norm2 = normalize(data2);

        const options = this.getBaseOptions();
        options.scales.y.ticks.callback = function(value) {
            return value.toFixed(1) + '%';
        };
        options.plugins.tooltip.callbacks.label = function(ctx) {
            return `${ctx.dataset.label}: ${ctx.parsed.y.toFixed(2)}%`;
        };

        this.compareChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels,
                datasets: [
                    {
                        label: symbol1,
                        data: norm1,
                        borderColor: this.colors.blue,
                        backgroundColor: this.createGradient(ctx, this.colors.blue, this.colors.blueAlpha),
                        borderWidth: 2,
                        fill: true,
                        tension: 0.3,
                        pointRadius: 0,
                        pointHoverRadius: 5,
                    },
                    {
                        label: symbol2,
                        data: norm2,
                        borderColor: this.colors.cyan,
                        backgroundColor: this.createGradient(ctx, this.colors.cyan, this.colors.cyanAlpha),
                        borderWidth: 2,
                        fill: true,
                        tension: 0.3,
                        pointRadius: 0,
                        pointHoverRadius: 5,
                    },
                ],
            },
            options: {
                ...options,
                animation: { duration: 800, easing: 'easeInOutQuart' },
            },
        });
    },
};
