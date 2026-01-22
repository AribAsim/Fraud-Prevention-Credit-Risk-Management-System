import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { api } from '../api/client';
import TrustScoreBadge from '../components/TrustScoreBadge';
import DecisionCard from '../components/DecisionCard';
import CreditMeter from '../components/CreditMeter';
import { ArrowLeft, Clock, Activity, BarChart3 } from 'lucide-react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const AgencyDetail = () => {
  const { agencyId } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadAgencyData();
  }, [agencyId]);

  const loadAgencyData = async () => {
    try {
      const decisionData = await api.getAgencyDecisions(agencyId);
      setData(decisionData);
    } catch (error) {
      console.error('Failed to load agency data:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-gray-500">Loading agency details...</div>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">Agency not found</p>
        <button
          onClick={() => navigate('/dashboard')}
          className="mt-4 text-blue-600 hover:text-blue-800"
        >
          Back to Dashboard
        </button>
      </div>
    );
  }

  const { agency, decision, signals } = data;

  // Prepare signal data for chart
  const signalChartData = Object.entries(signals).map(([key, value]) => ({
    name: key.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase()),
    risk: value.risk_score || 0,
  }));

  return (
    <div data-testid="agency-detail-page">
      {/* Header */}
      <div className="mb-6">
        <button
          data-testid="back-button"
          onClick={() => navigate('/dashboard')}
          className="flex items-center text-gray-600 hover:text-gray-900 mb-4"
        >
          <ArrowLeft className="h-4 w-4 mr-2" />
          Back to Dashboard
        </button>
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">{agency.name}</h1>
            <p className="text-gray-600 mt-1">Agency ID: {agency.id}</p>
          </div>
          <div className="flex space-x-3">
            <button
              data-testid="view-timeline-button"
              onClick={() => navigate(`/agency/${agencyId}/timeline`)}
              className="flex items-center px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50"
            >
              <Clock className="h-4 w-4 mr-2" />
              Trust Timeline
            </button>
            <button
              data-testid="simulate-button"
              onClick={() => navigate(`/agency/${agencyId}/simulate`)}
              className="flex items-center px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700"
            >
              <Activity className="h-4 w-4 mr-2" />
              Run Simulation
            </button>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Agency Info & Metrics */}
        <div className="space-y-6">
          {/* Trust Score Card */}
          <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="trust-score-card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Trust Score</h3>
            <div className="flex justify-center mb-4">
              <div className="text-center">
                <div className="text-5xl font-bold text-gray-900 mb-2">
                  {agency.trust_score.toFixed(1)}
                </div>
                <TrustScoreBadge score={agency.trust_score} />
              </div>
            </div>
          </div>

          {/* Credit Info Card */}
          <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="credit-info-card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Credit Overview</h3>
            <CreditMeter creditLimit={agency.credit_limit} creditUsed={agency.credit_used} />
            <div className="mt-4 pt-4 border-t border-gray-200 space-y-2">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Available Credit</span>
                <span className="font-semibold text-gray-900">
                  ${(agency.credit_limit - agency.credit_used).toLocaleString()}
                </span>
              </div>
            </div>
          </div>

          {/* Activity Stats */}
          <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="activity-stats-card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Activity Summary</h3>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Total Bookings</span>
                <span className="text-sm font-semibold text-gray-900">{agency.total_bookings}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Cancellations</span>
                <span className="text-sm font-semibold text-orange-600">
                  {agency.total_cancellations}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Disputes</span>
                <span className="text-sm font-semibold text-red-600">{agency.total_disputes}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm text-gray-600">Status</span>
                <span
                  className={`text-sm font-semibold ${
                    agency.status === 'active'
                      ? 'text-green-600'
                      : agency.status === 'review'
                      ? 'text-yellow-600'
                      : 'text-red-600'
                  }`}
                >
                  {agency.status.toUpperCase()}
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Right Column - Decision & Signals */}
        <div className="lg:col-span-2 space-y-6">
          {/* Current Decision */}
          <div data-testid="current-decision-section">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Current Decision</h3>
            <DecisionCard decision={decision} />
          </div>

          {/* Risk Signals Chart */}
          <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="risk-signals-chart">
            <div className="flex items-center mb-4">
              <BarChart3 className="h-5 w-5 mr-2 text-gray-700" />
              <h3 className="text-lg font-semibold text-gray-900">Risk Signal Breakdown</h3>
            </div>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={signalChartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" angle={-45} textAnchor="end" height={80} />
                <YAxis />
                <Tooltip />
                <Bar dataKey="risk" fill="#3b82f6" />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Signal Details */}
          <div className="bg-white rounded-lg border border-gray-200 p-6" data-testid="signal-details">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Signal Details</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {Object.entries(signals).map(([key, value]) => (
                <div
                  key={key}
                  className="border border-gray-200 rounded-lg p-4"
                  data-testid={`signal-${key}`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <h4 className="font-medium text-gray-900">
                      {key.replace('_', ' ').replace(/\b\w/g, (l) => l.toUpperCase())}
                    </h4>
                    <span
                      className={`text-lg font-bold ${
                        value.risk_score > 30
                          ? 'text-red-600'
                          : value.risk_score > 15
                          ? 'text-orange-600'
                          : 'text-green-600'
                      }`}
                    >
                      {value.risk_score.toFixed(0)}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600">{value.details}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AgencyDetail;
