import React from 'react';
import { CheckCircle, AlertCircle, AlertTriangle, XCircle, TrendingUp } from 'lucide-react';

const DecisionCard = ({ decision }) => {
  const getDecisionConfig = (decisionType) => {
    switch (decisionType) {
      case 'approve':
        return {
          icon: CheckCircle,
          color: 'text-green-700',
          bg: 'bg-green-50',
          border: 'border-green-200',
          label: 'Approve',
        };
      case 'monitor':
        return {
          icon: AlertCircle,
          color: 'text-yellow-700',
          bg: 'bg-yellow-50',
          border: 'border-yellow-200',
          label: 'Monitor',
        };
      case 'review':
        return {
          icon: AlertTriangle,
          color: 'text-orange-700',
          bg: 'bg-orange-50',
          border: 'border-orange-200',
          label: 'Review Required',
        };
      case 'freeze':
        return {
          icon: XCircle,
          color: 'text-red-700',
          bg: 'bg-red-50',
          border: 'border-red-200',
          label: 'Freeze Credit',
        };
      case 'expand':
        return {
          icon: TrendingUp,
          color: 'text-blue-700',
          bg: 'bg-blue-50',
          border: 'border-blue-200',
          label: 'Expand Credit',
        };
      default:
        return {
          icon: AlertCircle,
          color: 'text-gray-700',
          bg: 'bg-gray-50',
          border: 'border-gray-200',
          label: 'Unknown',
        };
    }
  };

  const config = getDecisionConfig(decision.decision);
  const Icon = config.icon;

  return (
    <div
      data-testid="decision-card"
      className={`border rounded-lg p-6 ${config.bg} ${config.border}`}
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center">
          <Icon className={`h-6 w-6 mr-2 ${config.color}`} />
          <h3 className={`text-lg font-semibold ${config.color}`}>{config.label}</h3>
        </div>
        <div className="text-right">
          <div className="text-sm text-gray-500">Confidence</div>
          <div className={`text-lg font-bold ${config.color}`}>
            {(decision.confidence * 100).toFixed(0)}%
          </div>
        </div>
      </div>

      <div className="space-y-3">
        <div>
          <h4 className="text-sm font-medium text-gray-700 mb-1">Reasoning</h4>
          <p className="text-sm text-gray-600">{decision.reasoning}</p>
        </div>

        {decision.top_risk_drivers && decision.top_risk_drivers.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-gray-700 mb-2">Risk Drivers</h4>
            <ul className="space-y-1">
              {decision.top_risk_drivers.map((driver, index) => (
                <li key={index} className="text-sm text-gray-600 flex items-start">
                  <span className="text-gray-400 mr-2">•</span>
                  {driver}
                </li>
              ))}
            </ul>
          </div>
        )}

        {decision.corrective_actions && decision.corrective_actions.length > 0 && (
          <div>
            <h4 className="text-sm font-medium text-gray-700 mb-2">Recommended Actions</h4>
            <ul className="space-y-1">
              {decision.corrective_actions.map((action, index) => (
                <li key={index} className="text-sm text-gray-600 flex items-start">
                  <span className="text-blue-500 mr-2">→</span>
                  {action}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>
    </div>
  );
};

export default DecisionCard;
