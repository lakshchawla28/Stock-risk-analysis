import React from 'react';
import { TrendingUp, TrendingDown, PieChart, Shield, DollarSign, Target, Activity, Zap, ArrowUpRight, ArrowDownRight } from 'lucide-react';
import MetricCard from './MetricCard';
import PortfolioChart from './PortfolioChart';
import { formatCurrency, formatPercent } from '../utils/formatters';

/**
 * Enhanced Dashboard Component
 * Beautiful overview with gradient cards and animations
 */
const Dashboard = ({ portfolio, riskAnalysis, loading = false }) => {
  if (loading) {
    return (
      <div className="space-y-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {[1, 2, 3].map((i) => (
            <MetricCard key={i} loading={true} />
          ))}
        </div>
      </div>
    );
  }

  if (!portfolio) {
    return (
      <div className="bg-white rounded-2xl shadow-xl p-12 text-center border border-gray-100">
        <PieChart className="h-16 w-16 mx-auto mb-4 text-gray-400" />
        <h3 className="text-xl font-semibold text-gray-900 mb-2">No Portfolio Data</h3>
        <p className="text-gray-600">Unable to load portfolio data. Please check your backend connection.</p>
      </div>
    );
  }

  const isProfit = portfolio.total_profit_loss >= 0;
  const getRiskCategory = (score) => {
    if (score <= 3) return 'Low Risk';
    if (score <= 7) return 'Moderate Risk';
    return 'High Risk';
  };

  return (
    <div className="space-y-6">
      {/* Hero Metrics - Top 3 Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <MetricCard
          title="Total Portfolio Value"
          value={formatCurrency(portfolio.total_value)}
          icon={<DollarSign className="h-8 w-8" />}
          bgGradient="from-blue-500 to-indigo-600"
        />
        
        <MetricCard
          title="Total Profit/Loss"
          value={formatCurrency(portfolio.total_profit_loss)}
          subtitle={formatPercent(portfolio.total_profit_loss_percent)}
          icon={isProfit ? <TrendingUp className="h-8 w-8" /> : <TrendingDown className="h-8 w-8" />}
          bgGradient={isProfit ? 'from-emerald-500 to-teal-600' : 'from-rose-500 to-red-600'}
          isPositive={isProfit}
          trend={portfolio.total_profit_loss_percent}
        />
        
        <MetricCard
          title="Risk Score"
          value={riskAnalysis ? `${riskAnalysis.overall_risk_score.toFixed(1)}/10` : 'N/A'}
          subtitle={riskAnalysis ? getRiskCategory(riskAnalysis.overall_risk_score) : 'Calculate Risk'}
          icon={<Shield className="h-8 w-8" />}
          bgGradient="from-purple-500 to-indigo-600"
        />
      </div>

      {/* Charts and Stats Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Portfolio Composition Chart */}
        <div className="bg-white rounded-2xl shadow-xl p-6 border border-gray-100">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-xl font-bold text-gray-900">Portfolio Composition</h3>
            <PieChart className="h-6 w-6 text-indigo-600" />
          </div>
          {portfolio.holdings && portfolio.holdings.length > 0 ? (
            <PortfolioChart holdings={portfolio.holdings} />
          ) : (
            <div className="text-center py-12 text-gray-500">
              <div className="w-16 h-16 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-full flex items-center justify-center mx-auto mb-3">
                <PieChart className="h-8 w-8 text-indigo-600" />
              </div>
              <p className="font-medium">No holdings yet</p>
              <p className="text-sm mt-1">Add stocks to see composition</p>
            </div>
          )}
        </div>

        {/* Portfolio Insights Panel */}
        <div className="bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50 rounded-2xl shadow-xl p-6 border border-indigo-100">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-xl font-bold text-gray-900">Portfolio Insights</h3>
            <div className="p-2 bg-white rounded-lg shadow-md">
              <Zap className="h-5 w-5 text-indigo-600" />
            </div>
          </div>
          
          <div className="space-y-3">
            <InsightRow 
              label="Number of Stocks" 
              value={portfolio.number_of_stocks}
              icon={<Target className="h-4 w-4 text-indigo-600" />}
            />
            <InsightRow 
              label="Total Investment" 
              value={formatCurrency(portfolio.total_cost)}
              icon={<DollarSign className="h-4 w-4 text-indigo-600" />}
            />
            <InsightRow 
              label="Current Value" 
              value={formatCurrency(portfolio.total_value)}
              icon={<TrendingUp className="h-4 w-4 text-indigo-600" />}
            />
            <InsightRow
              label="Return"
              value={formatPercent(portfolio.total_profit_loss_percent)}
              valueColor={isProfit ? 'text-emerald-600' : 'text-rose-600'}
              icon={isProfit ? 
                <ArrowUpRight className="h-4 w-4 text-emerald-600" /> : 
                <ArrowDownRight className="h-4 w-4 text-rose-600" />
              }
            />
            
            {riskAnalysis && (
              <>
                <div className="border-t border-indigo-200 pt-3 mt-3">
                  <p className="text-xs font-semibold text-indigo-700 uppercase tracking-wide mb-2">Risk Metrics</p>
                </div>
                <InsightRow 
                  label="Portfolio Volatility" 
                  value={formatPercent(riskAnalysis.portfolio_volatility * 100)}
                  icon={<Activity className="h-4 w-4 text-indigo-600" />}
                />
                <InsightRow 
                  label="Diversification Score" 
                  value={`${riskAnalysis.diversification_score.toFixed(1)}/100`}
                  icon={<Zap className="h-4 w-4 text-indigo-600" />}
                />
              </>
            )}
          </div>
        </div>
      </div>

      {/* Top Holdings Section */}
      <div className="bg-white rounded-2xl shadow-xl p-6 border border-gray-100">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-xl font-bold text-gray-900">Top Holdings</h3>
            <p className="text-sm text-gray-500 mt-1">Your best performing stocks</p>
          </div>
          <div className="p-2 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-lg">
            <TrendingUp className="h-5 w-5 text-indigo-600" />
          </div>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {portfolio.holdings && portfolio.holdings.slice(0, 6).map((holding) => (
            <HoldingCard key={holding.id} holding={holding} />
          ))}
          {(!portfolio.holdings || portfolio.holdings.length === 0) && (
            <div className="col-span-2 text-center text-gray-500 py-8">
              <p className="font-medium">No holdings to display</p>
              <p className="text-sm mt-1">Add stocks to your portfolio to get started</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

/**
 * Insight Row Component
 * Beautiful row for displaying metrics
 */
const InsightRow = ({ label, value, valueColor, icon }) => {
  return (
    <div className="flex justify-between items-center p-3 bg-white rounded-xl hover:shadow-md transition-all transform hover:scale-[1.02]">
      <div className="flex items-center space-x-2">
        {icon}
        <span className="text-sm font-semibold text-gray-700">{label}</span>
      </div>
      <span className={`text-sm font-bold ${valueColor || 'text-gray-900'}`}>
        {value}
      </span>
    </div>
  );
};

/**
 * Holding Card Component
 * Beautiful card for each holding
 */
const HoldingCard = ({ holding }) => {
  const isProfit = holding.profit_loss >= 0;
  
  return (
    <div className="group p-4 bg-gradient-to-br from-gray-50 to-white rounded-xl border border-gray-200 hover:shadow-lg transition-all hover:scale-[1.02] cursor-pointer">
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center space-x-3">
          <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${
            isProfit ? 'from-emerald-400 to-teal-500' : 'from-rose-400 to-red-500'
          } flex items-center justify-center text-white font-bold shadow-md text-lg group-hover:scale-110 transition-transform`}>
            {holding.stock.ticker.substring(0, 2)}
          </div>
          <div>
            <div className="font-bold text-lg text-gray-900">{holding.stock.ticker}</div>
            <div className="text-xs text-gray-500">{holding.quantity} shares</div>
          </div>
        </div>
        
        {isProfit ? (
          <div className="p-1 bg-emerald-50 rounded-lg">
            <ArrowUpRight className="h-4 w-4 text-emerald-600" />
          </div>
        ) : (
          <div className="p-1 bg-rose-50 rounded-lg">
            <ArrowDownRight className="h-4 w-4 text-rose-600" />
          </div>
        )}
      </div>
      
      <div className="space-y-1">
        <div className="flex justify-between items-center">
          <span className="text-xs text-gray-600 font-medium">Value</span>
          <span className="text-sm font-bold text-gray-900">
            {formatCurrency(holding.current_value)}
          </span>
        </div>
        <div className="flex justify-between items-center">
          <span className="text-xs text-gray-600 font-medium">P/L</span>
          <div className="flex items-center space-x-1">
            <span className={`text-sm font-bold ${isProfit ? 'text-emerald-600' : 'text-rose-600'}`}>
              {formatCurrency(holding.profit_loss)}
            </span>
            <span className={`text-xs font-semibold ${isProfit ? 'text-emerald-600' : 'text-rose-600'}`}>
              ({formatPercent(holding.profit_loss_percent)})
            </span>
          </div>
        </div>
      </div>
      
      {/* Progress bar for weight */}
      {holding.weight && (
        <div className="mt-3">
          <div className="flex justify-between items-center mb-1">
            <span className="text-xs text-gray-600 font-medium">Weight</span>
            <span className="text-xs font-semibold text-gray-700">
              {formatPercent(holding.weight * 100)}
            </span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-1.5">
            <div 
              className="bg-gradient-to-r from-indigo-500 to-purple-600 h-1.5 rounded-full transition-all duration-500"
              style={{ width: `${holding.weight * 100}%` }}
            ></div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;