import React, { useState, useEffect } from 'react';
import { Shield, Activity, PieChart, Target, RefreshCw, AlertCircle } from 'lucide-react';
import Dashboard from './components/Dashboard';
import Holdings from './components/Holdings';
import RiskAnalysis from './components/RiskAnalysis';
import { 
  getPortfolioSummary, 
  listStocks, 
  getPortfolioRisk, 
  refreshStockData,
  healthCheck 
} from './api/StockApi';

/**
 * Main Application Component
 * Handles navigation, data loading, and state management
 */
function App() {
  // State management
  const [activeTab, setActiveTab] = useState('dashboard');
  const [portfolio, setPortfolio] = useState(null);
  const [riskAnalysis, setRiskAnalysis] = useState(null);
  const [availableStocks, setAvailableStocks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState(null);
  const [connectionStatus, setConnectionStatus] = useState('checking');

  /**
   * Load all data from backend
   */
  const loadData = async () => {
    setLoading(true);
    setError(null);
    
    try {
      // Load portfolio, stocks, and risk analysis in parallel
      const [portfolioData, stocksData, riskData] = await Promise.all([
        getPortfolioSummary(1),
        listStocks(),
        getPortfolioRisk(1).catch(() => null) // Risk analysis might not be available yet
      ]);
      
      setPortfolio(portfolioData);
      setAvailableStocks(stocksData);
      setRiskAnalysis(riskData);
      setConnectionStatus('connected');
    } catch (err) {
      console.error('Error loading data:', err);
      setError(err.response?.data?.detail || 'Failed to load data. Please check your backend connection.');
      setConnectionStatus('error');
    } finally {
      setLoading(false);
    }
  };

  /**
   * Check backend health on mount
   */
  const checkBackendHealth = async () => {
    try {
      await healthCheck();
      setConnectionStatus('connected');
    } catch (err) {
      console.error('Backend health check failed:', err);
      setConnectionStatus('error');
    }
  };

  /**
   * Handle manual data refresh
   */
  const handleRefresh = async () => {
    setRefreshing(true);
    setError(null);
    
    try {
      // Refresh stock data from yfinance
      await refreshStockData();
      // Reload all data
      await loadData();
    } catch (err) {
      console.error('Error refreshing data:', err);
      setError('Failed to refresh data. Please try again.');
    } finally {
      setRefreshing(false);
    }
  };

  // Load data on component mount
  useEffect(() => {
    checkBackendHealth();
    loadData();
  }, []);

  // Auto-refresh every 5 minutes
  useEffect(() => {
    const interval = setInterval(() => {
      if (!loading && !refreshing) {
        loadData();
      }
    }, 5 * 60 * 1000); // 5 minutes

    return () => clearInterval(interval);
  }, [loading, refreshing]);

  /**
   * Render loading state
   */
  if (loading && !portfolio) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-4 border-indigo-600 mx-auto mb-4"></div>
          <p className="text-gray-600 font-medium">Loading your portfolio...</p>
          <p className="text-sm text-gray-500 mt-2">Connecting to backend...</p>
        </div>
      </div>
    );
  }

  /**
   * Render connection error state
   */
  if (connectionStatus === 'error' && !portfolio) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
        <div className="max-w-md w-full bg-white rounded-xl shadow-lg p-8 text-center">
          <AlertCircle className="h-16 w-16 text-red-500 mx-auto mb-4" />
          <h2 className="text-2xl font-bold text-gray-900 mb-2">Connection Error</h2>
          <p className="text-gray-600 mb-6">
            {error || 'Unable to connect to the backend server. Please make sure the backend is running on http://localhost:8000'}
          </p>
          <button
            onClick={loadData}
            className="bg-indigo-600 text-white px-6 py-3 rounded-lg hover:bg-indigo-700 transition-colors"
          >
            Try Again
          </button>
          <div className="mt-6 text-left bg-gray-50 rounded-lg p-4">
            <p className="text-sm font-semibold text-gray-900 mb-2">Troubleshooting:</p>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>• Make sure backend is running: <code className="bg-white px-2 py-1 rounded">python -m app.main</code></li>
              <li>• Backend should be accessible at: <code className="bg-white px-2 py-1 rounded">http://localhost:8000</code></li>
              <li>• Check API documentation at: <code className="bg-white px-2 py-1 rounded">http://localhost:8000/docs</code></li>
            </ul>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Header */}
      <header className="bg-white shadow-lg sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            {/* Logo and Title */}
            <div className="flex items-center space-x-3">
              <div className="bg-indigo-600 p-2 rounded-lg">
                <Shield className="h-8 w-8 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">
                  Finsight
                </h1>
                <p className="text-sm text-gray-500">
                  portfolio risk analyzer
                </p>
              </div>
            </div>
            
            {/* Refresh Button and Connection Status */}
            <div className="flex items-center space-x-4">
              {/* Connection Status Indicator */}
              <div className="flex items-center space-x-2">
                <div className={`h-2 w-2 rounded-full ${
                  connectionStatus === 'connected' ? 'bg-green-500' :
                  connectionStatus === 'checking' ? 'bg-yellow-500' :
                  'bg-red-500'
                }`}></div>
                <span className="text-sm text-gray-600">
                  {connectionStatus === 'connected' ? 'Connected' :
                   connectionStatus === 'checking' ? 'Checking...' :
                   'Disconnected'}
                </span>
              </div>

              {/* Refresh Button */}
              <button
                onClick={handleRefresh}
                disabled={refreshing}
                className="flex items-center space-x-2 bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                title="Refresh data from backend"
              >
                <RefreshCw className={`h-4 w-4 ${refreshing ? 'animate-spin' : ''}`} />
                <span className="hidden sm:inline">
                  {refreshing ? 'Refreshing...' : 'Refresh'}
                </span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Navigation Tabs */}
      <div className="bg-white border-b sticky top-[88px] z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <nav className="flex space-x-8">
            <TabButton
              active={activeTab === 'dashboard'}
              onClick={() => setActiveTab('dashboard')}
              icon={<Activity className="h-4 w-4" />}
              label="Dashboard"
            />
            <TabButton
              active={activeTab === 'holdings'}
              onClick={() => setActiveTab('holdings')}
              icon={<PieChart className="h-4 w-4" />}
              label="Holdings"
            />
            <TabButton
              active={activeTab === 'risk'}
              onClick={() => setActiveTab('risk')}
              icon={<Target className="h-4 w-4" />}
              label="Risk Analysis"
            />
          </nav>
        </div>
      </div>

      {/* Error Banner */}
      {error && (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-4">
          <div className="bg-red-50 border-l-4 border-red-500 p-4 rounded">
            <div className="flex items-center justify-between">
              <div className="flex items-center">
                <AlertCircle className="h-5 w-5 text-red-500 mr-2" />
                <p className="text-sm text-red-700">{error}</p>
              </div>
              <button
                onClick={() => setError(null)}
                className="text-red-500 hover:text-red-700"
              >
                <span className="sr-only">Dismiss</span>
                ×
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {activeTab === 'dashboard' && (
          <Dashboard 
            portfolio={portfolio} 
            riskAnalysis={riskAnalysis}
            loading={loading}
          />
        )}
        
        {activeTab === 'holdings' && (
          <Holdings
            portfolio={portfolio}
            availableStocks={availableStocks}
            onRefresh={loadData}
          />
        )}
        
        {activeTab === 'risk' && (
          <RiskAnalysis
            riskAnalysis={riskAnalysis}
            portfolio={portfolio}
            onRefresh={loadData}
          />
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="text-center text-sm text-gray-500">
            <p>Stock Risk Analysis Platform v1.0.0</p>
            <p className="mt-1">
              Powered by AI/ML • Real-time market data via yfinance
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

/**
 * Tab Button Component
 * Reusable navigation tab button
 */
const TabButton = ({ active, onClick, icon, label }) => {
  return (
    <button
      onClick={onClick}
      className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors flex items-center space-x-2 ${
        active
          ? 'border-indigo-600 text-indigo-600'
          : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
      }`}
    >
      {icon}
      <span>{label}</span>
    </button>
  );
};

export default App;
