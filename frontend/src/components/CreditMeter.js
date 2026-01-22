import React from 'react';

const CreditMeter = ({ creditLimit, creditUsed }) => {
  const utilizationPct = (creditUsed / creditLimit) * 100;

  const getUtilizationColor = (pct) => {
    if (pct >= 90) return 'bg-red-500';
    if (pct >= 75) return 'bg-orange-500';
    if (pct >= 50) return 'bg-yellow-500';
    return 'bg-green-500';
  };

  const formatCurrency = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      minimumFractionDigits: 0,
      maximumFractionDigits: 0,
    }).format(amount);
  };

  return (
    <div data-testid="credit-meter" className="space-y-2">
      <div className="flex justify-between items-center">
        <span className="text-sm font-medium text-gray-700">Credit Utilization</span>
        <span className="text-sm font-semibold text-gray-900">
          {utilizationPct.toFixed(1)}%
        </span>
      </div>

      <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
        <div
          className={`h-full transition-all duration-300 ${getUtilizationColor(utilizationPct)}`}
          style={{ width: `${Math.min(utilizationPct, 100)}%` }}
        />
      </div>

      <div className="flex justify-between items-center text-xs text-gray-500">
        <span>Used: {formatCurrency(creditUsed)}</span>
        <span>Limit: {formatCurrency(creditLimit)}</span>
      </div>
    </div>
  );
};

export default CreditMeter;
