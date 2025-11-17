import React, { useState } from 'react';
import { Trash2, TrendingUp, TrendingDown, ArrowUpRight, ArrowDownRight } from 'lucide-react';
import { formatCurrency, formatPercent } from '../utils/formatters';

/**
 * Enhanced Holdings Table Component
 * Beautiful table with hover effects and interactive elements
 */
const StockTable = ({ holdings, onDelete, loading = false }) => {
  const [sortBy, setSortBy] = useState('value'); // value, profit, ticker
  const [sortOrder, setSortOrder] = useState('desc'); // asc, desc

  if (loading) {
    return (
      <div className="bg-white rounded-2xl shadow-xl overflow-hidden border border-gray-100">
        <div className="px-6 py-4 bg-gradient-to-r from-gray-50 to-white border-b border-gray-200">
          <div className="h-6 bg-gray-200 rounded w-1/4 animate-pulse"></div>
        </div>
        <div className="p-6 space-y-4">
          {[1, 2, 3].map((i) => (
            <div key={i} className="h-20 bg-gray-100 rounded-xl animate-pulse"></div>
          ))}
        </div>
      </div>
    );
  }

  if (!holdings || holdings.length === 0) {
    return (
      <div className="bg-white rounded-2xl shadow-xl p-12 text-center border border-gray-100">
        <div className="w-16 h-16 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <TrendingUp className="h-8 w-8 text-indigo-600" />
        </div>
        <p className="text-gray-500 font-medium">No holdings yet. Add stocks to your portfolio to get started.</p>
      </div>
    );
  }

  // Sort holdings
  const sortedHoldings = [...holdings].sort((a, b) => {
    let comparison = 0;
    if (sortBy === 'value') {
      comparison = a.current_value - b.current_value;
    } else if (sortBy === 'profit') {
      comparison = a.profit_loss - b.profit_loss;
    } else if (sortBy === 'ticker') {
      comparison = a.stock.ticker.localeCompare(b.stock.ticker);
    }
    return sortOrder === 'asc' ? comparison : -comparison;
  });

  const handleSort = (column) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc');
    } else {
      setSortBy(column);
      setSortOrder('desc');
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-xl overflow-hidden border border-gray-100">
      {/* Header */}
      <div className="px-6 py-4 bg-gradient-to-r from-indigo-50 to-purple-50 border-b border-indigo-100">
        <h3 className="text-xl font-bold text-gray-900">Your Holdings</h3>
        <p className="text-sm text-gray-600 mt-1">{holdings.length} stock{holdings.length !== 1 ? 's' : ''} in portfolio</p>
      </div>
      
      {/* Table */}
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-gradient-to-r from-gray-50 to-white">
            <tr>
              <th 
                className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider cursor-pointer hover:bg-gray-100 transition-colors"
                onClick={() => handleSort('ticker')}
              >
                <div className="flex items-center space-x-1">
                  <span>Stock</span>
                  {sortBy === 'ticker' && (
                    <span className="text-indigo-600">{sortOrder === 'asc' ? '↑' : '↓'}</span>
                  )}
                </div>
              </th>
              <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                Quantity
              </th>
              <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                Current Price
              </th>
              <th 
                className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider cursor-pointer hover:bg-gray-100 transition-colors"
                onClick={() => handleSort('value')}
              >
                <div className="flex items-center space-x-1">
                  <span>Value</span>
                  {sortBy === 'value' && (
                    <span className="text-indigo-600">{sortOrder === 'asc' ? '↑' : '↓'}</span>
                  )}
                </div>
              </th>
              <th 
                className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider cursor-pointer hover:bg-gray-100 transition-colors"
                onClick={() => handleSort('profit')}
              >
                <div className="flex items-center space-x-1">
                  <span>P/L</span>
                  {sortBy === 'profit' && (
                    <span className="text-indigo-600">{sortOrder === 'asc' ? '↑' : '↓'}</span>
                  )}
                </div>
              </th>
              <th className="px-6 py-4 text-left text-xs font-bold text-gray-700 uppercase tracking-wider">
                Weight
              </th>
              <th className="px-6 py-4 text-center text-xs font-bold text-gray-700 uppercase tracking-wider">
                Actions
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {sortedHoldings.map((holding) => {
              const isProfit = holding.profit_loss >= 0;
              
              return (
                <tr 
                  key={holding.id} 
                  className="hover:bg-gradient-to-r hover:from-indigo-50 hover:to-purple-50 transition-all duration-200 group"
                >
                  {/* Stock Name */}
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center space-x-3">
                      <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${
                        isProfit ? 'from-emerald-400 to-teal-500' : 'from-rose-400 to-red-500'
                      } flex items-center justify-center text-white font-bold shadow-md group-hover:scale-110 transition-transform`}>
                        {holding.stock.ticker.substring(0, 2)}
                      </div>
                      <div>
                        <div className="font-bold text-gray-900">{holding.stock.ticker}</div>
                        <div className="text-sm text-gray-500 max-w-xs truncate">
                          {holding.stock.name}
                        </div>
                      </div>
                    </div>
                  </td>
                  
                  {/* Quantity */}
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center space-x-1">
                      <span className="text-sm font-bold text-gray-900">{holding.quantity.toFixed(2)}</span>
                      <span className="text-xs text-gray-500">shares</span>
                    </div>
                  </td>
                  
                  {/* Current Price */}
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm font-semibold text-gray-900">
                      {formatCurrency(holding.stock.current_price)}
                    </div>
                  </td>
                  
                  {/* Value */}
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="text-sm font-bold text-gray-900">
                      {formatCurrency(holding.current_value)}
                    </div>
                  </td>
                  
                  {/* P/L */}
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex flex-col">
                      <div className={`flex items-center space-x-1 text-sm font-bold ${
                        isProfit ? 'text-emerald-600' : 'text-rose-600'
                      }`}>
                        {isProfit ? (
                          <ArrowUpRight className="h-4 w-4" />
                        ) : (
                          <ArrowDownRight className="h-4 w-4" />
                        )}
                        <span>{formatCurrency(holding.profit_loss)}</span>
                      </div>
                      <div className={`text-xs font-semibold ${
                        isProfit ? 'text-emerald-600' : 'text-rose-600'
                      }`}>
                        {formatPercent(holding.profit_loss_percent)}
                      </div>
                    </div>
                  </td>
                  
                  {/* Weight */}
                  <td className="px-6 py-4 whitespace-nowrap">
                    <div className="flex items-center space-x-2">
                      <div className="flex-1 bg-gray-200 rounded-full h-2 w-20">
                        <div 
                          className="bg-gradient-to-r from-indigo-500 to-purple-600 h-2 rounded-full transition-all duration-300"
                          style={{ width: `${holding.weight ? holding.weight * 100 : 0}%` }}
                        ></div>
                      </div>
                      <span className="text-sm font-semibold text-gray-700">
                        {holding.weight ? formatPercent(holding.weight * 100) : 'N/A'}
                      </span>
                    </div>
                  </td>
                  
                  {/* Actions */}
                  <td className="px-6 py-4 whitespace-nowrap text-center">
                    <button
                      onClick={() => onDelete(holding.id)}
                      className="inline-flex items-center justify-center w-10 h-10 rounded-lg bg-rose-50 text-rose-600 hover:bg-rose-100 hover:text-rose-700 transition-all transform hover:scale-110"
                      title="Remove from portfolio"
                    >
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      
      {/* Summary Footer */}
      <div className="px-6 py-4 bg-gradient-to-r from-gray-50 to-white border-t border-gray-200">
        <div className="flex justify-between items-center text-sm">
          <span className="text-gray-600 font-medium">Total Holdings</span>
          <span className="font-bold text-gray-900">{holdings.length} stocks</span>
        </div>
      </div>
    </div>
  );
};

export default StockTable;
