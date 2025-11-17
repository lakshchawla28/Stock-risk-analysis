import React, { useState } from 'react';
import { Brain, AlertCircle, Activity, PieChart as PieChartIcon, TrendingUp, Target, Shield, Zap } from 'lucide-react';
import RiskGauge from './RiskGuage';
import { formatCurrency, formatPercent } from '../utils/formatters';
import { trainModel } from '../api/StockApi';

/**
 * Enhanced Risk Analysis Component
 * Beautiful risk visualization with interactive elements
 */
const RiskAnalysis = ({ riskAnalysis, portfolio, onRefresh }) => {
  const [training, setTraining] = useState(false);
  const [trainError, setTrainError] = useState('');
  const [trainSuccess, setTrainSuccess] = useState('');

  /**
   * Handle ML model training
   */
  const handleTrainModel = async () => {
    setTraining(true);
    setTrainError('');
    setTrainSuccess('');
    
    try {
      const result = await trainModel(true);
      setTrainSuccess('Model training started successfully! Refreshing data...');
      setTimeout(async () => {
        await onRefresh();
        setTrainSuccess('Model training complete! Risk analysis updated.');
      }, 2000);
    } catch (err) {
      setTrainError(err.response?.data?.detail || 'Error training model. Make sure you have enough data.');
    } finally {
      setTraining(false);
    }
  };

  const getRiskColor = (score) => {
    if (score <= 3) return 'text-emerald-600';
    if (score <= 7) return 'text-amber-600';
    return 'text-rose-600';
  };

  const getRiskBgColor = (score) => {
    if (score <= 3) return 'bg-emerald-50 border-emerald-200';
    if (score <= 7) return 'bg-amber-50 border-amber-200';
    return 'bg-rose-50 border-rose-200';
  };

  // Show training interface if no risk analysis available
  if (!riskAnalysis) {
    return (
      <div className="bg-gradient-to-br from-indigo-50 via-purple-50 to-pink-50 rounded-2xl shadow-xl p-12 text-center border border-indigo-100">
        <div className="w-24 h-24 bg-gradient-to-br from-indigo-500 to-purple-600 rounded-2xl flex items-center justify-center mx-auto mb-6 shadow-lg">
          <Brain className="h-12 w-12 text-white" />
        </div>
        <h3 className="text-2xl font-bold text-gray-900 mb-2">No Risk Analysis Available</h3>
        <p className="text-gray-600 mb-6 max-w-md mx-auto">
          Train the ML model to generate AI-powered risk predictions for your portfolio
        </p>
        
        {trainError && (
          <div className="bg-rose-50 border-l-4 border-rose-500 rounded-xl p-4 mb-4 max-w-md mx-auto">
            <p className="text-sm text-rose-700 font-semibold">{trainError}</p>
          </div>
        )}
        
        {trainSuccess && (
          <div className="bg-emerald-50 border-l-4 border-emerald-500 rounded-xl p-4 mb-4 max-w-md mx-auto">
            <p className="text-sm text-emerald-700 font-semibold">{trainSuccess}</p>
          </div>
        )}
        
        <button
          onClick={handleTrainModel}
          disabled={training}
          className="bg-gradient-to-r from-indigo-600 to-purple-600 text-white px-8 py-4 rounded-xl hover:shadow-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed inline-flex items-center space-x-3 font-semibold transform hover:scale-105 disabled:transform-none"
        >
          <Brain className="h-6 w-6" />
          <span>{training ? 'Training Model...' : 'Train ML Model'}</span>
        </button>
        
        <p className="text-sm text-gray-500 mt-6">
          ⚡ This may take a few minutes. Make sure you have added stocks and fetched their data.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Risk Score Gauge - Main Feature */}
      <div className="bg-gradient-to-br from-white to-gray-50 rounded-2xl shadow-xl p-8 border border-gray-100">
        <h3 className="text-2xl font-bold text-gray-900 mb-2 text-center">
          Portfolio Risk Score
        </h3>
        <p className="text-sm text-gray-600 text-center mb-6">
          AI-powered risk assessment based on {portfolio?.number_of_stocks || 0} stocks
        </p>
        <RiskGauge score={riskAnalysis.overall_risk_score} />
        <div className="text-center mt-6">
          <p className="text-sm text-gray-500">
            Last analyzed: {new Date(riskAnalysis.analysis_date).toLocaleString()}
          </p>
        </div>
      </div>

      {/* Risk Metrics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <MetricBox
          title="Portfolio Volatility"
          value={formatPercent(riskAnalysis.portfolio_volatility * 100)}
          icon={<Activity className="h-6 w-6 text-indigo-600" />}
          description="Annualized standard deviation"
          gradient="from-indigo-500 to-purple-600"
        />

        <MetricBox
          title="Value at Risk (95%)"
          value={formatCurrency(riskAnalysis.portfolio_var)}
          icon={<AlertCircle className="h-6 w-6 text-rose-600" />}
          description="Maximum expected loss"
          gradient="from-rose-500 to-red-600"
        />

        <MetricBox
          title="Diversification"
          value={`${riskAnalysis.diversification_score.toFixed(1)}/100`}
          icon={<PieChartIcon className="h-6 w-6 text-emerald-600" />}
          description="Portfolio balance score"
          gradient="from-emerald-500 to-teal-600"
        />
      </div>

      {/* Individual Stock Risks */}
      <div className="bg-white rounded-2xl shadow-xl p-6 border border-gray-100">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h3 className="text-xl font-bold text-gray-900">Individual Stock Risk Scores</h3>
            <p className="text-sm text-gray-600 mt-1">AI-predicted risk for each holding</p>
          </div>
          <div className="p-2 bg-gradient-to-br from-indigo-100 to-purple-100 rounded-lg">
            <Target className="h-5 w-5 text-indigo-600" />
          </div>
        </div>
        <div className="space-y-3">
          {riskAnalysis.stock_risks && riskAnalysis.stock_risks.map((stock) => (
            <StockRiskCard key={stock.stock_id} stock={stock} />
          ))}
          {(!riskAnalysis.stock_risks || riskAnalysis.stock_risks.length === 0) && (
            <p className="text-center text-gray-500 py-8">No stock risk data available</p>
          )}
        </div>
      </div>

      {/* Top Risky Stocks Alert */}
      {riskAnalysis.top_risky_stocks && riskAnalysis.top_risky_stocks.length > 0 && (
        <div className="bg-gradient-to-r from-amber-50 to-orange-50 border-l-4 border-amber-500 rounded-2xl p-6 shadow-lg">
          <div className="flex items-start space-x-4">
            <div className="p-3 bg-amber-500 rounded-xl shadow-md flex-shrink-0">
              <AlertCircle className="h-6 w-6 text-white" />
            </div>
            <div className="flex-1">
              <h4 className="text-lg font-bold text-amber-900 mb-3">
                ⚠️ High Risk Stocks Alert
              </h4>
              <div className="space-y-2">
                {riskAnalysis.top_risky_stocks.map((stock) => (
                  <div key={stock.stock_id} className="bg-white rounded-lg p-3 border border-amber-200">
                    <div className="flex items-center justify-between">
                      <div>
                        <span className="font-bold text-amber-900">{stock.ticker}</span>
                        <span className="text-sm text-amber-700 ml-2">
                          Risk: {stock.risk_score.toFixed(1)}/10
                        </span>
                      </div>
                      {stock.contribution_to_portfolio_risk && (
                        <span className="text-xs font-semibold text-amber-700 bg-amber-100 px-2 py-1 rounded">
                          {stock.contribution_to_portfolio_risk.toFixed(2)} impact
                        </span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* AI Recommendations */}
      {riskAnalysis.recommendations && riskAnalysis.recommendations.length > 0 && (
        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 border-l-4 border-blue-500 rounded-2xl p-6 shadow-lg">
          <div className="flex items-start space-x-4">
            <div className="p-3 bg-blue-500 rounded-xl shadow-md flex-shrink-0">
              <Zap className="h-6 w-6 text-white" />
            </div>
            <div className="flex-1">
              <h4 className="text-lg font-bold text-blue-900 mb-3">
                💡 AI Recommendations
              </h4>
              <ul className="space-y-2">
                {riskAnalysis.recommendations.map((rec, idx) => (
                  <li key={idx} className="flex items-start bg-white rounded-lg p-3 border border-blue-200">
                    <span className="text-blue-600 mr-3 font-bold">•</span>
                    <span className="text-sm text-blue-900">{rec}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Portfolio Context Cards */}
      {portfolio && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <ContextCard
            label="Stocks"
            value={portfolio.number_of_stocks}
            icon={<PieChartIcon className="h-5 w-5" />}
            color="indigo"
          />
          <ContextCard
            label="Total Value"
            value={formatCurrency(portfolio.total_value)}
            icon={<Target className="h-5 w-5" />}
            color="purple"
          />
          <ContextCard
            label="At Risk"
            value={formatCurrency(riskAnalysis.portfolio_var)}
            icon={<Shield className="h-5 w-5" />}
            color="rose"
          />
          <ContextCard
            label="Risk Score"
            value={riskAnalysis.overall_risk_score.toFixed(1)}
            icon={<Activity className="h-5 w-5" />}
            color={riskAnalysis.overall_risk_score <= 3 ? 'emerald' : riskAnalysis.overall_risk_score <= 7 ? 'amber' : 'rose'}
          />
        </div>
      )}

      {/* Retrain Model Button */}
      <div className="text-center bg-gradient-to-br from-gray-50 to-white rounded-2xl p-8 border border-gray-100">
        <button
          onClick={handleTrainModel}
          disabled={training}
          className="bg-gradient-to-r from-gray-700 to-gray-900 text-white px-8 py-3 rounded-xl hover:shadow-xl transition-all disabled:opacity-50 disabled:cursor-not-allowed inline-flex items-center space-x-3 font-semibold transform hover:scale-105 disabled:transform-none"
        >
          <Brain className="h-5 w-5" />
          <span>{training ? 'Retraining Model...' : 'Retrain Model with Latest Data'}</span>
        </button>
        <p className="text-sm text-gray-500 mt-3">
          Update risk predictions with the latest market data
        </p>
      </div>
    </div>
  );
};

/**
 * Metric Box Component
 */
const MetricBox = ({ title, value, icon, description, gradient }) => {
  return (
    <div className="group bg-white rounded-2xl shadow-lg hover:shadow-2xl transition-all p-6 border border-gray-100 transform hover:-translate-y-1">
      <div className="flex items-center justify-between mb-4">
        <span className="text-sm font-semibold text-gray-600 uppercase tracking-wide">{title}</span>
        <div className={`p-3 bg-gradient-to-br ${gradient} rounded-xl shadow-md group-hover:scale-110 transition-transform`}>
          <div className="text-white">{icon}</div>
        </div>
      </div>
      <div className="text-3xl font-bold text-gray-900 mb-2">
        {value}
      </div>
      <div className="text-xs text-gray-500 font-medium">
        {description}
      </div>
    </div>
  );
};

/**
 * Stock Risk Card Component
 */
const StockRiskCard = ({ stock }) => {
  const getRiskColor = (score) => {
    if (score <= 3) return 'text-emerald-600';
    if (score <= 7) return 'text-amber-600';
    return 'text-rose-600';
  };

  const getRiskBgGradient = (score) => {
    if (score <= 3) return 'from-emerald-400 to-teal-500';
    if (score <= 7) return 'from-amber-400 to-orange-500';
    return 'from-rose-400 to-red-500';
  };

  return (
    <div className="group flex items-center justify-between p-4 bg-gradient-to-r from-gray-50 to-white rounded-xl border border-gray-200 hover:shadow-lg transition-all hover:scale-[1.02]">
      <div className="flex items-center space-x-4 flex-1">
        <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${getRiskBgGradient(stock.risk_score)} flex items-center justify-center text-white font-bold shadow-md group-hover:scale-110 transition-transform`}>
          {stock.ticker.substring(0, 2)}
        </div>
        <div className="flex-1">
          <div className="font-bold text-gray-900 text-lg">{stock.ticker}</div>
          <div className="text-sm text-gray-600">
            Volatility: {formatPercent(stock.predicted_volatility * 100)}
            {stock.confidence_score && (
              <span className="ml-2 text-xs bg-indigo-100 text-indigo-700 px-2 py-0.5 rounded-full font-semibold">
                {formatPercent(stock.confidence_score * 100)} confidence
              </span>
            )}
          </div>
        </div>
      </div>
      
      <div className="flex items-center space-x-4">
        <div className="text-right">
          <div className={`text-2xl font-bold ${getRiskColor(stock.risk_score)}`}>
            {stock.risk_score.toFixed(1)}
          </div>
          <div className="text-xs text-gray-500 font-semibold">{stock.risk_category}</div>
        </div>
        <div className="w-32 bg-gray-200 rounded-full h-3 shadow-inner">
          <div
            className={`h-3 rounded-full transition-all duration-500 ${
              stock.risk_score <= 3 ? 'bg-gradient-to-r from-emerald-400 to-teal-500' :
              stock.risk_score <= 7 ? 'bg-gradient-to-r from-amber-400 to-orange-500' :
              'bg-gradient-to-r from-rose-400 to-red-500'
            }`}
            style={{ width: `${(stock.risk_score / 10) * 100}%` }}
          ></div>
        </div>
      </div>
    </div>
  );
};

/**
 * Context Card Component
 */
const ContextCard = ({ label, value, icon, color }) => {
  const colorClasses = {
    indigo: 'from-indigo-500 to-purple-600 text-indigo-600',
    purple: 'from-purple-500 to-pink-600 text-purple-600',
    rose: 'from-rose-500 to-red-600 text-rose-600',
    emerald: 'from-emerald-500 to-teal-600 text-emerald-600',
    amber: 'from-amber-500 to-orange-600 text-amber-600'
  };

  const bgColor = colorClasses[color] || colorClasses.indigo;

  return (
    <div className="bg-white rounded-xl shadow-md hover:shadow-lg transition-all p-4 border border-gray-100 transform hover:-translate-y-1">
      <div className={`inline-flex p-2 bg-gradient-to-br ${bgColor.split(' ')[0]} ${bgColor.split(' ')[1]} rounded-lg mb-2`}>
        <div className="text-white">{icon}</div>
      </div>
      <div className="text-2xl font-bold text-gray-900">{value}</div>
      <div className="text-xs text-gray-600 font-semibold uppercase tracking-wide">{label}</div>
    </div>
  );
};

export default RiskAnalysis;