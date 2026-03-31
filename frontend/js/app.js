/**
 * Main application controller — state management, event handling, UI updates.
 */
(function () {
    'use strict';

    // ─── State ──────────────────────────────────────────────
    const state = {
        companies: [],
        selectedSymbol: null,
        stockData: [],
        currentDays: 90,
        currentView: 'price',
        predictions: null,
        sectorFilter: 'all',
    };

    // ─── DOM References ─────────────────────────────────────
    const $ = (id) => document.getElementById(id);
    const dom = {
        loadingScreen: $('loading-screen'),
        app: $('app'),
        companyList: $('company-list'),
        companyCount: $('company-count'),
        companySearch: $('company-search'),
        sectorFilters: $('sector-filters'),
        insightsBar: $('insights-bar'),
        gainersList: $('gainers-list'),
        losersList: $('losers-list'),
        volatileList: $('volatile-list'),
        welcomeState: $('welcome-state'),
        stockDetail: $('stock-detail'),
        stockName: $('stock-name'),
        stockSymbolLabel: $('stock-symbol-label'),
        currentPrice: $('current-price'),
        priceChange: $('price-change'),
        val52High: $('val-52-high'),
        val52Low: $('val-52-low'),
        valAvgClose: $('val-avg-close'),
        valVolatility: $('val-volatility'),
        valSentiment: $('val-sentiment'),
        sentimentFill: $('sentiment-fill'),
        predictionInfo: $('prediction-info'),
        predModel: $('pred-model'),
        predR2: $('pred-r2'),
        compareSection: $('compare-section'),
        compareStock1: $('compare-stock-1'),
        compareStock2: $('compare-stock-2'),
        compareResults: $('compare-results'),
        compareStats: $('compare-stats'),
        correlationValue: $('correlation-value'),
    };

    // ─── Initialization ─────────────────────────────────────
    async function init() {
        try {
            // Load data in parallel
            const [companies, insights] = await Promise.all([
                API.getCompanies(),
                API.getInsights(),
            ]);

            state.companies = companies;

            renderCompanyList(companies);
            renderSectorFilters(companies);
            renderInsights(insights);
            populateCompareDropdowns(companies);
            bindEvents();

            // Hide loading, show app
            setTimeout(() => {
                dom.loadingScreen.classList.add('hidden');
                dom.app.classList.remove('hidden');
            }, 2200);

        } catch (error) {
            console.error('Initialization failed:', error);
            dom.loadingScreen.querySelector('.loading-subtitle').textContent =
                'Failed to load data. Is the server running?';
        }
    }

    // ─── Render Company List ────────────────────────────────
    function renderCompanyList(companies) {
        dom.companyCount.textContent = companies.length;
        dom.companyList.innerHTML = companies.map(c => `
            <li class="company-item" data-symbol="${c.symbol}" data-sector="${c.sector}">
                <div class="company-item-left">
                    <span class="company-item-symbol">${c.symbol}</span>
                    <span class="company-item-name">${c.name}</span>
                </div>
                <span class="company-item-sector">${c.sector}</span>
            </li>
        `).join('');
    }

    // ─── Render Sector Filters ──────────────────────────────
    function renderSectorFilters(companies) {
        const sectors = [...new Set(companies.map(c => c.sector))].sort();
        dom.sectorFilters.innerHTML = `
            <button class="sector-btn active" data-sector="all">All</button>
            ${sectors.map(s => `<button class="sector-btn" data-sector="${s}">${s}</button>`).join('')}
        `;
    }

    // ─── Render Insights ────────────────────────────────────
    function renderInsights(insights) {
        dom.gainersList.innerHTML = insights.top_gainers.map(i => `
            <div class="insight-row">
                <span class="insight-row-symbol">${i.symbol}</span>
                <span class="insight-row-value ${i.value >= 0 ? 'positive' : 'negative'}">
                    ${i.value >= 0 ? '+' : ''}${i.value.toFixed(2)}%
                </span>
            </div>
        `).join('');

        dom.losersList.innerHTML = insights.top_losers.map(i => `
            <div class="insight-row">
                <span class="insight-row-symbol">${i.symbol}</span>
                <span class="insight-row-value ${i.value >= 0 ? 'positive' : 'negative'}">
                    ${i.value >= 0 ? '+' : ''}${i.value.toFixed(2)}%
                </span>
            </div>
        `).join('');

        dom.volatileList.innerHTML = insights.most_volatile.map(i => `
            <div class="insight-row">
                <span class="insight-row-symbol">${i.symbol}</span>
                <span class="insight-row-value amber">${i.value.toFixed(2)}%</span>
            </div>
        `).join('');
    }

    // ─── Populate Compare Dropdowns ─────────────────────────
    function populateCompareDropdowns(companies) {
        const options = companies.map(c =>
            `<option value="${c.symbol}">${c.symbol} — ${c.name}</option>`
        ).join('');
        dom.compareStock1.innerHTML = options;
        dom.compareStock2.innerHTML = options;
        // Default to different stocks
        if (companies.length > 1) {
            dom.compareStock2.selectedIndex = 1;
        }
    }

    // ─── Select a Company ───────────────────────────────────
    async function selectCompany(symbol) {
        state.selectedSymbol = symbol;
        state.predictions = null;

        // Update sidebar active state
        document.querySelectorAll('.company-item').forEach(el => {
            el.classList.toggle('active', el.dataset.symbol === symbol);
        });

        // Show detail, hide welcome & compare
        dom.welcomeState.classList.add('hidden');
        dom.compareSection.classList.add('hidden');
        dom.stockDetail.classList.remove('hidden');
        dom.predictionInfo.classList.add('hidden');

        // Load data in parallel
        try {
            const [stockRes, summary] = await Promise.all([
                API.getStockData(symbol, state.currentDays),
                API.getSummary(symbol),
            ]);

            state.stockData = stockRes.data;

            // Update header
            dom.stockName.textContent = stockRes.company_name;
            dom.stockSymbolLabel.textContent = symbol;

            // Latest price
            const latest = stockRes.data[stockRes.data.length - 1];
            if (latest) {
                dom.currentPrice.textContent = `₹${latest.close.toLocaleString('en-IN', { minimumFractionDigits: 2 })}`;
                const retPct = (latest.daily_return * 100).toFixed(2);
                dom.priceChange.textContent = `${latest.daily_return >= 0 ? '+' : ''}${retPct}%`;
                dom.priceChange.className = `price-change ${latest.daily_return >= 0 ? 'positive' : 'negative'}`;
            }

            // Summary cards
            dom.val52High.textContent = summary.high_52_week ? `₹${summary.high_52_week.toLocaleString('en-IN')}` : '—';
            dom.val52Low.textContent = summary.low_52_week ? `₹${summary.low_52_week.toLocaleString('en-IN')}` : '—';
            dom.valAvgClose.textContent = summary.avg_close ? `₹${summary.avg_close.toLocaleString('en-IN')}` : '—';
            dom.valVolatility.textContent = summary.volatility_score ? `${(summary.volatility_score * 100).toFixed(1)}%` : '—';

            // Sentiment gauge
            const sentiment = summary.sentiment_index || 0;
            dom.valSentiment.textContent = sentiment.toFixed(1);
            dom.sentimentFill.style.width = `${Math.min(sentiment, 100)}%`;

            // Color sentiment based on value
            if (sentiment >= 60) {
                dom.sentimentFill.style.background = 'linear-gradient(90deg, #10b981, #06b6d4)';
            } else if (sentiment >= 40) {
                dom.sentimentFill.style.background = 'linear-gradient(90deg, #f59e0b, #06b6d4)';
            } else {
                dom.sentimentFill.style.background = 'linear-gradient(90deg, #ef4444, #f59e0b)';
            }

            // Render chart
            StockCharts.renderMainChart(state.stockData, state.currentView);

        } catch (error) {
            console.error('Failed to load stock data:', error);
        }
    }

    // ─── Bind Events ────────────────────────────────────────
    function bindEvents() {
        // Company click
        dom.companyList.addEventListener('click', (e) => {
            const item = e.target.closest('.company-item');
            if (item) selectCompany(item.dataset.symbol);
        });

        // Search filter
        dom.companySearch.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase();
            document.querySelectorAll('.company-item').forEach(el => {
                const symbol = el.dataset.symbol.toLowerCase();
                const name = el.querySelector('.company-item-name').textContent.toLowerCase();
                const matchesSearch = symbol.includes(query) || name.includes(query);
                const matchesSector = state.sectorFilter === 'all' || el.dataset.sector === state.sectorFilter;
                el.style.display = (matchesSearch && matchesSector) ? '' : 'none';
            });
        });

        // Sector filter
        dom.sectorFilters.addEventListener('click', (e) => {
            const btn = e.target.closest('.sector-btn');
            if (!btn) return;

            state.sectorFilter = btn.dataset.sector;
            document.querySelectorAll('.sector-btn').forEach(b => b.classList.remove('active'));
            btn.classList.add('active');

            // Re-apply filter
            dom.companySearch.dispatchEvent(new Event('input'));
        });

        // Time filter buttons
        document.querySelectorAll('.time-btn').forEach(btn => {
            btn.addEventListener('click', async () => {
                document.querySelectorAll('.time-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                state.currentDays = parseInt(btn.dataset.days);
                state.predictions = null;
                dom.predictionInfo.classList.add('hidden');

                if (state.selectedSymbol) {
                    const res = await API.getStockData(state.selectedSymbol, state.currentDays);
                    state.stockData = res.data;
                    StockCharts.renderMainChart(state.stockData, state.currentView);
                }
            });
        });

        // View toggle buttons
        document.querySelectorAll('.view-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
                btn.classList.add('active');
                state.currentView = btn.dataset.view;
                StockCharts.renderMainChart(state.stockData, state.currentView, state.predictions);
            });
        });

        // AI Predict button
        $('btn-predict').addEventListener('click', async () => {
            if (!state.selectedSymbol) return;

            const btn = $('btn-predict');
            btn.textContent = 'Predicting...';
            btn.disabled = true;

            try {
                const result = await API.getPrediction(state.selectedSymbol);
                state.predictions = result.predictions;

                // Switch to price view and render with predictions
                state.currentView = 'price';
                document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
                $('btn-view-price').classList.add('active');

                StockCharts.renderMainChart(state.stockData, 'price', result.predictions);

                // Show prediction info
                dom.predictionInfo.classList.remove('hidden');
                dom.predModel.textContent = result.model_type;
                dom.predR2.textContent = result.r2_score.toFixed(4);

            } catch (error) {
                console.error('Prediction failed:', error);
                alert('Prediction failed: ' + error.message);
            } finally {
                btn.innerHTML = `
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="16" height="16"><path d="M12 2a10 10 0 1 0 10 10"/><path d="M12 6v6l4 2"/></svg>
                    AI Predict
                `;
                btn.disabled = false;
            }
        });

        // Compare mode
        $('btn-compare-mode').addEventListener('click', () => {
            dom.welcomeState.classList.add('hidden');
            dom.stockDetail.classList.add('hidden');
            dom.compareSection.classList.remove('hidden');
        });

        $('btn-close-compare').addEventListener('click', () => {
            dom.compareSection.classList.add('hidden');
            if (state.selectedSymbol) {
                dom.stockDetail.classList.remove('hidden');
            } else {
                dom.welcomeState.classList.remove('hidden');
            }
        });

        $('btn-run-compare').addEventListener('click', async () => {
            const s1 = dom.compareStock1.value;
            const s2 = dom.compareStock2.value;

            if (s1 === s2) {
                alert('Please select two different stocks to compare.');
                return;
            }

            try {
                const result = await API.compareStocks(s1, s2, state.currentDays);

                // Render stats cards
                dom.compareStats.innerHTML = `
                    ${renderCompareStatCard(result.symbol1)}
                    ${renderCompareStatCard(result.symbol2)}
                `;

                // Render chart
                StockCharts.renderCompareChart(
                    result.symbol1.data, result.symbol2.data,
                    result.symbol1.symbol, result.symbol2.symbol
                );

                // Correlation
                dom.correlationValue.textContent = result.correlation !== null
                    ? result.correlation.toFixed(4)
                    : 'N/A';

                dom.compareResults.classList.remove('hidden');

            } catch (error) {
                console.error('Compare failed:', error);
                alert('Comparison failed: ' + error.message);
            }
        });

        // Refresh button
        $('btn-refresh').addEventListener('click', () => {
            window.location.reload();
        });

        // Insight row clicks
        dom.insightsBar.addEventListener('click', (e) => {
            const row = e.target.closest('.insight-row');
            if (row) {
                const symbol = row.querySelector('.insight-row-symbol').textContent.trim();
                selectCompany(symbol);
            }
        });
    }

    // ─── Helpers ────────────────────────────────────────────
    function renderCompareStatCard(stock) {
        const fmt = (v) => v !== null && v !== undefined ? `₹${v.toLocaleString('en-IN')}` : '—';
        const fmtPct = (v) => v !== null && v !== undefined ? `${v.toFixed(2)}%` : '—';

        return `
            <div class="compare-stat-card">
                <h3>${stock.company_name} <span class="symbol-badge">${stock.symbol}</span></h3>
                <div class="compare-stat-row">
                    <span class="label">52W High</span>
                    <span class="value">${fmt(stock.high_52_week)}</span>
                </div>
                <div class="compare-stat-row">
                    <span class="label">52W Low</span>
                    <span class="value">${fmt(stock.low_52_week)}</span>
                </div>
                <div class="compare-stat-row">
                    <span class="label">Avg Close</span>
                    <span class="value">${fmt(stock.avg_close)}</span>
                </div>
                <div class="compare-stat-row">
                    <span class="label">Volatility</span>
                    <span class="value">${stock.volatility_score ? fmtPct(stock.volatility_score * 100) : '—'}</span>
                </div>
                <div class="compare-stat-row">
                    <span class="label">Total Return</span>
                    <span class="value" style="color: ${stock.total_return_pct >= 0 ? '#10b981' : '#ef4444'}">
                        ${fmtPct(stock.total_return_pct)}
                    </span>
                </div>
            </div>
        `;
    }

    // ─── Boot ───────────────────────────────────────────────
    document.addEventListener('DOMContentLoaded', init);

})();
