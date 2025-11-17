import React from 'react';

/**
 * Enhanced Risk Score Gauge Component (FIXED)
 * Beautiful animated gauge with gradient colors
 */
const RiskGauge = ({ score }) => {
  const normalizedScore = Math.min(Math.max(score || 0, 0), 10);
  const percentage = (normalizedScore / 10) * 100;
  const rotation = (percentage / 100) * 180 - 90;
  
  const getColor = (score) => {
    if (score <= 3) return '#10b981'; // Emerald
    if (score <= 7) return '#f59e0b'; // Amber
    return '#ef4444'; // Rose
  };

  const getRiskCategory = (score) => {
    if (score <= 3) return 'Low Risk';
    if (score <= 7) return 'Moderate Risk';
    return 'High Risk';
  };

  const getRiskBgColor = (score) => {
    if (score <= 3) return 'bg-emerald-50 border-emerald-200 text-emerald-600';
    if (score <= 7) return 'bg-amber-50 border-amber-200 text-amber-600';
    return 'bg-rose-50 border-rose-200 text-rose-600';
  };

  return (
    <div className="relative w-full max-w-sm mx-auto">
      {/* Gauge Container */}
      <div className="relative pt-4">
        {/* SVG Gauge */}
        <svg viewBox="0 0 200 120" className="w-full">
          {/* Gradient Definitions */}
          <defs>
            <linearGradient id="gaugeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#10b981" />
              <stop offset="50%" stopColor="#f59e0b" />
              <stop offset="100%" stopColor="#ef4444" />
            </linearGradient>
            
            {/* Shadow Filter */}
            <filter id="gaugeShadow" x="-50%" y="-50%" width="200%" height="200%">
              <feGaussianBlur in="SourceAlpha" stdDeviation="3"/>
              <feOffset dx="0" dy="2" result="offsetblur"/>
              <feComponentTransfer>
                <feFuncA type="linear" slope="0.3"/>
              </feComponentTransfer>
              <feMerge>
                <feMergeNode/>
                <feMergeNode in="SourceGraphic"/>
              </feMerge>
            </filter>
          </defs>
          
          {/* Background Track */}
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke="#e5e7eb"
            strokeWidth="16"
            strokeLinecap="round"
          />
          
          {/* Colored Progress Arc with Gradient */}
          <path
            d="M 20 100 A 80 80 0 0 1 180 100"
            fill="none"
            stroke="url(#gaugeGradient)"
            strokeWidth="16"
            strokeLinecap="round"
            strokeDasharray={`${percentage * 2.51} 251`}
            className="transition-all duration-1000 ease-out"
            style={{ filter: 'drop-shadow(0 2px 4px rgba(0,0,0,0.1))' }}
          />
          
          {/* Tick Marks */}
          {[0, 2.5, 5, 7.5, 10].map((tick, idx) => {
            const angle = (tick / 10) * 180 - 90;
            const x1 = 100 + 72 * Math.cos((angle * Math.PI) / 180);
            const y1 = 100 + 72 * Math.sin((angle * Math.PI) / 180);
            const x2 = 100 + 80 * Math.cos((angle * Math.PI) / 180);
            const y2 = 100 + 80 * Math.sin((angle * Math.PI) / 180);
            
            return (
              <line
                key={idx}
                x1={x1}
                y1={y1}
                x2={x2}
                y2={y2}
                stroke="#9ca3af"
                strokeWidth="2"
                strokeLinecap="round"
              />
            );
          })}
          
          {/* Center Circle */}
          <circle cx="100" cy="100" r="8" fill="#374151" />
          
          {/* Needle with Animation */}
          <g 
            transform={`rotate(${rotation} 100 100)`} 
            className="transition-transform duration-700 ease-out"
            style={{ transformOrigin: '100px 100px' }}
          >
            <line
              x1="100"
              y1="100"
              x2="100"
              y2="35"
              stroke="#374151"
              strokeWidth="3"
              strokeLinecap="round"
              filter="url(#gaugeShadow)"
            />
            <circle cx="100" cy="100" r="10" fill="#374151" />
            <circle cx="100" cy="100" r="6" fill="#fff" />
          </g>
          
          {/* Risk Labels */}
          <text x="25" y="115" fontSize="10" fill="#10b981" fontWeight="700">Low</text>
          <text x="100" y="45" fontSize="10" fill="#f59e0b" fontWeight="700" textAnchor="middle">Moderate</text>
          <text x="175" y="115" fontSize="10" fill="#ef4444" fontWeight="700" textAnchor="end">High</text>
        </svg>
        
        {/* Score Display */}
        <div className="absolute bottom-8 left-0 right-0 text-center">
          <div 
            className="text-5xl font-bold transition-colors duration-500"
            style={{ color: getColor(normalizedScore) }}
          >
            {normalizedScore.toFixed(1)}
          </div>
          <div className="text-sm text-gray-500 font-semibold mt-3">Risk Score</div>
        </div>
      </div>
      
      {/* Risk Category Badge */}
      <div className="flex justify-center mt-6">
        <span className={`px-6 py-2 rounded-full text-sm font-bold border-2 ${getRiskBgColor(normalizedScore)} transition-all duration-300`}>
          {getRiskCategory(normalizedScore)}
        </span>
      </div>
      
      {/* Score Indicators */}
      <div className="flex justify-between mt-6 px-4 text-xs font-semibold text-gray-500">
        <span>0</span>
        <span>2.5</span>
        <span>5</span>
        <span>7.5</span>
        <span>10</span>
      </div>
    </div>
  );
};

export default RiskGauge;