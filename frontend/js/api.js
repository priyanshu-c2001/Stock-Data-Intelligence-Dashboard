/**
 * API Client — fetch wrapper for all backend endpoints.
 */
const API = {
    BASE: '/api',

    async _fetch(endpoint) {
        try {
            const res = await fetch(`${this.BASE}${endpoint}`);
            if (!res.ok) {
                const err = await res.json().catch(() => ({}));
                throw new Error(err.detail || `HTTP ${res.status}`);
            }
            return await res.json();
        } catch (error) {
            console.error(`API Error [${endpoint}]:`, error);
            throw error;
        }
    },

    /** GET /api/companies */
    getCompanies() {
        return this._fetch('/companies');
    },

    /** GET /api/data/{symbol}?days=N */
    getStockData(symbol, days = 90) {
        return this._fetch(`/data/${symbol}?days=${days}`);
    },

    /** GET /api/summary/{symbol} */
    getSummary(symbol) {
        return this._fetch(`/summary/${symbol}`);
    },

    /** GET /api/compare?symbol1=X&symbol2=Y&days=N */
    compareStocks(symbol1, symbol2, days = 90) {
        return this._fetch(`/compare?symbol1=${symbol1}&symbol2=${symbol2}&days=${days}`);
    },

    /** GET /api/insights */
    getInsights() {
        return this._fetch('/insights');
    },

    /** GET /api/predict/{symbol}?days=N */
    getPrediction(symbol, days = 30) {
        return this._fetch(`/predict/${symbol}?days=${days}`);
    },
};
