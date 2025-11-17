/**
 * Utility functions for formatting data
 */

/**
 * Format number as currency
 * @param {number} value - Number to format
 * @param {string} currency - Currency code (default: USD)
 * @returns {string} Formatted currency string
 */
export const formatCurrency = (value, currency = 'USD') => {
  if (value === null || value === undefined) return '$0.00';
  
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: currency,
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  }).format(value);
};

/**
 * Format number as percentage
 * @param {number} value - Number to format
 * @param {number} decimals - Number of decimal places (default: 2)
 * @returns {string} Formatted percentage string
 */
export const formatPercent = (value, decimals = 2) => {
  if (value === null || value === undefined) return '0.00%';
  return `${value.toFixed(decimals)}%`;
};

/**
 * Format large numbers (K, M, B)
 * @param {number} value - Number to format
 * @returns {string} Formatted string
 */
export const formatLargeNumber = (value) => {
  if (value === null || value === undefined) return '0';
  
  if (value >= 1e9) {
    return `$${(value / 1e9).toFixed(2)}B`;
  } else if (value >= 1e6) {
    return `$${(value / 1e6).toFixed(2)}M`;
  } else if (value >= 1e3) {
    return `$${(value / 1e3).toFixed(2)}K`;
  }
  return formatCurrency(value);
};

/**
 * Get color class for positive/negative values
 * @param {number} value - Value to check
 * @returns {string} Tailwind color class
 */
export const getValueColor = (value) => {
  if (value === null || value === undefined || value === 0) return 'text-gray-600';
  return value >= 0 ? 'text-green-600' : 'text-red-600';
};

/**
 * Get background color class for positive/negative values
 * @param {number} value - Value to check
 * @returns {string} Tailwind background color class
 */
export const getValueBgColor = (value) => {
  if (value === null || value === undefined || value === 0) return 'bg-gray-100';
  return value >= 0 ? 'bg-green-100' : 'bg-red-100';
};

/**
 * Get risk color based on risk score (0-10)
 * @param {number} score - Risk score
 * @returns {string} Tailwind color class
 */
export const getRiskColor = (score) => {
  if (score <= 3) return 'text-green-600';
  if (score <= 7) return 'text-yellow-600';
  return 'text-red-600';
};

/**
 * Get risk background color based on risk score (0-10)
 * @param {number} score - Risk score
 * @returns {string} Tailwind background color class
 */
export const getRiskBgColor = (score) => {
  if (score <= 3) return 'bg-green-100';
  if (score <= 7) return 'bg-yellow-100';
  return 'bg-red-100';
};

/**
 * Get risk category from score
 * @param {number} score - Risk score (0-10)
 * @returns {string} Risk category
 */
export const getRiskCategory = (score) => {
  if (score <= 3) return 'Low Risk';
  if (score <= 7) return 'Moderate Risk';
  return 'High Risk';
};

/**
 * Get risk color for gauge/charts
 * @param {number} score - Risk score (0-10)
 * @returns {string} Hex color code
 */
export const getRiskGaugeColor = (score) => {
  if (score <= 3) return '#10b981'; // green-500
  if (score <= 7) return '#f59e0b'; // yellow-500
  return '#ef4444'; // red-500
};

/**
 * Format date to readable string
 * @param {string} dateString - ISO date string
 * @returns {string} Formatted date
 */
export const formatDate = (dateString) => {
  if (!dateString) return 'N/A';
  
  const date = new Date(dateString);
  return new Intl.DateTimeFormat('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  }).format(date);
};

/**
 * Format date and time to readable string
 * @param {string} dateString - ISO date string
 * @returns {string} Formatted date and time
 */
export const formatDateTime = (dateString) => {
  if (!dateString) return 'N/A';
  
  const date = new Date(dateString);
  return new Intl.DateTimeFormat('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  }).format(date);
};

/**
 * Truncate text to specified length
 * @param {string} text - Text to truncate
 * @param {number} maxLength - Maximum length
 * @returns {string} Truncated text
 */
export const truncateText = (text, maxLength = 50) => {
  if (!text) return '';
  if (text.length <= maxLength) return text;
  return text.substring(0, maxLength) + '...';
};

/**
 * Calculate percentage change
 * @param {number} oldValue - Old value
 * @param {number} newValue - New value
 * @returns {number} Percentage change
 */
export const calculatePercentageChange = (oldValue, newValue) => {
  if (!oldValue || oldValue === 0) return 0;
  return ((newValue - oldValue) / oldValue) * 100;
};