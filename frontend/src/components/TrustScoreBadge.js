import React from 'react';
import { TrendingUp, TrendingDown, AlertTriangle } from 'lucide-react';

const TrustScoreBadge = ({ score }) => {
  const getScoreConfig = (score) => {
    if (score >= 80) {
      return {
        color: 'text-green-700',
        bg: 'bg-green-50',
        border: 'border-green-200',
        label: 'Excellent',
        icon: TrendingUp,
      };
    } else if (score >= 60) {
      return {
        color: 'text-blue-700',
        bg: 'bg-blue-50',
        border: 'border-blue-200',
        label: 'Good',
        icon: TrendingUp,
      };
    } else if (score >= 40) {
      return {
        color: 'text-yellow-700',
        bg: 'bg-yellow-50',
        border: 'border-yellow-200',
        label: 'Moderate',
        icon: AlertTriangle,
      };
    } else if (score >= 20) {
      return {
        color: 'text-orange-700',
        bg: 'bg-orange-50',
        border: 'border-orange-200',
        label: 'Poor',
        icon: TrendingDown,
      };
    } else {
      return {
        color: 'text-red-700',
        bg: 'bg-red-50',
        border: 'border-red-200',
        label: 'Critical',
        icon: TrendingDown,
      };
    }
  };

  const config = getScoreConfig(score);
  const Icon = config.icon;

  return (
    <div
      data-testid="trust-score-badge"
      className={`inline-flex items-center px-3 py-1 rounded-full border ${config.bg} ${config.border}`}
    >
      <Icon className={`h-4 w-4 mr-1 ${config.color}`} />
      <span className={`text-sm font-semibold ${config.color}`}>
        {score.toFixed(1)} / 100
      </span>
      <span className={`ml-2 text-xs ${config.color} opacity-75`}>
        {config.label}
      </span>
    </div>
  );
};

export default TrustScoreBadge;
