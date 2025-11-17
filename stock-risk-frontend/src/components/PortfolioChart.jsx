import React from 'react';
import { PieChart, Pie, Cell, ResponsiveContainer, Tooltip, Legend } from 'recharts';

/**
 * Enhanced Portfolio Composition Chart
 * Beautiful donut chart with custom tooltips and animations
 */
const PortfolioChart = ({ holdings }) => {
  const COLORS = [
    '#6366f1', // Indigo
    '#8b5cf6', // Purple
    '#ec4899', // Pink
    '#f59e0b', // Amber
    '#10b981', // Emerald
    '#3b82f6', // Blue
    '#14b8a6', // Teal
    '#f43f5e'  // Rose
  ];

  // Prepare data for chart
  const data = holdings.map((holding, index) => ({
    name: holding.stock.ticker,
    fullName: holding.stock.name,
    value: holding.current_value,
    percentage: holding.weight ? holding.weight * 100 : 0,
    fill: COLORS[index % COLORS.length],
    quantity: holding.quantity
  }));

  // Custom label with enhanced styling
  const renderCustomLabel = ({ cx, cy, midAngle, innerRadius, outerRadius, name, percentage }) => {
    const RADIAN = Math.PI / 180;
    const radius = innerRadius + (outerRadius - innerRadius) * 0.5;
    const x = cx + radius * Math.cos(-midAngle * RADIAN);
    const y = cy + radius * Math.sin(-midAngle * RADIAN);

    if (percentage < 5) return null; // Don't show label for small slices

    return (
      <text 
        x={x} 
        y={y} 
        fill="white" 
        textAnchor={x > cx ? 'start' : 'end'} 
        dominantBaseline="central"
        className="font-bold text-sm"
        style={{ textShadow: '0 2px 4px rgba(0,0,0,0.3)' }}
      >
        {`${name} ${percentage.toFixed(1)}%`}
      </text>
    );
  };

  // Custom tooltip with beautiful styling
  const CustomTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0].payload;
      return (
        <div className="bg-white p-4 rounded-xl shadow-2xl border-2 border-gray-100">
          <p className="font-bold text-gray-900 text-lg mb-2">{data.name}</p>
          <p className="text-sm text-gray-600 mb-1">{data.fullName}</p>
          <div className="border-t border-gray-200 pt-2 mt-2">
            <p className="text-sm text-gray-700">
              <span className="font-semibold">Value:</span> ${data.value.toFixed(2)}
            </p>
            <p className="text-sm text-gray-700">
              <span className="font-semibold">Weight:</span> {data.percentage.toFixed(2)}%
            </p>
            <p className="text-sm text-gray-700">
              <span className="font-semibold">Shares:</span> {data.quantity}
            </p>
          </div>
        </div>
      );
    }
    return null;
  };

  // Custom legend with enhanced styling
  const renderLegend = (props) => {
    const { payload } = props;
    return (
      <div className="flex flex-wrap justify-center gap-3 mt-4">
        {payload.map((entry, index) => (
          <div 
            key={`legend-${index}`} 
            className="flex items-center space-x-2 bg-gray-50 px-3 py-2 rounded-lg hover:bg-gray-100 transition-colors cursor-pointer"
          >
            <div 
              className="w-3 h-3 rounded-full shadow-sm" 
              style={{ backgroundColor: entry.color }}
            ></div>
            <span className="text-xs font-semibold text-gray-700">{entry.value}</span>
          </div>
        ))}
      </div>
    );
  };

  return (
    <div className="relative">
      <ResponsiveContainer width="100%" height={340}>
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            labelLine={false}
            label={renderCustomLabel}
            outerRadius={110}
            innerRadius={70}
            fill="#8884d8"
            dataKey="value"
            animationBegin={0}
            animationDuration={800}
            animationEasing="ease-out"
          >
            {data.map((entry, index) => (
              <Cell 
                key={`cell-${index}`} 
                fill={entry.fill}
                className="hover:opacity-80 transition-opacity cursor-pointer"
                style={{ 
                  filter: 'drop-shadow(0 2px 4px rgba(0,0,0,0.1))',
                }}
              />
            ))}
          </Pie>
          <Tooltip content={<CustomTooltip />} />
          <Legend content={renderLegend} />
        </PieChart>
      </ResponsiveContainer>
      
      {/* Center text overlay */}
      <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 text-center pointer-events-none">
        <div className="text-3xl font-bold text-gray-900">{holdings.length}</div>
        <div className="text-sm text-gray-500 font-semibold">Stocks</div>
      </div>
    </div>
  );
};

export default PortfolioChart;