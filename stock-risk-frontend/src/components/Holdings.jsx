import React, { useState } from 'react';
import { Plus, X, TrendingUp, AlertCircle, CheckCircle } from 'lucide-react';
import StockTable from './StockTable';
import { addStock, addHolding, deleteHolding } from '../api/stockApi';

/**
 * Enhanced Holdings Management Component
 * Beautiful forms with animations and better UX
 */
const Holdings = ({ portfolio, availableStocks, onRefresh }) => {
  const [showAddStock, setShowAddStock] = useState(false);
  const [showAddHolding, setShowAddHolding] = useState(false);
  const [newTicker, setNewTicker] = useState('');
  const [newHolding, setNewHolding] = useState({
    stock_id: '',
    quantity: '',
    purchase_price: ''
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  /**
   * Handle adding a new stock to the system
   */
  const handleAddStock = async () => {
    if (!newTicker.trim()) {
      setError('Please enter a ticker symbol');
      return;
    }

    setLoading(true);
    setError('');
    setSuccess('');
    
    try {
      await addStock(newTicker.toUpperCase());
      setNewTicker('');
      setShowAddStock(false);
      setSuccess(`Successfully added ${newTicker.toUpperCase()} to the system!`);
      setTimeout(() => setSuccess(''), 3000);
      await onRefresh();
    } catch (err) {
      setError(err.response?.data?.detail || 'Error adding stock. Please check the ticker symbol.');
    } finally {
      setLoading(false);
    }
  };

  /**
   * Handle adding a holding to portfolio
   */
  const handleAddHolding = async () => {
    if (!newHolding.stock_id || !newHolding.quantity) {
      setError('Please select a stock and enter quantity');
      return;
    }

    setLoading(true);
    setError('');
    setSuccess('');
    
    try {
      const holdingData = {
        stock_id: parseInt(newHolding.stock_id),
        quantity: parseFloat(newHolding.quantity),
        purchase_price: newHolding.purchase_price ? parseFloat(newHolding.purchase_price) : null,
        purchase_date: new Date().toISOString()
      };

      await addHolding(1, holdingData);
      setNewHolding({ stock_id: '', quantity: '', purchase_price: '' });
      setShowAddHolding(false);
      setSuccess('Stock successfully added to your portfolio!');
      setTimeout(() => setSuccess(''), 3000);
      await onRefresh();
    } catch (err) {
      setError(err.response?.data?.detail || 'Error adding holding to portfolio');
    } finally {
      setLoading(false);
    }
  };

  /**
   * Handle deleting a holding from portfolio
   */
  const handleDeleteHolding = async (holdingId) => {
    if (!window.confirm('Are you sure you want to remove this stock from your portfolio?')) {
      return;
    }

    setLoading(true);
    setError('');
    setSuccess('');
    
    try {
      await deleteHolding(1, holdingId);
      setSuccess('Stock removed from portfolio');
      setTimeout(() => setSuccess(''), 3000);
      await onRefresh();
    } catch (err) {
      setError(err.response?.data?.detail || 'Error deleting holding');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Action Buttons */}
      <div className="flex flex-wrap gap-4">
        <button
          onClick={() => {
            setShowAddStock(!showAddStock);
            setShowAddHolding(false);
            setError('');
            setSuccess('');
          }}
          className="group flex items-center space-x-2 bg-gradient-to-r from-indigo-600 to-purple-600 text-white px-6 py-3 rounded-xl hover:shadow-xl transition-all transform hover:scale-105 font-semibold"
        >
          <Plus className="h-5 w-5 group-hover:rotate-90 transition-transform duration-300" />
          <span>Add New Stock</span>
        </button>
        
        <button
          onClick={() => {
            setShowAddHolding(!showAddHolding);
            setShowAddStock(false);
            setError('');
            setSuccess('');
          }}
          className="group flex items-center space-x-2 bg-gradient-to-r from-emerald-600 to-teal-600 text-white px-6 py-3 rounded-xl hover:shadow-xl transition-all transform hover:scale-105 font-semibold"
        >
          <Plus className="h-5 w-5 group-hover:rotate-90 transition-transform duration-300" />
          <span>Add to Portfolio</span>
        </button>
      </div>

      {/* Success Message */}
      {success && (
        <div className="bg-emerald-50 border-l-4 border-emerald-500 p-4 rounded-xl animate-fade-in">
          <div className="flex items-center">
            <CheckCircle className="h-5 w-5 text-emerald-500 mr-3" />
            <p className="text-sm text-emerald-700 font-semibold">{success}</p>
          </div>
        </div>
      )}

      {/* Error Message */}
      {error && (
        <div className="bg-rose-50 border-l-4 border-rose-500 p-4 rounded-xl animate-fade-in">
          <div className="flex items-center">
            <AlertCircle className="h-5 w-5 text-rose-500 mr-3" />
            <div className="flex-1">
              <p className="text-sm text-rose-700 font-semibold">{error}</p>
            </div>
            <button
              onClick={() => setError('')}
              className="text-rose-500 hover:text-rose-700 transition-colors"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
        </div>
      )}

      {/* Add Stock Form */}
      {showAddStock && (
        <div className="bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50 rounded-2xl shadow-xl p-6 border-2 border-indigo-200 animate-slide-down">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-indigo-600 rounded-lg">
                <TrendingUp className="h-5 w-5 text-white" />
              </div>
              <div>
                <h3 className="text-lg font-bold text-gray-900">Add New Stock to System</h3>
                <p className="text-sm text-gray-600">Fetch stock data from yfinance</p>
              </div>
            </div>
            <button
              onClick={() => setShowAddStock(false)}
              className="text-gray-400 hover:text-gray-600 transition-colors"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
          
          <div className="flex space-x-4">
            <div className="flex-1">
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Stock Ticker Symbol *
              </label>
              <input
                type="text"
                placeholder="Enter ticker (e.g., AAPL, GOOGL, MSFT)"
                value={newTicker}
                onChange={(e) => setNewTicker(e.target.value.toUpperCase())}
                onKeyPress={(e) => e.key === 'Enter' && handleAddStock()}
                className="w-full px-4 py-3 border-2 border-indigo-200 rounded-xl focus:ring-2 focus:ring-indigo-500 focus:border-transparent font-medium transition-all"
                disabled={loading}
              />
            </div>
            <div className="flex items-end">
              <button
                onClick={handleAddStock}
                disabled={loading || !newTicker.trim()}
                className="bg-indigo-600 text-white px-8 py-3 rounded-xl hover:bg-indigo-700 transition-colors disabled:opacity-50 font-semibold shadow-lg hover:shadow-xl transform hover:scale-105 disabled:transform-none"
              >
                {loading ? (
                  <div className="flex items-center space-x-2">
                    <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                    <span>Adding...</span>
                  </div>
                ) : (
                  'Add Stock'
                )}
              </button>
            </div>
          </div>
          
          <p className="text-xs text-gray-600 mt-3 italic">
            💡 This will fetch 1 year of historical data and calculate technical indicators
          </p>
        </div>
      )}

      {/* Add Holding Form */}
      {showAddHolding && (
        <div className="bg-gradient-to-br from-emerald-50 via-teal-50 to-cyan-50 rounded-2xl shadow-xl p-6 border-2 border-emerald-200 animate-slide-down">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center space-x-3">
              <div className="p-2 bg-emerald-600 rounded-lg">
                <Plus className="h-5 w-5 text-white" />
              </div>
              <div>
                <h3 className="text-lg font-bold text-gray-900">Add Stock to Portfolio</h3>
                <p className="text-sm text-gray-600">Add an existing stock to your portfolio</p>
              </div>
            </div>
            <button
              onClick={() => setShowAddHolding(false)}
              className="text-gray-400 hover:text-gray-600 transition-colors"
            >
              <X className="h-5 w-5" />
            </button>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Select Stock *
              </label>
              <select
                value={newHolding.stock_id}
                onChange={(e) => setNewHolding({ ...newHolding, stock_id: e.target.value })}
                className="w-full px-4 py-3 border-2 border-emerald-200 rounded-xl focus:ring-2 focus:ring-emerald-500 focus:border-transparent font-medium transition-all"
                disabled={loading}
              >
                <option value="">Choose a stock...</option>
                {availableStocks.map((stock) => (
                  <option key={stock.id} value={stock.id}>
                    {stock.ticker} - {stock.name}
                  </option>
                ))}
              </select>
            </div>
            
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Quantity (Shares) *
              </label>
              <input
                type="number"
                step="0.01"
                min="0"
                placeholder="Number of shares"
                value={newHolding.quantity}
                onChange={(e) => setNewHolding({ ...newHolding, quantity: e.target.value })}
                className="w-full px-4 py-3 border-2 border-emerald-200 rounded-xl focus:ring-2 focus:ring-emerald-500 focus:border-transparent font-medium transition-all"
                disabled={loading}
              />
            </div>
            
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-2">
                Purchase Price (Optional)
              </label>
              <input
                type="number"
                step="0.01"
                min="0"
                placeholder="Price per share"
                value={newHolding.purchase_price}
                onChange={(e) => setNewHolding({ ...newHolding, purchase_price: e.target.value })}
                className="w-full px-4 py-3 border-2 border-emerald-200 rounded-xl focus:ring-2 focus:ring-emerald-500 focus:border-transparent font-medium transition-all"
                disabled={loading}
              />
            </div>
          </div>
          
          <button
            onClick={handleAddHolding}
            disabled={loading || !newHolding.stock_id || !newHolding.quantity}
            className="w-full md:w-auto bg-emerald-600 text-white px-8 py-3 rounded-xl hover:bg-emerald-700 transition-colors disabled:opacity-50 font-semibold shadow-lg hover:shadow-xl transform hover:scale-105 disabled:transform-none"
          >
            {loading ? (
              <div className="flex items-center justify-center space-x-2">
                <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
                <span>Adding to Portfolio...</span>
              </div>
            ) : (
              'Add to Portfolio'
            )}
          </button>
          
          <p className="text-xs text-gray-600 mt-3 italic">
            💡 If purchase price is not provided, current market price will be used
          </p>
        </div>
      )}

      {/* Holdings Table */}
      <StockTable
        holdings={portfolio?.holdings || []}
        onDelete={handleDeleteHolding}
        loading={loading}
      />
    </div>
  );
};

export default Holdings;