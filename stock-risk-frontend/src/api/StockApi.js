/**
 * Stock Risk Analysis Platform - API Service
 * All backend endpoint connections centralized here
 */

import axios from 'axios';

// Base URL - Change this to your backend URL
const API_BASE_URL = 'http://localhost:8000';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 seconds
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`[API Request] ${config.method.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('[API Request Error]', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    console.log(`[API Response] ${response.config.url}`, response.data);
    return response;
  },
  (error) => {
    console.error('[API Error]', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

// ============================================
// STOCK MANAGEMENT ENDPOINTS
// ============================================

/**
 * Add a new stock to the system
 * POST /stocks/add
 * @param {string} ticker - Stock ticker symbol (e.g., "AAPL")
 * @returns {Promise} Stock object with id, ticker, name, sector, etc.
 */
export const addStock = async (ticker) => {
  const response = await api.post('/stocks/add', { ticker: ticker.toUpperCase() });
  return response.data;
};

/**
 * List all stocks in the system
 * GET /stocks/list
 * @param {number} skip - Number of records to skip (pagination)
 * @param {number} limit - Maximum records to return
 * @returns {Promise} Array of stock objects with current prices
 */
export const listStocks = async (skip = 0, limit = 100) => {
  const response = await api.get('/stocks/list', {
    params: { skip, limit }
  });
  return response.data;
};

/**
 * Get details of a specific stock
 * GET /stocks/{stock_id}
 * @param {number} stockId - Stock ID
 * @returns {Promise} Stock object with current price and changes
 */
export const getStock = async (stockId) => {
  const response = await api.get(`/stocks/${stockId}`);
  return response.data;
};

/**
 * Get historical price data for a stock
 * GET /stocks/{stock_id}/history
 * @param {number} stockId - Stock ID
 * @param {number} days - Number of days of history (default: 30)
 * @returns {Promise} Object with ticker, date range, and price data array
 */
export const getStockHistory = async (stockId, days = 30) => {
  const response = await api.get(`/stocks/${stockId}/history`, {
    params: { days }
  });
  return response.data;
};

/**
 * Refresh stock data from yfinance
 * POST /stocks/refresh
 * @param {Array<string>} tickers - Optional array of tickers to refresh
 * @param {boolean} force - Force refresh even if recently updated
 * @returns {Promise} Refresh status with updated/failed stocks
 */
export const refreshStockData = async (tickers = null, force = false) => {
  const response = await api.post('/stocks/refresh', { tickers, force });
  return response.data;
};

/**
 * Delete a stock from the system
 * DELETE /stocks/{stock_id}
 * @param {number} stockId - Stock ID
 * @returns {Promise} Success message
 */
export const deleteStock = async (stockId) => {
  const response = await api.delete(`/stocks/${stockId}`);
  return response.data;
};

// ============================================
// PORTFOLIO MANAGEMENT ENDPOINTS
// ============================================

/**
 * Create a new portfolio
 * POST /portfolio/create
 * @param {string} name - Portfolio name
 * @param {string} description - Portfolio description (optional)
 * @returns {Promise} Portfolio object with id
 */
export const createPortfolio = async (name, description = '') => {
  const response = await api.post('/portfolio/create', { name, description });
  return response.data;
};

/**
 * List all portfolios
 * GET /portfolio/list
 * @returns {Promise} Array of portfolio objects
 */
export const listPortfolios = async () => {
  const response = await api.get('/portfolio/list');
  return response.data;
};

/**
 * Get detailed portfolio summary (MOST IMPORTANT ENDPOINT)
 * GET /portfolio/{portfolio_id}
 * @param {number} portfolioId - Portfolio ID (default: 1)
 * @returns {Promise} Complete portfolio data with holdings, values, P/L
 */
export const getPortfolioSummary = async (portfolioId = 1) => {
  const response = await api.get(`/portfolio/${portfolioId}`);
  return response.data;
};

/**
 * Add stock to portfolio
 * POST /portfolio/{portfolio_id}/holdings/add
 * @param {number} portfolioId - Portfolio ID
 * @param {object} holding - Holding details
 * @param {number} holding.stock_id - Stock ID to add
 * @param {number} holding.quantity - Number of shares
 * @param {number} holding.purchase_price - Purchase price per share (optional)
 * @param {string} holding.purchase_date - Purchase date ISO string (optional)
 * @returns {Promise} Created holding object with current value and P/L
 */
export const addHolding = async (portfolioId, holding) => {
  const response = await api.post(`/portfolio/${portfolioId}/holdings/add`, holding);
  return response.data;
};

/**
 * Update portfolio holding
 * PUT /portfolio/{portfolio_id}/holdings/{holding_id}
 * @param {number} portfolioId - Portfolio ID
 * @param {number} holdingId - Holding ID
 * @param {object} updates - Fields to update
 * @returns {Promise} Updated holding object
 */
export const updateHolding = async (portfolioId, holdingId, updates) => {
  const response = await api.put(`/portfolio/${portfolioId}/holdings/${holdingId}`, updates);
  return response.data;
};

/**
 * Remove stock from portfolio
 * DELETE /portfolio/{portfolio_id}/holdings/{holding_id}
 * @param {number} portfolioId - Portfolio ID
 * @param {number} holdingId - Holding ID
 * @returns {Promise} Success message
 */
export const deleteHolding = async (portfolioId, holdingId) => {
  const response = await api.delete(`/portfolio/${portfolioId}/holdings/${holdingId}`);
  return response.data;
};

/**
 * Delete entire portfolio
 * DELETE /portfolio/{portfolio_id}
 * @param {number} portfolioId - Portfolio ID
 * @returns {Promise} Success message
 */
export const deletePortfolio = async (portfolioId) => {
  const response = await api.delete(`/portfolio/${portfolioId}`);
  return response.data;
};

// ============================================
// RISK ANALYSIS ENDPOINTS
// ============================================

/**
 * Analyze portfolio risk (MOST IMPORTANT FOR RISK PAGE)
 * GET /analysis/portfolio/{portfolio_id}/risk
 * @param {number} portfolioId - Portfolio ID (default: 1)
 * @returns {Promise} Complete risk analysis with scores, metrics, recommendations
 */
export const getPortfolioRisk = async (portfolioId = 1) => {
  const response = await api.get(`/analysis/portfolio/${portfolioId}/risk`);
  return response.data;
};

/**
 * Analyze individual stock risk
 * GET /analysis/stock/{stock_id}/risk
 * @param {number} stockId - Stock ID
 * @returns {Promise} Risk score and category for single stock
 */
export const getStockRisk = async (stockId) => {
  const response = await api.get(`/analysis/stock/${stockId}/risk`);
  return response.data;
};

/**
 * Refresh risk predictions for all stocks
 * POST /analysis/refresh-predictions
 * @returns {Promise} Updated prediction counts
 */
export const refreshPredictions = async () => {
  const response = await api.post('/analysis/refresh-predictions');
  return response.data;
};

/**
 * Get currently active ML model info
 * GET /analysis/models/active
 * @returns {Promise} Active model details with metrics
 */
export const getActiveModel = async () => {
  const response = await api.get('/analysis/models/active');
  return response.data;
};

/**
 * List all ML models
 * GET /analysis/models/list
 * @returns {Promise} Array of all model versions
 */
export const listModels = async () => {
  const response = await api.get('/analysis/models/list');
  return response.data;
};

/**
 * Train new ML model
 * POST /analysis/models/train
 * @param {boolean} force - Force training even if recently trained
 * @returns {Promise} Training result with new model info
 */
export const trainModel = async (force = false) => {
  const response = await api.post('/analysis/models/train', { force });
  return response.data;
};

/**
 * Activate a specific model
 * POST /analysis/models/{model_id}/activate
 * @param {number} modelId - Model ID to activate
 * @returns {Promise} Success message
 */
export const activateModel = async (modelId) => {
  const response = await api.post(`/analysis/models/${modelId}/activate`);
  return response.data;
};

/**
 * Get correlation matrix for portfolio stocks
 * GET /analysis/correlation-matrix/{portfolio_id}
 * @param {number} portfolioId - Portfolio ID
 * @returns {Promise} Correlation matrix with tickers and values
 */
export const getCorrelationMatrix = async (portfolioId = 1) => {
  const response = await api.get(`/analysis/correlation-matrix/${portfolioId}`);
  return response.data;
};

// ============================================
// UTILITY ENDPOINTS
// ============================================

/**
 * Health check
 * GET /health
 * @returns {Promise} Server health status
 */
export const healthCheck = async () => {
  const response = await api.get('/health');
  return response.data;
};

/**
 * Trigger manual data refresh
 * POST /trigger-refresh
 * @returns {Promise} Refresh status
 */
export const triggerRefresh = async () => {
  const response = await api.post('/trigger-refresh');
  return response.data;
};

// Export default object with all functions
export default {
  // Stocks
  addStock,
  listStocks,
  getStock,
  getStockHistory,
  refreshStockData,
  deleteStock,
  
  // Portfolio
  createPortfolio,
  listPortfolios,
  getPortfolioSummary,
  addHolding,
  updateHolding,
  deleteHolding,
  deletePortfolio,
  
  // Risk Analysis
  getPortfolioRisk,
  getStockRisk,
  refreshPredictions,
  getActiveModel,
  listModels,
  trainModel,
  activateModel,
  getCorrelationMatrix,
  
  // Utility
  healthCheck,
  triggerRefresh
};