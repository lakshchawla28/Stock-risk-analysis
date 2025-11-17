import React from 'react';
import { ArrowUpRight, ArrowDownRight } from 'lucide-react';

/**
 * Enhanced Metric Card Component
 * Beautiful card with gradient backgrounds and animations
 */
const MetricCard = ({ 
  title, 
  value, 
  subtitle, 
  icon, 
  trend, 
  bgGradient = 'from-blue-500 to-indigo-600', 
  isPositive, 
  loading = false 
}) => {
  if (loading) {
    return (
      <div className="bg-white rounded-2xl shadow-xl p-6 animate-pulse">
        <div className="h-4 bg-gray-200 rounded w-1/2 mb-4"></div>
        <div className="h-8 bg-gray-200 rounded w-3/4 mb-2"></div>
        <div className="h-4 bg-gray-200 rounded w-1/3"></div>
      </div>
    );
  }

  return (
    <div className="group bg-gradient-to-br from-white to-gray-50 rounded-2xl shadow-xl hover:shadow-2xl transition-all duration-300 p-6 border border-gray-100 transform hover:-translate-y-2 cursor-pointer">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <p className="text-sm font-semibold text-gray-600 mb-2 uppercase tracking-wide">
            {title}
          </p>
          <h3 className="text-3xl font-bold text-gray-900 group-hover:text-gray-800 transition-colors">
            {value}
          </h3>
        </div>
        
        {/* Icon with gradient background */}
        <div className={`p-4 rounded-xl bg-gradient-to-br ${bgGradient} shadow-lg group-hover:scale-110 transition-transform duration-300`}>
          <div className="text-white">
            {icon}
          </div>
        </div>
      </div>
      
      {/* Subtitle with trend indicator */}
      {subtitle && (
        <div className="flex items-center space-x-2 mt-2">
          {trend !== undefined && (
            <div className={`flex items-center space-x-1 px-2 py-1 rounded-lg ${
              isPositive ? 'bg-emerald-50' : 'bg-rose-50'
            }`}>
              {isPositive ? (
                <ArrowUpRight className="h-4 w-4 text-emerald-600" />
              ) : (
                <ArrowDownRight className="h-4 w-4 text-rose-600" />
              )}
              <span className={`text-sm font-bold ${
                isPositive ? 'text-emerald-600' : 'text-rose-600'
              }`}>
                {subtitle}
              </span>
            </div>
          )}
          
          {trend === undefined && (
            <p className="text-sm font-semibold text-gray-600">
              {subtitle}
            </p>
          )}
        </div>
      )}
      
      {/* Decorative bottom bar */}
      <div className={`mt-4 h-1 rounded-full bg-gradient-to-r ${bgGradient} transform scale-x-0 group-hover:scale-x-100 transition-transform duration-500`}></div>
    </div>
  );
};

export default MetricCard;